#!/usr/bin/env python3
"""
Database initialization script for Employee Attendance System
"""

from pymongo import MongoClient, ASCENDING, DESCENDING
from datetime import datetime
from config import Config
from werkzeug.security import generate_password_hash

def init_database():
    """Initialize the database with proper indexes"""
    print("Initializing Employee Attendance System Database...")
    
    try:
        # Connect to MongoDB using config
        print(f"Connecting to MongoDB: {Config.MONGODB_URI}")
        client = MongoClient(Config.MONGODB_URI)
        db = client[Config.DATABASE_NAME]
        
        # Create collections if they don't exist
        employees_collection = db.employees
        attendance_collection = db.attendance
        
        print("✓ Connected to MongoDB")
        
        # Create indexes for employees collection
        print("Creating indexes for employees collection...")
        employees_collection.create_index("employee_id", unique=True)
        employees_collection.create_index("email", unique=True)
        employees_collection.create_index("is_active")
        print("✓ Employee indexes created")
        
        # Create indexes for attendance collection
        print("Creating indexes for attendance collection...")
        attendance_collection.create_index([("employee_id", ASCENDING), ("date", DESCENDING)])
        attendance_collection.create_index("date")
        attendance_collection.create_index("employee_id")
        print("✓ Attendance indexes created")
        
        # Create a sample admin user (optional)
        print("\nCreating sample admin user...")
        admin_user = {
            "employee_id": "ADMIN001",
            "name": "System Administrator",
            "email": "admin@company.com",
            "contact_no": "+1234567890",
            "password": generate_password_hash("admin123"),
            "face_encoding": None,
            "location": {
                "latitude": None,
                "longitude": None
            },
            "created_at": datetime.now(),
            "is_active": True,
            "is_admin": True
        }
        
        # Check if admin user already exists
        existing_admin = employees_collection.find_one({"employee_id": "ADMIN001"})
        if not existing_admin:
            employees_collection.insert_one(admin_user)
            print("✓ Sample admin user created (ID: ADMIN001, Password: admin123)")
        else:
            print("✓ Admin user already exists")
        
        # Display database statistics
        print("\nDatabase Statistics:")
        print(f"  Employees: {employees_collection.count_documents({})}")
        print(f"  Attendance Records: {attendance_collection.count_documents({})}")
        
        print("\n✓ Database initialization completed successfully!")
        print("\nYou can now start the application with: python app.py")
        
    except Exception as e:
        print(f"✗ Database initialization failed: {e}")
        print(f"\nMake sure MongoDB is accessible at: {Config.MONGODB_URI}")
        return False
    
    return True

if __name__ == "__main__":
    success = init_database()
    exit(0 if success else 1)
