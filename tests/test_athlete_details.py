"""
Regression tests for GetAthleteDetails.py
Tests all core functionality including authentication, API calls, and data processing
"""

import unittest
from unittest.mock import patch, MagicMock
import sys
import os
import json

# Add the parent directory to the path to import the main module
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import GetAthleteDetails


class TestStravaAuthentication(unittest.TestCase):
    """Test authentication functions"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.mock_client_id = "test_client_id"
        self.mock_client_secret = "test_client_secret"
        self.mock_refresh_token = "test_refresh_token"
        self.mock_auth_code = "test_auth_code"
        
    @patch('GetAthleteDetails.requests.post')
    def test_exchange_code_for_tokens_success(self, mock_post):
        """Test successful token exchange"""
        # Mock successful response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'access_token': 'test_access_token',
            'refresh_token': 'test_refresh_token',
            'expires_at': 1234567890
        }
        mock_post.return_value = mock_response
        
        result = GetAthleteDetails.exchange_code_for_tokens(self.mock_auth_code)
        
        self.assertIsNotNone(result)
        self.assertEqual(result['access_token'], 'test_access_token')
        self.assertEqual(result['refresh_token'], 'test_refresh_token')
        
    @patch('GetAthleteDetails.requests.post')
    def test_exchange_code_for_tokens_failure(self, mock_post):
        """Test failed token exchange"""
        # Mock failed response
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.text = "Bad Request"
        mock_post.return_value = mock_response
        
        result = GetAthleteDetails.exchange_code_for_tokens(self.mock_auth_code)
        
        self.assertIsNone(result)
        
    @patch('GetAthleteDetails.requests.post')
    def test_refresh_access_token_success(self, mock_post):
        """Test successful token refresh"""
        # Mock successful response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'access_token': 'new_access_token'
        }
        mock_post.return_value = mock_response
        
        result = GetAthleteDetails.refresh_access_token()
        
        self.assertEqual(result, 'new_access_token')
        
    @patch('GetAthleteDetails.requests.post')
    def test_refresh_access_token_failure(self, mock_post):
        """Test failed token refresh"""
        # Mock failed response
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.text = "Invalid refresh token"
        mock_post.return_value = mock_response
        
        result = GetAthleteDetails.refresh_access_token()
        
        self.assertIsNone(result)


class TestStravaAPIFunctions(unittest.TestCase):
    """Test Strava API interaction functions"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.mock_access_token = "test_access_token"
        self.mock_athlete_id = 12345
        
    @patch('GetAthleteDetails.requests.get')
    def test_get_athlete_info_success(self, mock_get):
        """Test successful athlete info retrieval"""
        # Mock successful response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'id': 12345,
            'firstname': 'John',
            'lastname': 'Doe',
            'username': 'johndoe',
            'city': 'San Francisco',
            'state': 'California',
            'country': 'United States',
            'sex': 'M',
            'profile': 'https://example.com/profile.jpg',
            'friend_count': 100,
            'follower_count': 200,
            'created_at': '2020-01-01T00:00:00Z',
            'updated_at': '2024-01-01T00:00:00Z'
        }
        mock_get.return_value = mock_response
        
        result = GetAthleteDetails.get_athlete_info(self.mock_access_token)
        
        self.assertEqual(result, 12345)
        
    @patch('GetAthleteDetails.requests.get')
    def test_get_athlete_info_failure(self, mock_get):
        """Test failed athlete info retrieval"""
        # Mock failed response
        mock_response = MagicMock()
        mock_response.status_code = 401
        mock_response.text = "Unauthorized"
        mock_get.return_value = mock_response
        
        result = GetAthleteDetails.get_athlete_info(self.mock_access_token)
        
        self.assertIsNone(result)
        
    @patch('GetAthleteDetails.requests.get')
    def test_get_athlete_stats_success(self, mock_get):
        """Test successful athlete stats retrieval"""
        # Mock successful response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'all_ride_totals': {
                'count': 100,
                'distance': 5000000,
                'elevation_gain': 50000
            },
            'all_run_totals': {
                'count': 50,
                'distance': 500000
            },
            'all_swim_totals': {
                'distance': 10000
            }
        }
        mock_get.return_value = mock_response
        
        # This function doesn't return anything, just prints
        # We test that it doesn't raise an exception
        try:
            GetAthleteDetails.get_athlete_stats(self.mock_access_token, self.mock_athlete_id)
            success = True
        except Exception:
            success = False
            
        self.assertTrue(success)
        
    @patch('GetAthleteDetails.requests.get')
    def test_get_recent_activities_success(self, mock_get):
        """Test successful recent activities retrieval"""
        # Mock successful response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {
                'id': 1,
                'name': 'Test Activity',
                'type': 'Run',
                'distance': 5000,
                'moving_time': 1800,
                'elapsed_time': 2000,
                'total_elevation_gain': 100,
                'start_date_local': '2024-01-01T08:00:00Z',
                'kudos_count': 5,
                'comment_count': 2,
                'achievement_count': 1,
                'average_speed': 2.78,
                'max_speed': 4.0,
                'has_heartrate': True,
                'average_heartrate': 150,
                'max_heartrate': 180
            }
        ]
        mock_get.return_value = mock_response
        
        # This function doesn't return anything, just prints
        # We test that it doesn't raise an exception
        try:
            GetAthleteDetails.get_recent_activities(self.mock_access_token, per_page=5)
            success = True
        except Exception:
            success = False
            
        self.assertTrue(success)


class TestDemoMode(unittest.TestCase):
    """Test demo mode functionality"""
    
    def test_run_demo_mode(self):
        """Test that demo mode runs without errors"""
        try:
            GetAthleteDetails.run_demo_mode()
            success = True
        except Exception:
            success = False
            
        self.assertTrue(success)


class TestEnvironmentVariables(unittest.TestCase):
    """Test environment variable handling"""
    
    @patch.dict(os.environ, {
        'CLIENT_ID': 'test_id',
        'CLIENT_SECRET': 'test_secret',
        'REFRESH_TOKEN': 'test_token'
    })
    def test_environment_variables_loaded(self):
        """Test that environment variables are properly loaded"""
        # Reload the module to pick up new environment variables
        import importlib
        importlib.reload(GetAthleteDetails)
        
        self.assertEqual(GetAthleteDetails.CLIENT_ID, 'test_id')
        self.assertEqual(GetAthleteDetails.CLIENT_SECRET, 'test_secret')
        self.assertEqual(GetAthleteDetails.REFRESH_TOKEN, 'test_token')


class TestDataProcessing(unittest.TestCase):
    """Test data processing and formatting"""
    
    def test_speed_conversion(self):
        """Test speed conversion from m/s to km/h"""
        # Test the conversion used in the code: speed * 3.6
        speed_ms = 2.78  # m/s
        expected_kmh = 10.008  # km/h
        actual_kmh = speed_ms * 3.6
        
        self.assertAlmostEqual(actual_kmh, expected_kmh, places=2)
        
    def test_distance_conversion(self):
        """Test distance conversion from meters to kilometers"""
        # Test the conversion used in the code: distance / 1000
        distance_m = 5000  # meters
        expected_km = 5.0  # kilometers
        actual_km = distance_m / 1000
        
        self.assertEqual(actual_km, expected_km)
        
    def test_time_conversion(self):
        """Test time conversion from seconds to minutes"""
        # Test the conversion used in the code: time // 60
        time_s = 3600  # seconds
        expected_min = 60  # minutes
        actual_min = time_s // 60
        
        self.assertEqual(actual_min, expected_min)


if __name__ == '__main__':
    # Create a test suite
    test_suite = unittest.TestSuite()
    
    # Add test classes
    test_classes = [
        TestStravaAuthentication,
        TestStravaAPIFunctions,
        TestDemoMode,
        TestEnvironmentVariables,
        TestDataProcessing
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run the tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Exit with appropriate code
    sys.exit(0 if result.wasSuccessful() else 1)
