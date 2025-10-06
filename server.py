import json
from flask import Flask,render_template,request,redirect,flash,url_for
from datetime import datetime


def loadClubs():
    with open('clubs.json') as c:
         listOfClubs = json.load(c)['clubs']
         return listOfClubs


def loadCompetitions():
    with open('competitions.json') as comps:
         listOfCompetitions = json.load(comps)['competitions']
         return listOfCompetitions


app = Flask(__name__)
app.secret_key = 'something_special'

competitions = loadCompetitions()
clubs = loadClubs()

@app.route('/')
def index():
    return render_template('index.html')

current_date = datetime.now()

upcoming_competitions = [
        comp for comp in competitions 
        if datetime.strptime(comp['date'], '%Y-%m-%d %H:%M:%S') >= current_date
    ]

@app.route('/showSummary',methods=['POST'])
def showSummary():
    club = [club for club in clubs if club['email'] == request.form['email']][0]
    return render_template('welcome.html',club=club,competitions=upcoming_competitions)


@app.route('/book/<competition>/<club>')
def book(competition,club):
    foundClub = [c for c in clubs if c['name'] == club][0]
    foundCompetition = [c for c in competitions if c['name'] == competition][0]
    if foundClub and foundCompetition:
        return render_template('booking.html',club=foundClub,competition=foundCompetition)
    else:
        flash("Something went wrong-please try again")
        return render_template('welcome.html', club=club, competitions=upcoming_competitions)


@app.route('/purchasePlaces',methods=['POST'])
def purchasePlaces():
    competition = [c for c in competitions if c['name'] == request.form['competition']][0]
    club = [c for c in clubs if c['name'] == request.form['club']][0]
    placesRequired = int(request.form['places'])

    cost = placesRequired

    MAX_PLACES_PER_BOOKING = 12

    # Validation : nombre de places positif
    if placesRequired <= 0:
        flash('You must book at least 1 place!')
        return render_template('welcome.html', club=club, competitions=upcoming_competitions)

    # Vérifier si le concours est complet
    if int(competition['numberOfPlaces']) == 0:
        flash(f'❌ Sorry, {competition["name"]} is completely full. No places available.')
        return render_template('welcome.html', club=club, competitions=upcoming_competitions)
    
    # Vérifier la limite de 12 places
    if placesRequired > MAX_PLACES_PER_BOOKING:
        flash(f'❌ You cannot book more than {MAX_PLACES_PER_BOOKING} places per competition!')
        return render_template('welcome.html', club=club, competitions=upcoming_competitions)

    # Vérifier si le club a assez de points
    if cost > int(club['points']):
        flash(f'❌ Not enough points! You have {club["points"]} points but need {cost} points.')
        return render_template('welcome.html', club=club, competitions=upcoming_competitions)
    
    # Vérifier s'il reste assez de places
    if placesRequired > int(competition['numberOfPlaces']):
        flash(f'❌ Not enough places available! Only {competition["numberOfPlaces"]} place(s) left in {competition["name"]}.')
        return render_template('welcome.html', club=club, competitions=upcoming_competitions)
    
    # ✅ TOUT EST BON : Déduire les points et les places
    old_points = int(club['points'])
    old_places = int(competition['numberOfPlaces'])
    
    competition['numberOfPlaces'] = old_places - placesRequired
    club['points'] = old_points - cost
    
    # ✅ MESSAGE DE CONFIRMATION avec détails
    flash(f'✅ Booking confirmed! You have successfully booked {placesRequired} place(s) for {competition["name"]}.')
    flash(f'💰 {cost} point(s) deducted. Previous balance: {old_points} points → New balance: {club["points"]} points.')
    
    return render_template('welcome.html', club=club, competitions=upcoming_competitions)

@app.route('/demo-grid')
def demoGrid():
    return render_template('demo_grid.html', clubs=clubs, competitions=upcoming_competitions)


# TODO: Add route for points display

@app.route('/points')
def displayPoints():
    return render_template('points.html', clubs=clubs)


@app.route('/logout')
def logout():
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)