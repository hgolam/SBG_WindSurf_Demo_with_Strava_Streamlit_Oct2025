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

def get_recent_activities(access_token, per_page=5):
    headers = {'Authorization': f'Bearer {access_token}'}
    url = f'https://www.strava.com/api/v3/athlete/activities?per_page={per_page}'
    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        activities = response.json()
        print(f"\n--- Last {len(activities)} Activities ---")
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
            print(f"  Average Speed: {activity.get('average_speed', 0) * 3.6:.2f} km/h")
            print(f"  Max Speed: {activity.get('max_speed', 0) * 3.6:.2f} km/h")
            print(f"  Has Heartrate: {activity.get('has_heartrate', False)}")
            avg_hr = activity.get('average_heartrate', 'N/A')
            max_hr = activity.get('max_heartrate', 'N/A')
            print(f"  Average HR: {avg_hr}")
            print(f"  Max HR: {max_hr}")
    else:
        print("Failed to fetch recent activities:", response.text)

# --- MAIN FLOW ---

# Uncomment this block ONLY ONCE to exchange your auth code for tokens
# Then update .env with the new REFRESH_TOKEN and comment this block again
#tokens = exchange_code_for_tokens(os.getenv("STRAVA_AUTH_CODE"))

# Normal flow after refresh_token is configured
access_token = refresh_access_token()
if access_token:
    athlete_id = get_athlete_info(access_token)
    if athlete_id:
        get_athlete_stats(access_token, athlete_id)
        get_recent_activities(access_token, per_page=5)
