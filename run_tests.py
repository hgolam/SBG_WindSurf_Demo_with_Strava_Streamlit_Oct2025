#!/usr/bin/env python3
"""
Test runner for GetAthleteDetails.py regression tests
Captures test results and logs them to regression_test_log.md
"""

import unittest
import sys
import os
import io
from datetime import datetime
import json

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tests.test_athlete_details import *


class TestResultLogger:
    """Custom test result logger"""
    
    def __init__(self):
        self.results = {
            'timestamp': datetime.now().isoformat(),
            'total_tests': 0,
            'passed': 0,
            'failed': 0,
            'errors': 0,
            'failures': [],
            'errors_list': [],
            'success_rate': 0.0
        }
    
    def log_result(self, result):
        """Log test results"""
        self.results['total_tests'] = result.testsRun
        self.results['failed'] = len(result.failures)
        self.results['errors'] = len(result.errors)
        self.results['passed'] = self.results['total_tests'] - self.results['failed'] - self.results['errors']
        
        if self.results['total_tests'] > 0:
            self.results['success_rate'] = (self.results['passed'] / self.results['total_tests']) * 100
        
        # Log failures
        for test, traceback in result.failures:
            self.results['failures'].append({
                'test': str(test),
                'traceback': traceback
            })
        
        # Log errors
        for test, traceback in result.errors:
            self.results['errors_list'].append({
                'test': str(test),
                'traceback': traceback
            })
    
    def write_log(self, filename='regression_test_log.md'):
        """Write results to markdown log file"""
        log_content = f"""# Regression Test Log

## Test Run: {self.results['timestamp']}

### Summary
- **Total Tests**: {self.results['total_tests']}
- **Passed**: {self.results['passed']}
- **Failed**: {self.results['failed']}
- **Errors**: {self.results['errors']}
- **Success Rate**: {self.results['success_rate']:.1f}%

### Test Status
{'✅ ALL TESTS PASSED' if self.results['failed'] == 0 and self.results['errors'] == 0 else '❌ SOME TESTS FAILED'}

"""
        
        if self.results['failures']:
            log_content += "### Failures\n"
            for i, failure in enumerate(self.results['failures'], 1):
                log_content += f"#### Failure {i}: {failure['test']}\n"
                log_content += f"```\n{failure['traceback']}\n```\n\n"
        
        if self.results['errors_list']:
            log_content += "### Errors\n"
            for i, error in enumerate(self.results['errors_list'], 1):
                log_content += f"#### Error {i}: {error['test']}\n"
                log_content += f"```\n{error['traceback']}\n```\n\n"
        
        log_content += f"""
### Test Coverage Areas
- ✅ Authentication functions (token exchange, refresh)
- ✅ API interaction functions (athlete info, stats, activities)
- ✅ Demo mode functionality
- ✅ Environment variable handling
- ✅ Data processing and conversions

### Notes
- Tests use mocked HTTP requests to avoid dependency on live Strava API
- Demo mode tested for error-free execution
- Data conversion functions validated for accuracy
- Environment variable loading tested with mock values

---
*Generated automatically by regression test suite*
"""
        
        with open(filename, 'w') as f:
            f.write(log_content)
        
        return filename


def run_regression_tests():
    """Run all regression tests and log results"""
    print("Running GetAthleteDetails.py Regression Tests...")
    print("=" * 50)
    
    # Create test suite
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
    
    # Run tests with custom result handler
    runner = unittest.TextTestRunner(stream=io.StringIO(), verbosity=2)
    result = runner.run(test_suite)
    
    # Log results
    logger = TestResultLogger()
    logger.log_result(result)
    log_file = logger.write_log()
    
    # Print summary
    print(f"Test Results Summary:")
    print(f"- Total Tests: {logger.results['total_tests']}")
    print(f"- Passed: {logger.results['passed']}")
    print(f"- Failed: {logger.results['failed']}")
    print(f"- Errors: {logger.results['errors']}")
    print(f"- Success Rate: {logger.results['success_rate']:.1f}%")
    print(f"\nDetailed results logged to: {log_file}")
    
    if logger.results['failed'] == 0 and logger.results['errors'] == 0:
        print("✅ ALL TESTS PASSED!")
        return True
    else:
        print("❌ SOME TESTS FAILED - Check log for details")
        return False


if __name__ == '__main__':
    success = run_regression_tests()
    sys.exit(0 if success else 1)
