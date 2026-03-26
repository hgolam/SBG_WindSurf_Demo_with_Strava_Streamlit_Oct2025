#!/usr/bin/env python3
"""
Explore club activities and segment efforts as alternative data sources
"""

import os
import requests
from dotenv import load_dotenv
from datetime import datetime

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

def get_club_activities(access_token, club_id, per_page=10):
    """Get recent activities from a specific club"""
    headers = {'Authorization': f'Bearer {access_token}'}
    url = f"https://www.strava.com/api/v3/clubs/{club_id}/activities"
    
    try:
        response = requests.get(url, headers=headers, params={"per_page": per_page})
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Club {club_id} activities error: {response.text}")
            return None
    except Exception as e:
        print(f"Exception getting club activities: {str(e)}")
        return None

def get_segment_efforts(access_token, segment_id, per_page=10):
    """Get recent efforts on a specific segment"""
    headers = {'Authorization': f'Bearer {access_token}'}
    url = f"https://www.strava.com/api/v3/segments/{segment_id}/all_efforts"
    
    try:
        response = requests.get(url, headers=headers, params={"per_page": per_page})
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Segment {segment_id} efforts error: {response.text}")
            return None
    except Exception as e:
        print(f"Exception getting segment efforts: {str(e)}")
        return None

def main():
    """Explore clubs and segments for activity-like data"""
    access_token = refresh_access_token()
    if not access_token:
        print("Failed to get access token")
        return
    
    headers = {'Authorization': f'Bearer {access_token}'}
    
    print("🔍 Exploring alternative data sources...")
    
    # Get clubs
    clubs_response = requests.get("https://www.strava.com/api/v3/athlete/clubs", headers=headers)
    if clubs_response.status_code == 200:
        clubs = clubs_response.json()
        print(f"\n📍 Found {len(clubs)} clubs:")
        
        for i, club in enumerate(clubs[:3]):  # Check first 3 clubs
            print(f"\nClub {i+1}: {club['name']} (ID: {club['id']})")
            print(f"  Members: {club['member_count']}, Sport: {club.get('sport_type', 'N/A')}")
            
            # Try to get club activities
            club_activities = get_club_activities(access_token, club['id'], 5)
            if club_activities:
                print(f"  ✅ Club activities: {len(club_activities)} recent activities")
                if club_activities:
                    activity = club_activities[0]
                    print(f"    Latest: {activity.get('name', 'N/A')} by {activity.get('athlete', {}).get('firstname', 'Unknown')}")
            else:
                print(f"  ❌ No club activities accessible")
    
    # Get starred segments
    segments_response = requests.get("https://www.strava.com/api/v3/segments/starred", headers=headers)
    if segments_response.status_code == 200:
        segments = segments_response.json()
        print(f"\n⭐ Found {len(segments)} starred segments:")
        
        for i, segment in enumerate(segments):
            print(f"\nSegment {i+1}: {segment['name']} (ID: {segment['id']})")
            print(f"  Distance: {segment['distance']/1000:.2f} km, Grade: {segment['average_grade']:.1f}%")
            
            # Try to get segment efforts
            efforts = get_segment_efforts(access_token, segment['id'], 5)
            if efforts:
                print(f"  ✅ Segment efforts: {len(efforts)} recent efforts")
                if efforts:
                    effort = efforts[0]
                    print(f"    Latest effort: {effort.get('elapsed_time', 'N/A')}s on {effort.get('start_date', 'N/A')[:10]}")
            else:
                print(f"  ❌ No segment efforts accessible")
    
    # Try athlete KOMs/QOMs (might show recent achievements)
    koms_response = requests.get(f"https://www.strava.com/api/v3/athletes/17482059/koms", 
                                headers=headers, params={"per_page": 5})
    print(f"\n🏆 KOMs/QOMs status: {koms_response.status_code}")
    if koms_response.status_code == 200:
        koms = koms_response.json()
        print(f"  Found {len(koms)} KOMs/QOMs")
    else:
        print(f"  Error: {koms_response.text}")
    
    print("\n" + "="*60)
    print("ALTERNATIVE DATA SOURCES SUMMARY:")
    print("="*60)
    print("✅ Athlete Stats: Aggregate totals (rides, runs, distances)")
    print("✅ Clubs: Access to club member activities (19 clubs available)")
    print("✅ Starred Segments: 2 segments with potential effort history")
    print("❌ Direct Activities: Requires 'activity:read_all' permission")
    print("❌ Heart Rate Zones: Requires 'profile:read_all' permission")
    print("\n💡 RECOMMENDATION:")
    print("Club activities might provide recent workout data from other members,")
    print("but won't show your personal 'Evening Workout' from 2025-09-09.")
    print("For your specific activities, you'll need to re-authorize with proper permissions.")

if __name__ == "__main__":
    main()
