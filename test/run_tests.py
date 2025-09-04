#!/usr/bin/env python3
"""
Test runner for OtelMessageExtraction tests.
Run this script to execute all tests for the OtelMessageExtraction functionality.
"""

import unittest
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import and run the tests
from test_otel_message_extraction import TestOtelMessageExtraction

if __name__ == '__main__':
    # Create test suite
    test_suite = unittest.TestLoader().loadTestsFromTestCase(TestOtelMessageExtraction)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Exit with appropriate code
    sys.exit(not result.wasSuccessful())
