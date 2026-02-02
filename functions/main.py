from flask import Flask, render_template, request
import firebase_admin
from firebase_admin import credentials, firestore
import os

# Initialize Firebase
cred = credentials.Certificate('../firebase-key.json')
firebase_admin.initialize_app(cred)
db = firestore.client()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'nextstep-ai-career-intelligence-2026'

# Copy the CAREERS and other code from app.py

CAREERS = {
    "Software Developer": {
        "keywords": ["coding", "programming", "python", "java", "javascript", "software", "development", "logic"],
        "industry_boost": ["technology", "it", "software"],
        "min_edu": "bachelor",
        "description": "Builds and maintains software applications."
    },
    # Add other careers...
}

WEIGHTS = {
    "skill_match": 15,
    "interest_match": 10,
    "industry_match": 20,
    "edu_bonus": 5
}

class CareerAnalyzer:
    def get_careers_from_firestore(self):
        try:
            careers_ref = db.collection('careers')
            docs = careers_ref.stream()
            careers = {}
            for doc in docs:
                careers[doc.id] = doc.to_dict()
            return careers
        except Exception as e:
            print(f"Error fetching from Firestore: {e}")
            return {}

    @property
    def careers(self):
        firestore_careers = self.get_careers_from_firestore()
        if firestore_careers:
            return firestore_careers
        else:
            return CAREERS

    def normalize_input(self, text: str) -> str:
        return text.strip().lower()

    def parse_comma_separated(self, input_str: str):
        return set(self.normalize_input(item) for item in input_str.split(',') if item.strip())

    def calculate_match_score(self, user_tokens, career_keywords):
        matches = []
        for token in user_tokens:
            for keyword in career_keywords:
                if keyword in token or token in keyword:
                    matches.append(token)
                    break
        return matches

    def analyze(self, education, skills, interests, industry):
        results = []
        skills_set = self.parse_comma_separated(skills)
        interests_set = self.parse_comma_separated(interests)
        industry_norm = self.normalize_input(industry)
        education_norm = self.normalize_input(education)

        for career_name, criteria in self.careers.items():
            score = 0
            reasons = []
            skill_matches = self.calculate_match_score(skills_set, criteria["keywords"])
            if skill_matches:
                score += len(skill_matches) * WEIGHTS["skill_match"]
                reasons.append(f"Skills aligned: {', '.join(skill_matches[:3])}")
            interest_matches = self.calculate_match_score(interests_set, criteria["keywords"])
            if interest_matches:
                score += len(interest_matches) * WEIGHTS["interest_match"]
                reasons.append(f"Interests aligned: {', '.join(interest_matches[:2])}")
            if industry_norm and any(ind in industry_norm for ind in criteria["industry_boost"]):
                score += WEIGHTS["industry_match"]
                reasons.append(f"Matches preferred industry")
            if ("bachelor" in education_norm or "master" in education_norm or "phd" in education_norm or "doctorate" in education_norm):
                score += WEIGHTS["edu_bonus"]
            if score > 0:
                max_theoretical_score = 90
                confidence = min(int((score / max_theoretical_score) * 100), 99)
                results.append({
                    "career": career_name,
                    "score": score,
                    "confidence": confidence,
                    "description": criteria["description"],
                    "reason": ". ".join(reasons) + "." if reasons else "General match based on profile."
                })
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:5]

analyzer = CareerAnalyzer()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/recommend', methods=['POST'])
def recommend():
    try:
        education = request.form.get('education', '')
        skills = request.form.get('skills', '')
        interests = request.form.get('interests', '')
        industry = request.form.get('industry', '')
        recommendations = analyzer.analyze(education, skills, interests, industry)
        return render_template('index.html', recommendations=recommendations, form_data=request.form)
    except Exception as e:
        return render_template('index.html', error=f"An error occurred: {str(e)}")

# For Firebase Functions
def career_recommender(request):
    with app.app_context():
        return app.full_dispatch_request()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))
