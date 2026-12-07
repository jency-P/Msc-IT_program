
from flask import Flask, render_template

app = Flask(__name__)

events = [
    {
        "id": 1,
        "name": "Music Festival",
        "date": "15-12-2026",
        "venue": "Ahmedabad",
        "fee": 500
    },
    {
        "id": 2,
        "name": "Dance Competition",
        "date": "18-12-2026",
        "venue": "Surat",
        "fee": 300
    },
    {
        "id": 3,
        "name": "Tech Fest",
        "date": "20-12-2026",
        "venue": "Vadodara",
        "fee": 0
    },
    {
        "id": 4,
        "name": "Art Exhibition",
        "date": "25-12-2026",
        "venue": "Rajkot",
        "fee": 200
    }
]

# Welcome page
@app.route('/')
def home():
    return render_template('index.html')


# Events list page
@app.route('/events')
def show_events():
    return render_template('events.html', events=events)


# Event details page
@app.route('/event/<int:event_id>')
def event_detail(event_id):

    for event in events:
        if event['id'] == event_id:
            return render_template(
                'event_detail.html',
                event=event
            )

    return "Event not found"


if __name__ == '__main__':
    app.run(debug=True)
