#!/usr/bin/env python3
"""
Test script to verify the Employee Attendance System installation
"""

import sys
import importlib
import subprocess

def test_python_version():
    """Test if Python version is compatible"""
    print("Testing Python version...")
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor}.{version.micro} is not compatible (requires 3.8+)")
        return False

def test_imports():
    """Test if all required packages can be imported"""
    print("\nTesting package imports...")
    packages = [
        'flask',
        'flask_cors',
        'pymongo',
        'face_recognition',
        'cv2',
        'numpy',
        'PIL',
        'werkzeug.security'
    ]
    
    failed_imports = []
    for package in packages:
        try:
            importlib.import_module(package)
            print(f"✓ {package}")
        except ImportError as e:
            print(f"✗ {package}: {e}")
            failed_imports.append(package)
    
    return len(failed_imports) == 0

def test_mongodb_connection():
    """Test MongoDB connection"""
    print("\nTesting MongoDB connection...")
    try:
        from pymongo import MongoClient
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=5000)
        client.server_info()
        print("✓ MongoDB connection successful")
        return True
    except Exception as e:
        print(f"✗ MongoDB connection failed: {e}")
        print("  Make sure MongoDB is running on localhost:27017")
        return False

def test_face_recognition():
    """Test face recognition functionality"""
    print("\nTesting face recognition...")
    try:
        import face_recognition
        import numpy as np
        
        # Create a dummy image array
        dummy_image = np.zeros((100, 100, 3), dtype=np.uint8)
        
        # Test face locations function
        face_locations = face_recognition.face_locations(dummy_image)
        print("✓ Face recognition library is working")
        return True
    except Exception as e:
        print(f"✗ Face recognition test failed: {e}")
        return False

def test_opencv():
    """Test OpenCV functionality"""
    print("\nTesting OpenCV...")
    try:
        import cv2
        print(f"✓ OpenCV version: {cv2.__version__}")
        return True
    except Exception as e:
        print(f"✗ OpenCV test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("Employee Attendance System - Installation Test")
    print("=" * 50)
    
    tests = [
        test_python_version,
        test_imports,
        test_mongodb_connection,
        test_face_recognition,
        test_opencv
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("✓ All tests passed! The system is ready to run.")
        print("\nTo start the application:")
        print("  python app.py")
        print("  Then open http://localhost:5000 in your browser")
    else:
        print("✗ Some tests failed. Please check the installation.")
        print("\nCommon solutions:")
        print("  1. Install missing packages: pip install -r requirements.txt")
        print("  2. Start MongoDB service")
        print("  3. Check Python version (requires 3.8+)")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
