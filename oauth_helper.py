#!/usr/bin/env python3
"""
Strava OAuth Helper
Generates the authorization URL and helps with token exchange
"""

import os
from dotenv import load_dotenv

# Load environment variables
BASEDIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASEDIR, 'str_credentials.env'))

CLIENT_ID = os.getenv('CLIENT_ID')
CLIENT_SECRET = os.getenv('CLIENT_SECRET')

def generate_auth_url():
    """Generate the Strava authorization URL"""
    redirect_uri = "http://localhost"
    scope = "read,activity:read_all,profile:read_all"
    
    auth_url = (
        f"https://www.strava.com/oauth/authorize?"
        f"client_id={CLIENT_ID}&"
        f"response_type=code&"
        f"redirect_uri={redirect_uri}&"
        f"approval_prompt=force&"
        f"scope={scope}"
    )
    
    return auth_url

if __name__ == "__main__":
    print("Strava OAuth Setup")
    print("=" * 50)
    print(f"Client ID: {CLIENT_ID}")
    print(f"Client Secret: {CLIENT_SECRET[:10]}...")
    print()
    print("Step 1: Visit this URL to authorize the application:")
    print(generate_auth_url())
    print()
    print("Step 2: After authorization, you'll be redirected to:")
    print("http://localhost/?state=&code=AUTHORIZATION_CODE&scope=read,activity:read_all,profile:read_all")
    print()
    print("Step 3: Copy the 'code' parameter from the URL and use it in GetAthleteDetails.py")
    print("        Uncomment line 132 and replace the code value with your authorization code")
    print("        Then run the script once to get your refresh token")
