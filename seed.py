import firebase_admin
from firebase_admin import credentials, firestore

# Initialize Firebase
cred = credentials.Certificate('firebase-key.json')
firebase_admin.initialize_app(cred)
db = firestore.client()

# Career Database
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

def seed_careers():
    careers_ref = db.collection('careers')
    for career_name, data in CAREERS.items():
        # Create a valid document ID by replacing spaces and special characters
        doc_id = career_name.replace(' ', '_').replace('/', '_').replace('-', '_')
        doc_ref = careers_ref.document(doc_id)
        if not doc_ref.get().exists:
            # Add the original career name to the data
            data_with_name = data.copy()
            data_with_name['name'] = career_name
            doc_ref.set(data_with_name)
            print(f"Seeded {career_name}")
        else:
            print(f"{career_name} already exists")

if __name__ == '__main__':
    seed_careers()
    print("Seeding complete.")
