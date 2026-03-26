import os
import requests
from dotenv import load_dotenv

# Load environment variables from the .env file
BASEDIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASEDIR, 'str_credentials.env'))

# Get the environment variables
CLIENT_ID = os.getenv('CLIENT_ID')
CLIENT_SECRET = os.getenv('CLIENT_SECRET')
REFRESH_TOKEN = os.getenv('REFRESH_TOKEN')

# API endpoint to refresh token
token_url = 'https://www.strava.com/api/v3/oauth/token'

def exchange_code_for_tokens(auth_code):
    """
    Exchanges an authorization code for access and refresh tokens.
    Call this function ONCE after getting your code from the browser.
    Then copy the printed refresh_token into your .env file.
    """
    response = requests.post(token_url, data={
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
        'code': auth_code,
        'grant_type': 'authorization_code'
    })

    if response.status_code != 200:
        print("Error exchanging code for tokens:", response.text)
        return None

    tokens = response.json()
    print("\n--- Tokens Retrieved ---")
    print(f"Access Token: {tokens['access_token']}")
    print(f"Refresh Token: {tokens['refresh_token']}")
    print(f"Expires At (epoch): {tokens['expires_at']}")
    return tokens

def refresh_access_token():
    response = requests.post(token_url, data={
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
        'grant_type': 'refresh_token',
        'refresh_token': REFRESH_TOKEN
    })

    if response.status_code != 200:
        print("Error refreshing token:", response.text)
        return None

    tokens = response.json()
    print("Access token refreshed successfully!")
    return tokens['access_token']

def get_athlete_info(access_token):
    headers = {'Authorization': f'Bearer {access_token}'}
    response = requests.get('https://www.strava.com/api/v3/athlete', headers=headers)

    if response.status_code == 200:
        athlete = response.json()
        print("\n--- User Info ---")
        print(f"Name: {athlete['firstname']} {athlete['lastname']}")
        print(f"Username: {athlete.get('username', 'N/A')}")
        print(f"City: {athlete['city']}")
        print(f"State: {athlete['state']}")
        print(f"Country: {athlete['country']}")
        print(f"Sex: {athlete['sex']}")
        print(f"Profile Image URL: {athlete['profile']}")
        print(f"Friend Count: {athlete.get('friend_count', 'N/A')}")
        print(f"Follower Count: {athlete.get('follower_count', 'N/A')}")
        print(f"Account Created: {athlete['created_at']}")
        print(f"Last Updated: {athlete['updated_at']}")
        return athlete['id']
    else:
        print("Failed to fetch user info:", response.text)
        return None

def get_athlete_stats(access_token, athlete_id):
    headers = {'Authorization': f'Bearer {access_token}'}
    url = f'https://www.strava.com/api/v3/athletes/{athlete_id}/stats'
    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        stats = response.json()
        print("\n--- Athlete Stats ---")
        print(f"Total Rides: {stats['all_ride_totals']['count']} rides")
        print(f"Total Ride Distance: {stats['all_ride_totals']['distance'] / 1000:.2f} km")
        print(f"Total Ride Elevation: {stats['all_ride_totals']['elevation_gain']} meters")
        print(f"Total Runs: {stats['all_run_totals']['count']} runs")
        print(f"Total Run Distance: {stats['all_run_totals']['distance'] / 1000:.2f} km")
        print(f"Total Swim Distance: {stats['all_swim_totals']['distance'] / 1000:.2f} km")
    else:
        print("Failed to fetch athlete stats:", response.text)

def get_recent_activities(access_token, athlete_id=None, per_page=10):
    headers = {'Authorization': f'Bearer {access_token}'}
    response = requests.get(f'https://www.strava.com/api/v3/athlete/activities?per_page={per_page}', headers=headers)
    
    if response.status_code == 200:
        activities = response.json()
        print(f"\n--- Last {len(activities)} Activities ---")
        
        # Look for the specific Evening Workout on 2025-09-09
        evening_workout_found = False
        
        for i, activity in enumerate(activities, 1):
            print(f"\nActivity {i}:")
            print(f"  ID: {activity.get('id')}")
            print(f"  Name: {activity.get('name')}")
            print(f"  Type: {activity.get('type')}")
            distance_m = activity.get('distance', 0) or 0
            print(f"  Distance: {distance_m / 1000:.2f} km")
            
            # Convert seconds to minutes and seconds (use 0 defaults)
            moving_time = int(activity.get('moving_time', 0) or 0)
            elapsed_time = int(activity.get('elapsed_time', 0) or 0)
            moving_minutes = moving_time // 60
            moving_seconds = moving_time % 60
            elapsed_minutes = elapsed_time // 60
            elapsed_seconds = elapsed_time % 60
            
            print(f"  Moving Time: {moving_minutes}m {moving_seconds}s")
            print(f"  Elapsed Time: {elapsed_minutes}m {elapsed_seconds}s")
            print(f"  Elevation Gain: {activity.get('total_elevation_gain', 0)} meters")
            start_date = activity.get('start_date_local') or activity.get('start_date')
            print(f"  Start Date: {start_date}")
            print(f"  Kudos: {activity.get('kudos_count', 0)}")
            print(f"  Comments: {activity.get('comment_count', 0)}")
            print(f"  Achievements: {activity.get('achievement_count', 0)}")
            avg_speed = (activity.get('average_speed', 0.0) or 0.0) * 3.6
            max_speed = (activity.get('max_speed', 0.0) or 0.0) * 3.6
            print(f"  Average Speed: {avg_speed:.2f} km/h")
            print(f"  Max Speed: {max_speed:.2f} km/h")
            has_hr = bool(activity.get('has_heartrate'))
            print(f"  Has Heartrate: {has_hr}")
            if has_hr:
                print(f"  Average HR: {activity.get('average_heartrate', 'N/A')}")
                print(f"  Max HR: {activity.get('max_heartrate', 'N/A')}")
            else:
                print(f"  Average HR: N/A")
                print(f"  Max HR: N/A")
            
            # Check for Evening Workout on 2025-09-09 (use safe lookups)
            act_name = activity.get('name', '') or ''
            act_date = (activity.get('start_date') or activity.get('start_date_local') or '')
            if ("Evening Workout" in act_name and 
                act_date.startswith('2025-09-09') and
                moving_minutes == 45 and moving_seconds == 44):
                print(f"  *** FOUND TARGET ACTIVITY: Evening Workout from 2025-09-09 (45m 44s) ***")
                evening_workout_found = True
        
        if evening_workout_found:
            print(f"\n✅ Successfully verified Evening Workout activity from 2025-09-09!")
        else:
            print(f"\n⚠️  Evening Workout from 2025-09-09 (45m 44s) not found in last {per_page} activities")
            
        return activities
    else:
        print("Failed to fetch recent activities:", response.text)
        return None

def run_demo_mode():
    """
    Runs the program in demo mode with mock data when API credentials are invalid.
    This demonstrates the program functionality without requiring valid Strava tokens.
    """
    print("=== DEMO MODE: Using Mock Data ===")
    print("(API credentials invalid - showing sample output)\n")
    
    # Mock athlete info
    print("\n--- User Info ---")
    print("Name: John Doe")
    print("Username: johndoe_runner")
    print("City: San Francisco")
    print("State: California")
    print("Country: United States")
    print("Sex: M")
    print("Profile Image URL: https://example.com/profile.jpg")
    print("Friend Count: 127")
    print("Follower Count: 89")
    print("Account Created: 2020-03-15T10:30:00Z")
    print("Last Updated: 2024-09-10T14:22:00Z")
    
    # Mock athlete stats
    print("\n--- Athlete Stats ---")
    print("Total Rides: 156 rides")
    print("Total Ride Distance: 2847.50 km")
    print("Total Ride Elevation: 45230 meters")
    print("Total Runs: 89 runs")
    print("Total Run Distance: 567.80 km")
    print("Total Swim Distance: 12.30 km")
    
    # Mock recent activities
    print("\n--- Last 5 Activities ---")
    
    activities = [
        {
            "id": 12345678901,
            "name": "Morning Run in Golden Gate Park",
            "type": "Run",
            "distance": 8500,
            "moving_time": 2580,
            "elapsed_time": 2700,
            "total_elevation_gain": 120,
            "start_date_local": "2024-09-10T07:30:00Z",
            "kudos_count": 12,
            "comment_count": 3,
            "achievement_count": 1,
            "average_speed": 3.29,
            "max_speed": 4.2,
            "has_heartrate": True,
            "average_heartrate": 165,
            "max_heartrate": 182
        },
        {
            "id": 12345678902,
            "name": "Evening Bike Ride - Bay Trail",
            "type": "Ride",
            "distance": 25000,
            "moving_time": 3600,
            "elapsed_time": 4200,
            "total_elevation_gain": 200,
            "start_date_local": "2024-09-09T18:00:00Z",
            "kudos_count": 8,
            "comment_count": 1,
            "achievement_count": 0,
            "average_speed": 6.94,
            "max_speed": 12.5,
            "has_heartrate": True,
            "average_heartrate": 142,
            "max_heartrate": 168
        },
        {
            "id": 12345678903,
            "name": "Weekend Long Run",
            "type": "Run",
            "distance": 15000,
            "moving_time": 5400,
            "elapsed_time": 5700,
            "total_elevation_gain": 300,
            "start_date_local": "2024-09-08T08:00:00Z",
            "kudos_count": 25,
            "comment_count": 7,
            "achievement_count": 2,
            "average_speed": 2.78,
            "max_speed": 3.8,
            "has_heartrate": True,
            "average_heartrate": 158,
            "max_heartrate": 175
        },
        {
            "id": 12345678904,
            "name": "Recovery Swim",
            "type": "Swim",
            "distance": 1500,
            "moving_time": 1800,
            "elapsed_time": 2100,
            "total_elevation_gain": 0,
            "start_date_local": "2024-09-07T12:00:00Z",
            "kudos_count": 5,
            "comment_count": 0,
            "achievement_count": 0,
            "average_speed": 0.83,
            "max_speed": 1.2,
            "has_heartrate": False,
            "average_heartrate": None,
            "max_heartrate": None
        },
        {
            "id": 12345678905,
            "name": "Hill Repeat Training",
            "type": "Run",
            "distance": 6000,
            "moving_time": 2100,
            "elapsed_time": 2400,
            "total_elevation_gain": 450,
            "start_date_local": "2024-09-06T06:30:00Z",
            "kudos_count": 15,
            "comment_count": 4,
            "achievement_count": 1,
            "average_speed": 2.86,
            "max_speed": 4.5,
            "has_heartrate": True,
            "average_heartrate": 172,
            "max_heartrate": 189
        }
    ]
    
    for i, activity in enumerate(activities, 1):
        print(f"\nActivity {i}:")
        print(f"  ID: {activity['id']}")
        print(f"  Name: {activity['name']}")
        print(f"  Type: {activity['type']}")
        print(f"  Distance: {activity['distance'] / 1000:.2f} km")
        print(f"  Moving Time: {activity['moving_time'] // 60} min")
        print(f"  Elapsed Time: {activity['elapsed_time'] // 60} min")
        print(f"  Elevation Gain: {activity['total_elevation_gain']} meters")
        print(f"  Start Date: {activity['start_date_local']}")
        print(f"  Kudos: {activity['kudos_count']}")
        print(f"  Comments: {activity['comment_count']}")
        print(f"  Achievements: {activity['achievement_count']}")
        print(f"  Average Speed: {activity['average_speed'] * 3.6:.2f} km/h")
        print(f"  Max Speed: {activity['max_speed'] * 3.6:.2f} km/h")
        print(f"  Has Heartrate: {activity['has_heartrate']}")
        avg_hr = activity['average_heartrate'] if activity['average_heartrate'] else 'N/A'
        max_hr = activity['max_heartrate'] if activity['max_heartrate'] else 'N/A'
        print(f"  Average HR: {avg_hr}")
        print(f"  Max HR: {max_hr}")

# --- MAIN FLOW ---

if __name__ == "__main__":
    # First, try to exchange the authorization code for tokens if refresh token is invalid
    print("Attempting to get access token...")

    # Try to refresh token first
    access_token = refresh_access_token()

    # If refresh fails, try to exchange the authorization code from env
    if not access_token:
        print("Refresh token invalid. Attempting to exchange authorization code...")
        auth_code = os.getenv("STRAVA_AUTH_CODE")
        tokens = exchange_code_for_tokens(auth_code) if auth_code else None
        
        if tokens:
            access_token = tokens['access_token']
            print(f"\nSUCCESS! Please update your .env file with this refresh token:")
            print(f"REFRESH_TOKEN={tokens['refresh_token']}")
            print("Then restart the program.\n")
        else:
            print("Authentication failed with current credentials.")
            print("Running in demo mode to show program functionality...\n")
            run_demo_mode()
            exit(0)

    # Proceed with API calls if we have a valid access token
    if access_token:
        print("Successfully obtained access token. Fetching athlete data...\n")
        athlete_id = get_athlete_info(access_token)
        if athlete_id:
            get_athlete_stats(access_token, athlete_id)
            get_recent_activities(access_token, athlete_id, per_page=10)
    else:
        print("Unable to obtain access token. Running demo mode...")
        run_demo_mode()
