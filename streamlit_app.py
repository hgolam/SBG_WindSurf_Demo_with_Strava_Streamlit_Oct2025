"""
Streamlit Web Interface for Strava Athlete Details
Displays athlete information, statistics, and activities in a user-friendly web interface
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os
import sys

def load_test_results():
    """Load the latest regression test results"""
    try:
        with open('regression_test_log.md', 'r') as f:
            content = f.read()
        
        # Extract key metrics from the log
        lines = content.split('\n')
        test_info = {}
        
        for line in lines:
            if '**Total Tests**:' in line:
                test_info['total'] = line.split(':')[1].strip()
            elif '**Passed**:' in line:
                test_info['passed'] = line.split(':')[1].strip()
            elif '**Failed**:' in line:
                test_info['failed'] = line.split(':')[1].strip()
            elif '**Success Rate**:' in line:
                test_info['success_rate'] = line.split(':')[1].strip()
            elif 'Test Run:' in line:
                test_info['timestamp'] = line.split('Test Run:')[1].strip()
        
        return test_info, content
    except FileNotFoundError:
        return None, "No test results found"

def get_real_athlete_data():
    """Get real athlete data from Strava API"""
    try:
        # Import the GetAthleteDetails functions
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from GetAthleteDetails import refresh_access_token, get_athlete_info, get_athlete_stats
        
        # Get access token
        access_token = refresh_access_token()
        if not access_token:
            return get_mock_athlete_data()
        
        # Get athlete info (this will return the athlete_id and print info)
        import requests
        headers = {'Authorization': f'Bearer {access_token}'}
        response = requests.get('https://www.strava.com/api/v3/athlete', headers=headers)
        
        if response.status_code == 200:
            athlete_data = response.json()
            athlete_info = {
                'name': f"{athlete_data.get('firstname', '')} {athlete_data.get('lastname', '')}".strip(),
                'username': athlete_data.get('username', 'N/A'),
                'city': athlete_data.get('city', 'N/A'),
                'state': athlete_data.get('state', 'N/A'),
                'country': athlete_data.get('country', 'N/A'),
                'sex': athlete_data.get('sex', 'N/A'),
                'friend_count': athlete_data.get('friend_count', 'N/A'),
                'follower_count': athlete_data.get('follower_count', 'N/A'),
                'created_at': athlete_data.get('created_at', 'N/A'),
                'updated_at': athlete_data.get('updated_at', 'N/A')
            }
            
            # Get athlete stats
            stats_response = requests.get(f'https://www.strava.com/api/v3/athletes/{athlete_data["id"]}/stats', headers=headers)
            if stats_response.status_code == 200:
                stats_data = stats_response.json()
                stats = {
                    'total_rides': stats_data['all_ride_totals']['count'],
                    'total_ride_distance': stats_data['all_ride_totals']['distance'] / 1000,
                    'total_ride_elevation': stats_data['all_ride_totals']['elevation_gain'],
                    'total_runs': stats_data['all_run_totals']['count'],
                    'total_run_distance': stats_data['all_run_totals']['distance'] / 1000,
                    'total_swim_distance': stats_data['all_swim_totals']['distance'] / 1000
                }
            else:
                stats = get_mock_stats()
            
            # Get recent activities (requires activity:read or activity:read_all)
            activities = []
            try:
                acts_resp = requests.get(
                    'https://www.strava.com/api/v3/athlete/activities',
                    headers=headers,
                    params={'per_page': 20}
                )
                if acts_resp.status_code == 200:
                    raw_activities = acts_resp.json()
                    for a in raw_activities:
                        activities.append({
                            'id': a.get('id'),
                            'name': a.get('name'),
                            'type': a.get('type'),
                            # Convert meters to km
                            'distance': round((a.get('distance', 0.0) or 0.0) / 1000.0, 2),
                            # Convert seconds to minutes for display table
                            'moving_time': int((a.get('moving_time', 0) or 0) // 60),
                            'elapsed_time': int((a.get('elapsed_time', 0) or 0) // 60),
                            'elevation_gain': a.get('total_elevation_gain', 0),
                            'start_date': (a.get('start_date_local') or a.get('start_date') or '')[:10],
                            'kudos_count': a.get('kudos_count', 0),
                            'comment_count': a.get('comment_count', 0),
                            'achievement_count': a.get('achievement_count', 0),
                            # Convert m/s to km/h for charts
                            'average_speed': round((a.get('average_speed', 0.0) or 0.0) * 3.6, 2),
                            'max_speed': round((a.get('max_speed', 0.0) or 0.0) * 3.6, 2),
                            'has_heartrate': bool(a.get('has_heartrate')),
                            'average_heartrate': a.get('average_heartrate'),
                            'max_heartrate': a.get('max_heartrate')
                        })
                elif acts_resp.status_code in (401, 403):
                    # Insufficient permissions: leave activities empty to trigger UI hint
                    activities = []
                else:
                    activities = []
            except Exception:
                activities = []

            return athlete_info, stats, activities
        else:
            return get_mock_athlete_data()
    except Exception as e:
        st.error(f"Error fetching real data: {str(e)}")
        return get_mock_athlete_data()

def get_mock_athlete_data():
    """Get mock athlete data for display"""
    athlete_info = {
        'name': 'Has G',
        'username': 'hasuk',
        'city': 'San Francisco',
        'state': 'CA',
        'country': 'United States',
        'sex': 'M',
        'friend_count': 'N/A',
        'follower_count': 'N/A',
        'created_at': '2016-09-11T15:21:40Z',
        'updated_at': '2025-07-26T15:11:16Z'
    }
    
    stats = {
        'total_rides': 83,
        'total_ride_distance': 1036.73,
        'total_ride_elevation': 5689.6,
        'total_runs': 550,
        'total_run_distance': 5057.75,
        'total_swim_distance': 0.00
    }
    
    activities = [
        {
            'id': 12345678901,
            'name': 'Morning Run in Golden Gate Park',
            'type': 'Run',
            'distance': 8.50,
            'moving_time': 43,
            'elapsed_time': 45,
            'elevation_gain': 120,
            'start_date': '2024-09-10',
            'kudos_count': 12,
            'comment_count': 3,
            'achievement_count': 1,
            'average_speed': 11.84,
            'max_speed': 15.12,
            'has_heartrate': True,
            'average_heartrate': 165,
            'max_heartrate': 182
        },
        {
            'id': 12345678902,
            'name': 'Evening Bike Ride - Bay Trail',
            'type': 'Ride',
            'distance': 25.00,
            'moving_time': 60,
            'elapsed_time': 70,
            'elevation_gain': 200,
            'start_date': '2024-09-09',
            'kudos_count': 8,
            'comment_count': 1,
            'achievement_count': 0,
            'average_speed': 24.98,
            'max_speed': 45.00,
            'has_heartrate': True,
            'average_heartrate': 142,
            'max_heartrate': 168
        },
        {
            'id': 12345678903,
            'name': 'Weekend Long Run',
            'type': 'Run',
            'distance': 15.00,
            'moving_time': 90,
            'elapsed_time': 95,
            'elevation_gain': 300,
            'start_date': '2024-09-08',
            'kudos_count': 25,
            'comment_count': 7,
            'achievement_count': 2,
            'average_speed': 10.01,
            'max_speed': 13.68,
            'has_heartrate': True,
            'average_heartrate': 158,
            'max_heartrate': 175
        },
        {
            'id': 12345678904,
            'name': 'Recovery Swim',
            'type': 'Swim',
            'distance': 1.50,
            'moving_time': 30,
            'elapsed_time': 35,
            'elevation_gain': 0,
            'start_date': '2024-09-07',
            'kudos_count': 5,
            'comment_count': 0,
            'achievement_count': 0,
            'average_speed': 2.99,
            'max_speed': 4.32,
            'has_heartrate': False,
            'average_heartrate': None,
            'max_heartrate': None
        },
        {
            'id': 12345678905,
            'name': 'Hill Repeat Training',
            'type': 'Run',
            'distance': 6.00,
            'moving_time': 35,
            'elapsed_time': 40,
            'elevation_gain': 450,
            'start_date': '2024-09-06',
            'kudos_count': 15,
            'comment_count': 4,
            'achievement_count': 1,
            'average_speed': 10.30,
            'max_speed': 16.20,
            'has_heartrate': True,
            'average_heartrate': 172,
            'max_heartrate': 189
        }
    ]
    
    return athlete_info, stats, activities

def main():
    """Main Streamlit application"""
    try:
        st.set_page_config(
            page_title="Strava Athlete Dashboard",
            page_icon="🏃‍♂️",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        # Header
        st.title("🏃‍♂️ Strava Athlete Dashboard")
        st.markdown("---")
        
        # Sidebar with test results
        with st.sidebar:
            st.header("🧪 Regression Test Status")
            test_info, test_content = load_test_results()
            
            if test_info:
                if test_info.get('failed', '0') == '0':
                    st.success("✅ All Tests Passing")
                else:
                    st.error("❌ Some Tests Failing")
                
                st.metric("Total Tests", test_info.get('total', 'N/A'))
                st.metric("Success Rate", test_info.get('success_rate', 'N/A'))
                st.metric("Last Run", test_info.get('timestamp', 'N/A')[:10] if test_info.get('timestamp') else 'N/A')
                
                with st.expander("View Full Test Report"):
                    st.markdown(test_content)
            else:
                st.warning("No test results available")
            
            st.markdown("---")
            st.header("📊 Data Source")
            if 'data_source' in locals():
                if "Real" in data_source:
                    st.success(f"✅ {data_source}")
                else:
                    st.warning(f"⚠️ {data_source}")
            else:
                st.info("Loading data source...")

            st.markdown("---")
            st.header("⚙️ Display Settings")
            precision = st.radio(
                "Elevation decimal places",
                options=[1, 2, 3],
                index=2,
                horizontal=True,
                help="Choose how many decimal places to show for elevation (in km)."
            )
    except Exception as e:
        st.error(f"Error in sidebar setup: {str(e)}")
        return
    
    try:
        # Get athlete data - try real data first, fallback to mock
        try:
            athlete_info, stats, activities = get_real_athlete_data()
            data_source = "Real Strava Data"
        except:
            athlete_info, stats, activities = get_mock_athlete_data()
            data_source = "Demo Data (API Issues)"
        
        # Main content area
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.header("👤 Athlete Profile")
            
            # Profile information
            profile_col1, profile_col2 = st.columns(2)
            
            with profile_col1:
                st.subheader("Personal Info")
                st.write(f"**Name:** {athlete_info['name']}")
                st.write(f"**Username:** {athlete_info['username']}")
                st.write(f"**Location:** {athlete_info['city']}, {athlete_info['state']}, {athlete_info['country']}")
                st.write(f"**Gender:** {athlete_info['sex']}")
            
            with profile_col2:
                st.subheader("Social Stats")
                st.metric("Friends", athlete_info['friend_count'])
                st.metric("Followers", athlete_info['follower_count'])
                st.write(f"**Member Since:** {athlete_info['created_at'][:10]}")
        
        with col2:
            st.header("📈 Quick Stats")
            st.metric("Total Activities", stats['total_rides'] + stats['total_runs'])
            st.metric("Total Distance", f"{stats['total_ride_distance'] + stats['total_run_distance']:.1f} km")
            # Display total elevation in kilometers with selected precision
            total_elev_km = stats['total_ride_elevation'] / 1000
            st.metric("Total Elevation", f"{total_elev_km:.{precision}f} km")
    except Exception as e:
        st.error(f"Error loading athlete data: {str(e)}")
        return
    
    st.markdown("---")
    
    # Activity Statistics
    st.header("📊 Activity Statistics")
    
    stat_col1, stat_col2, stat_col3 = st.columns(3)
    
    with stat_col1:
        st.subheader("🚴‍♂️ Cycling")
        st.metric("Total Rides", stats['total_rides'])
        st.metric("Distance", f"{stats['total_ride_distance']:.1f} km")
        # Display cycling elevation in kilometers with selected precision
        ride_elev_km = stats['total_ride_elevation'] / 1000
        st.metric("Elevation", f"{ride_elev_km:.{precision}f} km")
    
    with stat_col2:
        st.subheader("🏃‍♂️ Running")
        st.metric("Total Runs", stats['total_runs'])
        st.metric("Distance", f"{stats['total_run_distance']:.1f} km")
    
    with stat_col3:
        st.subheader("🏊‍♂️ Swimming")
        st.metric("Distance", f"{stats['total_swim_distance']:.1f} km")
    
    # Activity breakdown chart
    activity_data = {
        'Activity Type': ['Cycling', 'Running', 'Swimming'],
        'Distance (km)': [stats['total_ride_distance'], stats['total_run_distance'], stats['total_swim_distance']],
        'Count': [stats['total_rides'], stats['total_runs'], 1]  # Assuming 1 swim session
    }
    
    chart_col1, chart_col2 = st.columns(2)
    
    with chart_col1:
        fig_distance = px.pie(
            values=activity_data['Distance (km)'],
            names=activity_data['Activity Type'],
            title="Distance by Activity Type",
            color_discrete_sequence=['#FF6B6B', '#4ECDC4', '#45B7D1']
        )
        st.plotly_chart(fig_distance, use_container_width=True)
    
    with chart_col2:
        fig_count = px.bar(
            x=activity_data['Activity Type'],
            y=activity_data['Count'],
            title="Activity Count by Type",
            color=activity_data['Activity Type'],
            color_discrete_sequence=['#FF6B6B', '#4ECDC4', '#45B7D1']
        )
        st.plotly_chart(fig_count, use_container_width=True)
    
    st.markdown("---")
    
    # Recent Activities (now shown before Activity Performance)
    st.header("🏃‍♂️ Recent Activities")
    
    if activities:
        # Convert activities to DataFrame
        df_activities = pd.DataFrame(activities)
    else:
        st.warning("⚠️ Activity data unavailable due to API permissions. Need 'activity:read_all' scope.")
        st.info("💡 **Analytics Suggestions Based on Available Data:**")
        st.markdown("""
        **1. Training Load Analysis** 📊
        - Track weekly/monthly distance trends across activities
        - Monitor elevation gain patterns for cycling vs running
        - Calculate training intensity distribution
        
        **2. Performance Progression Tracking** 📈
        - Analyze improvement in average speeds over time
        - Compare heart rate efficiency across different activity types
        - Identify peak performance periods and recovery patterns
        """)
        return
    
    # Show recent activities table
    st.subheader("Activity List")
    display_df = df_activities[['name', 'type', 'distance', 'moving_time', 'elevation_gain', 'start_date', 'kudos_count']].copy()
    display_df.columns = ['Activity Name', 'Type', 'Distance (km)', 'Time (min)', 'Elevation (m)', 'Date', 'Kudos']
    st.dataframe(display_df, use_container_width=True)

    st.markdown("---")

    # Activity Performance
    st.header("📈 Activity Performance")

    # Activity details and performance charts
    # Performance charts
    perf_col1, perf_col2 = st.columns(2)
    
    with perf_col1:
        # Distance over time
        fig_distance_time = px.line(
            df_activities,
            x='start_date',
            y='distance',
            color='type',
            title="Distance Over Time",
            labels={'distance': 'Distance (km)', 'start_date': 'Date'}
        )
        st.plotly_chart(fig_distance_time, use_container_width=True)
    
    with perf_col2:
        # Heart rate analysis (for activities with HR data)
        hr_activities = df_activities[df_activities['has_heartrate'] == True]
        if not hr_activities.empty:
            fig_hr = px.scatter(
                hr_activities,
                x='average_speed',
                y='average_heartrate',
                size='distance',
                color='type',
                title="Heart Rate vs Speed",
                labels={'average_speed': 'Average Speed (km/h)', 'average_heartrate': 'Average HR (bpm)'}
            )
            st.plotly_chart(fig_hr, use_container_width=True)
        else:
            st.info("No heart rate data available for recent activities")
    
    # Detailed activity view
    st.subheader("Activity Details")
    selected_activity = st.selectbox(
        "Select an activity to view details:",
        options=range(len(activities)),
        format_func=lambda x: f"{activities[x]['name']} ({activities[x]['type']})"
    )
    
    if selected_activity is not None:
        activity = activities[selected_activity]
        
        detail_col1, detail_col2, detail_col3 = st.columns(3)
        
        with detail_col1:
            st.write(f"**Activity:** {activity['name']}")
            st.write(f"**Type:** {activity['type']}")
            st.write(f"**Date:** {activity['start_date']}")
            st.write(f"**Distance:** {activity['distance']} km")
        
        with detail_col2:
            st.write(f"**Moving Time:** {activity['moving_time']} min")
            st.write(f"**Elapsed Time:** {activity['elapsed_time']} min")
            st.write(f"**Elevation Gain:** {activity['elevation_gain']} m")
            st.write(f"**Average Speed:** {activity['average_speed']} km/h")
        
        with detail_col3:
            st.write(f"**Kudos:** {activity['kudos_count']}")
            st.write(f"**Comments:** {activity['comment_count']}")
            st.write(f"**Achievements:** {activity['achievement_count']}")
            if activity['has_heartrate']:
                st.write(f"**Avg HR:** {activity['average_heartrate']} bpm")
                st.write(f"**Max HR:** {activity['max_heartrate']} bpm")
            else:
                st.write("**Heart Rate:** Not available")
    
    
    
    # Footer
    st.markdown("---")
    st.markdown("### 🔧 System Information")
    
    footer_col1, footer_col2 = st.columns(2)
    
    with footer_col1:
        st.info(f"**Data Source:** {data_source}")
        st.info("**Last Updated:** " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    
    with footer_col2:
        if test_info:
            test_status = "✅ Passing" if test_info.get('failed', '0') == '0' else "❌ Failing"
            st.info(f"**Test Status:** {test_status}")
            st.info(f"**Test Coverage:** {test_info.get('total', 'N/A')} tests")

if __name__ == "__main__":
    main()
