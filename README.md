# Career Pathfinder

A Flask-based career recommendation system using Firebase Firestore for data storage.

## Features

- Intelligent career recommendations based on user skills, interests, education, and industry preferences
- Firebase Firestore integration for dynamic career data
- Responsive web interface
- Scoring algorithm with confidence levels

## Setup

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Set up Firebase project and download service account key as `firebase-key.json`
4. Run `python seed.py` to seed careers to Firestore
5. Run the app: `python app.py`

## Deployment

- Static site deployed to Firebase Hosting: https://career-pathfinder-a5672.web.app
- For dynamic deployment, upgrade to Blaze plan and deploy functions

## Technologies

- Flask
- Firebase Admin SDK
- HTML/CSS/JavaScript
