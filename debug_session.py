
import requests
import json

# Test the login flow
BASE_URL = "http://localhost:5000"

def test_session_flow():
    # Step 1: Login
    print("1. Logging in...")
    login_data = {"username": "testuser"}
    login_response = requests.post(f"{BASE_URL}/", json=login_data)
    print(f"Login Response: {login_response.status_code}")
    print(f"Login JSON: {login_response.json()}")
    
    # Get cookies from login
    cookies = login_response.cookies
    print(f"Cookies: {cookies}")
    
    # Step 2: Select subject
    print("\n2. Selecting subject...")
    subject_data = {"subject": "Mathematics"}
    subject_response = requests.post(
        f"{BASE_URL}/subject", 
        json=subject_data,
        cookies=cookies
    )
    print(f"Subject Response: {subject_response.status_code}")
    print(f"Subject JSON: {subject_response.json()}")
    
    # Step 3: Access quiz page
    print("\n3. Accessing quiz page...")
    quiz_response = requests.get(f"{BASE_URL}/quiz", cookies=cookies)
    print(f"Quiz Response: {quiz_response.status_code}")
    
    # Step 4: Debug session
    print("\n4. Debugging session...")
    debug_response = requests.get(f"{BASE_URL}/debug/session", cookies=cookies)
    print(f"Debug Response: {debug_response.status_code}")
    if debug_response.status_code == 200:
        print(f"Session data: {debug_response.json()}")
    
    # Step 5: Get questions
    print("\n5. Getting questions...")
    questions_response = requests.get(f"{BASE_URL}/api/questions", cookies=cookies)
    print(f"Questions Response: {questions_response.status_code}")
    print(f"Questions JSON: {questions_response.json()}")

if __name__ == "__main__":
    test_session_flow()
