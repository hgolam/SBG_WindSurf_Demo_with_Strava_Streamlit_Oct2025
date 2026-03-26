#!/usr/bin/env python3
"""
Test alternative Strava API endpoints that might work with current permissions
"""

import os
import requests
from dotenv import load_dotenv

# Load environment variables
BASEDIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASEDIR, 'str_credentials.env'))

CLIENT_ID = os.getenv('CLIENT_ID')
CLIENT_SECRET = os.getenv('CLIENT_SECRET')
REFRESH_TOKEN = os.getenv('REFRESH_TOKEN')

def refresh_access_token():
    """Refresh the access token"""
    token_url = 'https://www.strava.com/api/v3/oauth/token'
    response = requests.post(token_url, data={
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
        'grant_type': 'refresh_token',
        'refresh_token': REFRESH_TOKEN
    })
    
    if response.status_code == 200:
        return response.json()['access_token']
    else:
        print("Error refreshing token:", response.text)
        return None

def test_endpoint(access_token, endpoint_name, url, params=None):
    """Test a specific API endpoint"""
    headers = {'Authorization': f'Bearer {access_token}'}
    try:
        response = requests.get(url, headers=headers, params=params)
        print(f"\n=== {endpoint_name} ===")
        print(f"URL: {url}")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list):
                print(f"Results: {len(data)} items")
                if data:
                    print("Sample item keys:", list(data[0].keys()) if data else "No items")
            else:
                print("Result keys:", list(data.keys()) if isinstance(data, dict) else "Not a dict")
            return data
        else:
            print(f"Error: {response.text}")
            return None
    except Exception as e:
        print(f"Exception: {str(e)}")
        return None

def main():
    """Test various Strava API endpoints"""
    access_token = refresh_access_token()
    if not access_token:
        print("Failed to get access token")
        return
    
    print("Testing alternative Strava API endpoints...")
    
    # Get athlete ID first
    athlete_response = requests.get('https://www.strava.com/api/v3/athlete', 
                                  headers={'Authorization': f'Bearer {access_token}'})
    if athlete_response.status_code != 200:
        print("Failed to get athlete info")
        return
    
    athlete_id = athlete_response.json()['id']
    print(f"Athlete ID: {athlete_id}")
    
    # Test various endpoints
    endpoints = [
        # Activities endpoint (we know this fails)
        ("Activities (per_page=10)", "https://www.strava.com/api/v3/athlete/activities", {"per_page": 10}),
        ("Activities (per_page=5)", "https://www.strava.com/api/v3/athlete/activities", {"per_page": 5}),
        
        # Athlete zones (might give training data)
        ("Heart Rate Zones", f"https://www.strava.com/api/v3/athlete/zones", None),
        
        # Athlete stats (we know this works)
        ("Athlete Stats", f"https://www.strava.com/api/v3/athletes/{athlete_id}/stats", None),
        
        # Clubs (might show recent club activities)
        ("Athlete Clubs", "https://www.strava.com/api/v3/athlete/clubs", None),
        
        # Following/followers activities (might work with different permissions)
        ("Following Activities", "https://www.strava.com/api/v3/activities/following", {"per_page": 10}),
        
        # Segments (might show recent segment efforts)
        ("Starred Segments", "https://www.strava.com/api/v3/segments/starred", None),
        
        # Try different activity endpoints
        ("Activities with before/after", "https://www.strava.com/api/v3/athlete/activities", 
         {"per_page": 10, "before": "1735689600", "after": "1704067200"}),  # 2024 activities
    ]
    
    results = {}
    for name, url, params in endpoints:
        result = test_endpoint(access_token, name, url, params)
        results[name] = result
    
    # Summary
    print("\n" + "="*50)
    print("SUMMARY OF WORKING ENDPOINTS:")
    print("="*50)
    
    for name, result in results.items():
        if result is not None:
            if isinstance(result, list) and len(result) > 0:
                print(f"✅ {name}: {len(result)} items")
            elif isinstance(result, dict):
                print(f"✅ {name}: Success (dict with {len(result)} keys)")
            else:
                print(f"⚠️  {name}: Success but empty")
        else:
            print(f"❌ {name}: Failed")

if __name__ == "__main__":
    main()
