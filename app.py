import firebase_admin
from firebase_admin import credentials, firestore
from flask import Flask, render_template, request
from typing import List, Dict, Set

# Initialize Firebase
cred = credentials.Certificate('firebase-key.json')
firebase_admin.initialize_app(cred)
db = firestore.client()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'nextstep-ai-career-intelligence-2026'

"""
NextStep AI - Career Recommendation Engine

This module implements an intelligent career recommendation system using
a weighted scoring algorithm. Each career path is evaluated based on:
- User's technical and soft skills
- Personal interests and passions  
- Preferred industry alignment
- Educational background

The scoring system provides transparency through detailed reasoning
for each recommendation, making it ideal for career guidance platforms.
"""

# =========================================================================
# CAREER DATABASE CONFIGURATION
# =========================================================================

CAREERS = {
    "Software Developer": {
        "keywords": ["coding", "programming", "python", "java", "javascript", "software", "development", "logic"],
        "industry_boost": ["technology", "it", "software"],
        "min_edu": "bachelor",
        "description": "Builds and maintains software applications."
    },
    "Data Scientist": {
        "keywords": ["data", "statistics", "analysis", "machine learning", "python", "sql", "math", "research"],
        "industry_boost": ["technology", "finance", "research", "healthcare"],
        "min_edu": "bachelor",
        "description": "Analyzes complex data to help make decisions."
    },
    "UI/UX Designer": {
        "keywords": ["design", "art", "creative", "user experience", "interface", "figma", "sketch", "visual"],
        "industry_boost": ["technology", "media", "marketing", "design"],
        "min_edu": "bachelor",
        "description": "Designs user-friendly interfaces for digital products."
    },
    "Digital Marketer": {
        "keywords": ["marketing", "social media", "seo", "content", "advertising", "communication", "creative", "analytics"],
        "industry_boost": ["marketing", "business", "media"],
        "min_edu": "bachelor",
        "description": "Promotes products and brands through digital channels."
    },
    "Project Manager": {
        "keywords": ["management", "leadership", "organization", "planning", "communication", "business", "agile"],
        "industry_boost": ["business", "technology", "finance", "construction"],
        "min_edu": "bachelor",
        "description": "Oversees projects to ensure they are completed on time and budget."
    },
    "Business Analyst": {
        "keywords": ["analysis", "business", "requirements", "strategy", "communication", "data", "finance"],
        "industry_boost": ["business", "finance", "consulting"],
        "min_edu": "bachelor",
        "description": "Analyzes business needs and proposes solutions."
    },
    "Cybersecurity Analyst": {
        "keywords": ["security", "network", "hacking", "protection", "cyber", "technology", "privacy"],
        "industry_boost": ["technology", "finance", "government", "defense"],
        "min_edu": "bachelor",
        "description": "Protects computer networks and systems from cyber threats."
    },
    "Financial Analyst": {
        "keywords": ["finance", "money", "accounting", "investing", "economics", "math", "excel"],
        "industry_boost": ["finance", "business", "banking"],
        "min_edu": "bachelor",
        "description": "Guides businesses and individuals in investment decisions."
    }
}

# =========================================================================
# SCORING WEIGHT CONFIGURATION
# =========================================================================
# These weights determine how much each factor contributes to the final score.
# Adjust these values to fine-tune the recommendation algorithm.

WEIGHTS = {
    "skill_match": 15,      # Points awarded per relevant skill match
    "interest_match": 10,   # Points awarded per interest alignment
    "industry_match": 20,   # Bonus for preferred industry fit
    "edu_bonus": 5          # Bonus for meeting education requirements
}


# =========================================================================
# CORE RECOMMENDATION ENGINE
# =========================================================================

class CareerAnalyzer:
    """
    Analyzes user profiles and generates career recommendations.

    This class encapsulates the scoring logic and provides methods
    to evaluate career matches based on multiple criteria. It uses
    a transparent, rule-based approach that can be easily explained
    to end users.
    """

    def __init__(self, weights: Dict):
        self.weights = weights

    def get_careers_from_firestore(self):
        """Fetch careers data from Firestore."""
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
        """Get careers data, with fallback to hardcoded data if Firestore fails."""
        firestore_careers = self.get_careers_from_firestore()
        if firestore_careers:
            return firestore_careers
        else:
            # Fallback to hardcoded data
            return CAREERS
    
    def normalize_input(self, text: str) -> str:
        """Normalize user input for consistent matching."""
        return text.strip().lower()
    
    def parse_comma_separated(self, input_str: str) -> Set[str]:
        """Parse comma-separated string into normalized set."""
        return set(self.normalize_input(item) for item in input_str.split(',') if item.strip())
    
    def calculate_match_score(self, user_tokens: Set[str], career_keywords: List[str]) -> int:
        """
        Calculate how many user tokens match career keywords.
        Uses fuzzy matching (substring) for better results.
        """
        matches = []
        for token in user_tokens:
            for keyword in career_keywords:
                if keyword in token or token in keyword:
                    matches.append(token)
                    break
        return matches
    
    def analyze(self, education: str, skills: str, interests: str, industry: str) -> List[Dict]:
        """
        Main analysis function that evaluates all careers against user profile.
        
        Args:
            education: User's education level (e.g., "Bachelor's Degree")
            skills: Comma-separated skills (e.g., "python, coding, analysis")
            interests: Comma-separated interests (e.g., "technology, helping people")
            industry: Preferred industry (e.g., "tech", "healthcare")
        
        Returns:
            List of career recommendations sorted by score (highest first)
        """
        results = []
        
        # Parse and normalize inputs
        skills_set = self.parse_comma_separated(skills)
        interests_set = self.parse_comma_separated(interests)
        industry_norm = self.normalize_input(industry)
        education_norm = self.normalize_input(education)
        
        # Evaluate each career
        for career_name, criteria in self.careers.items():
            score = 0
            reasons = []
            
            # 1. Skill Matching
            skill_matches = self.calculate_match_score(skills_set, criteria["keywords"])
            if skill_matches:
                score += len(skill_matches) * self.weights["skill_match"]
                reasons.append(f"Skills aligned: {', '.join(skill_matches[:3])}")
            
            # 2. Interest Matching
            interest_matches = self.calculate_match_score(interests_set, criteria["keywords"])
            if interest_matches:
                score += len(interest_matches) * self.weights["interest_match"]
                reasons.append(f"Interests aligned: {', '.join(interest_matches[:2])}")
            
            # 3. Industry Matching
            if industry_norm and any(ind in industry_norm for ind in criteria["industry_boost"]):
                score += self.weights["industry_match"]
                reasons.append(f"Matches preferred industry")
            
            # 4. Education Check
            # Accept if user has bachelor's, master's, or PhD for bachelor's requirement
            if ("bachelor" in education_norm or "master" in education_norm or 
                "phd" in education_norm or "doctorate" in education_norm):
                score += self.weights["edu_bonus"]
            
            # Only include careers with positive scores
            if score > 0:
                # Calculate confidence as a percentage
                # Max theoretical score: 4 skills(60) + 3 interests(30) + industry(20) + edu(5) = 115
                max_theoretical_score = 90
                confidence = min(int((score / max_theoretical_score) * 100), 99)
                
                results.append({
                    "career": career_name,
                    "score": score,
                    "confidence": confidence,
                    "description": criteria["description"],
                    "reason": ". ".join(reasons) + "." if reasons else "General match based on profile."
                })
        
        # Sort by score (descending) and return top 5
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:5]


# =========================================================================
# FLASK ROUTES
# =========================================================================

# Initialize the analyzer
analyzer = CareerAnalyzer(WEIGHTS)

@app.route('/')
def index():
    """Render the main page."""
    return render_template('index.html')

@app.route('/recommend', methods=['POST'])
def recommend():
    """
    Process form submission and return career recommendations.
    
    This endpoint handles POST requests from the form, extracts
    user data, runs the analysis, and returns results.
    """
    try:
        # Extract form data
        education = request.form.get('education', '')
        skills = request.form.get('skills', '')
        interests = request.form.get('interests', '')
        industry = request.form.get('industry', '')
        
        # Run analysis
        recommendations = analyzer.analyze(education, skills, interests, industry)
        
        # Render results
        return render_template(
            'index.html',
            recommendations=recommendations,
            form_data=request.form
        )
    
    except Exception as e:
        # Handle errors gracefully
        return render_template('index.html', error=f"An error occurred: {str(e)}")

if __name__ == '__main__':
    # Run the development server
    app.run(debug=True, host='0.0.0.0', port=5000)
