import firebase_admin
from firebase_admin import credentials, firestore

# Initialize Firebase
cred = credentials.Certificate('firebase-key.json')
firebase_admin.initialize_app(cred)
db = firestore.client()

# Check if careers collection exists and has data
careers_ref = db.collection('careers')
docs = careers_ref.stream()

careers = []
for doc in docs:
    data = doc.to_dict()
    careers.append({'id': doc.id, 'name': data.get('name', 'Unknown')})

print(f'Found {len(careers)} careers in Firebase:')
for career in careers:
    print(f'- {career["name"]} ({career["id"]})')
