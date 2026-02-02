import requests

try:
    # Test Index
    print("Testing GET / ...")
    r = requests.get("http://127.0.0.1:5000")
    if r.status_code == 200:
        print("GET / passed.")
    else:
        print(f"GET / failed with {r.status_code}")

    # Test Recommendation
    print("Testing POST /recommend ...")
    data = {
        "education": "Bachelor's Degree",
        "skills": "python, coding, analysis",
        "interests": "technology",
        "industry": "tech"
    }
    r = requests.post("http://127.0.0.1:5000/recommend", data=data)
    if r.status_code == 200:
        if "Software Developer" in r.text:
            print("POST /recommend passed (found 'Software Developer').")
        else:
            print("POST /recommend passed but didn't find expected career.")
    else:
        print(f"POST /recommend failed with {r.status_code}")

except Exception as e:
    print(f"Test failed with error: {e}")
