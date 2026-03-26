# SBG_WindSurf_Demo_with_Strava_Streamlit_Oct2025

Strava + Streamlit demo project prepared for SBG.

## Setup

1. Create credentials file from template:
   `cp str_credentials.env.example str_credentials.env`
2. Fill in your Strava values in `str_credentials.env`.
3. Install dependencies:
   `pip install -r requirements.txt`
4. Run the Streamlit app:
   `streamlit run streamlit_app.py`

## Security Notes

- Do not commit `str_credentials.env`.
- Keep all tokens and secrets out of source control.
