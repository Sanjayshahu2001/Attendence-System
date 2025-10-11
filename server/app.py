from flask import Flask, request, jsonify, session, render_template, redirect, url_for
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from pymongo import MongoClient
from datetime import datetime, timedelta
import face_recognition
import cv2
import numpy as np
import base64
import io
import os
import uuid
import json
from bson import ObjectId
import threading
import time
import math
from config import Config

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY
CORS(app)

# MongoDB connection (configurable via env or config.py)
client = MongoClient(Config.MONGODB_URI)
db = client[Config.DATABASE_NAME]
employees_collection = db.employees
attendance_collection = db.attendance

# Global variables for face recognition
known_face_encodings = []
known_face_ids = []
face_recognition_active = False

class JSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, ObjectId):
            return str(obj)
        return super().default(obj)

app.json_encoder = JSONEncoder

# Geofence target location and radius (in meters)
TARGET_LATITUDE = 21.131047
TARGET_LONGITUDE = 79.116555
ALLOWED_RADIUS_METERS = 1000.0

def haversine_distance_meters(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate great-circle distance between two lat/lon points in meters."""
    R = 6371000.0  # Earth radius in meters
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def load_face_encodings():
    """Load all face encodings from the database"""
    global known_face_encodings, known_face_ids
    known_face_encodings = []
    known_face_ids = []
    
    employees = employees_collection.find({}, {"face_encoding": 1, "employee_id": 1})
    for employee in employees:
        if employee.get('face_encoding'):
            try:
                encoding = np.array(employee['face_encoding'])
                known_face_encodings.append(encoding)
                known_face_ids.append(employee['employee_id'])
            except Exception as e:
                print(f"Error loading face encoding for {employee['employee_id']}: {e}")

def generate_employee_id():
    """Generate a unique employee ID"""
    while True:
        emp_id = f"EMP{str(uuid.uuid4())[:8].upper()}"
        if not employees_collection.find_one({"employee_id": emp_id}):
            return emp_id

def generate_password():
    """Generate a secure password"""
    return str(uuid.uuid4())[:12]

def process_face_image(image_data):
    """Process face image and return encoding"""
    try:
        # Decode base64 image
        image_bytes = base64.b64decode(image_data.split(',')[1])
        image = cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_COLOR)
        
        # Convert BGR to RGB
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Find face locations and encodings
        face_locations = face_recognition.face_locations(rgb_image)
        face_encodings = face_recognition.face_encodings(rgb_image, face_locations)
        
        if len(face_encodings) > 0:
            return face_encodings[0].tolist()
        return None
    except Exception as e:
        print(f"Error processing face image: {e}")
        return None

@app.route('/api/validate-face', methods=['POST'])
def validate_face():
    """Validate that an image contains at least one detectable face."""
    try:
        data = request.get_json()
        if not data or not data.get('face_image'):
            return jsonify({'success': False, 'detected': False, 'error': 'No image provided'}), 400

        # Decode base64 image
        image_bytes = base64.b64decode(data['face_image'].split(',')[1])
        image = cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_COLOR)
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_image)
        detected = len(face_locations) > 0
        return jsonify({'success': True, 'detected': detected})
    except Exception as e:
        return jsonify({'success': False, 'detected': False, 'error': str(e)}), 500

def recognize_face(image_data):
    """Recognize face from image data"""
    try:
        # Decode base64 image
        image_bytes = base64.b64decode(image_data.split(',')[1])
        image = cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_COLOR)
        
        # Convert BGR to RGB
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Find face locations and encodings
        face_locations = face_recognition.face_locations(rgb_image)
        face_encodings = face_recognition.face_encodings(rgb_image, face_locations)
        
        if len(face_encodings) > 0:
            # Compare with known faces
            for i, known_encoding in enumerate(known_face_encodings):
                matches = face_recognition.compare_faces([known_encoding], face_encodings[0], tolerance=0.6)
                if matches[0]:
                    return known_face_ids[i]
        return None
    except Exception as e:
        print(f"Error recognizing face: {e}")
        return None

def face_recognition_worker():
    """Background worker for continuous face recognition"""
    global face_recognition_active
    while face_recognition_active:
        # This will be called from the frontend every 15 seconds
        time.sleep(15)

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/admin')
def admin():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    return render_template('admin.html')

@app.route('/admin/login')
def admin_login():
    if session.get('is_admin'):
        return redirect(url_for('admin'))
    return render_template('admin_login.html')

@app.route('/employee')
def employee():
    return render_template('employee.html')

@app.route('/api/register', methods=['POST'])
def register_employee():
    try:
        data = request.get_json()
        
        # Generate employee ID and use provided password
        employee_id = generate_employee_id()
        if not data.get('password'):
            return jsonify({'error': 'Password is required'}), 400
        password = data['password']
        
        # Geofence check for registration
        user_lat = data.get('latitude')
        user_lon = data.get('longitude')
        if user_lat is None or user_lon is None:
            return jsonify({'error': 'Location required for registration'}), 400
        try:
            distance_m = haversine_distance_meters(float(user_lat), float(user_lon), TARGET_LATITUDE, TARGET_LONGITUDE)
        except Exception:
            return jsonify({'error': 'Invalid location data'}), 400
        if distance_m > ALLOWED_RADIUS_METERS:
            return jsonify({'error': 'Out of allowed location range for registration'}), 403

        # Process face image
        face_encoding = None
        if data.get('face_image'):
            face_encoding = process_face_image(data['face_image'])
            if not face_encoding:
                return jsonify({'error': 'No face detected in image'}), 400
        
        # Create employee document
        employee = {
            'employee_id': employee_id,
            'name': data['name'],
            'email': data['email'],
            'contact_no': data.get('contact_no'),
            'password': generate_password_hash(password),
            'face_encoding': face_encoding,
            'location': {
                'latitude': data.get('latitude'),
                'longitude': data.get('longitude')
            },
            'created_at': datetime.now(),
            'is_active': True
        }
        
        # Insert into database
        result = employees_collection.insert_one(employee)
        
        if result.inserted_id:
            # Reload face encodings
            load_face_encodings()
            
            return jsonify({
                'success': True,
                'employee_id': employee_id,
                'message': 'Employee registered successfully'
            })
        else:
            return jsonify({'error': 'Failed to register employee'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login_employee():
    try:
        data = request.get_json()
        employee_id = data['employee_id']
        password = data['password']
        user_lat = data.get('latitude')
        user_lon = data.get('longitude')
        
        # Find employee
        employee = employees_collection.find_one({'employee_id': employee_id, 'is_active': True})
        
        if employee and check_password_hash(employee['password'], password):
            # Require geolocation
            if user_lat is None or user_lon is None:
                return jsonify({'error': 'Location required for login'}), 400
            try:
                distance_m = haversine_distance_meters(float(user_lat), float(user_lon), TARGET_LATITUDE, TARGET_LONGITUDE)
            except Exception:
                return jsonify({'error': 'Invalid location data'}), 400
            if distance_m > ALLOWED_RADIUS_METERS:
                return jsonify({'error': 'Out of allowed location range for login'}), 403
            # Verify location (optional - you can implement stricter location checking)
            session['employee_id'] = employee_id
            session['employee_name'] = employee['name']
            
            return jsonify({
                'success': True,
                'employee_id': employee_id,
                'name': employee['name'],
                'message': 'Login successful',
                'distance_meters': round(distance_m, 2)
            })
        else:
            return jsonify({'error': 'Invalid credentials'}), 401
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully'})

@app.route('/api/employee/profile', methods=['GET'])
def get_employee_profile():
    try:
        if 'employee_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        employee = employees_collection.find_one({'employee_id': session['employee_id']})
        if not employee:
            return jsonify({'error': 'Employee not found'}), 404
        
        # Remove sensitive data
        employee_data = {
            'employee_id': employee['employee_id'],
            'name': employee['name'],
            'email': employee['email'],
            'contact_no': employee.get('contact_no'),
            'created_at': employee['created_at']
        }
        
        return jsonify({'success': True, 'employee': employee_data})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/employee/attendance', methods=['GET'])
def get_employee_attendance():
    try:
        if 'employee_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        # Get last 5 attendance records
        attendance_records = list(attendance_collection.find(
            {'employee_id': session['employee_id']}
        ).sort('date', -1).limit(5))
        
        # Calculate total working hours
        total_hours = 0
        for record in attendance_records:
            if record.get('check_in') and record.get('check_out'):
                check_in = record['check_in']
                check_out = record['check_out']
                duration = check_out - check_in
                total_hours += duration.total_seconds() / 3600
        
        return jsonify({
            'success': True,
            'attendance_records': attendance_records,
            'total_hours': round(total_hours, 2)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/attendance/check-in', methods=['POST'])
def check_in():
    try:
        if 'employee_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        data = request.get_json()
        employee_id = session['employee_id']
        today = datetime.now().date()
        
        # Check if already checked in today
        existing_record = attendance_collection.find_one({
            'employee_id': employee_id,
            'date': today
        })
        
        if existing_record and existing_record.get('check_in'):
            return jsonify({'error': 'Already checked in today'}), 400
        
        # Verify face recognition
        recognized_employee_id = None
        if data.get('face_image'):
            recognized_employee_id = recognize_face(data['face_image'])
            if recognized_employee_id != employee_id:
                return jsonify({'error': 'Face recognition failed'}), 400
        
        # Create or update attendance record
        check_in_time = datetime.now()
        
        if existing_record:
            attendance_collection.update_one(
                {'_id': existing_record['_id']},
                {'$set': {'check_in': check_in_time}}
            )
        else:
            attendance_collection.insert_one({
                'employee_id': employee_id,
                'date': today,
                'check_in': check_in_time,
                'check_out': None,
                'status': 'present'
            })
        
        return jsonify({
            'success': True,
            'message': 'Checked in successfully',
            'check_in_time': check_in_time
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/attendance/check-out', methods=['POST'])
def check_out():
    try:
        if 'employee_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        employee_id = session['employee_id']
        today = datetime.now().date()
        
        # Find today's attendance record
        attendance_record = attendance_collection.find_one({
            'employee_id': employee_id,
            'date': today
        })
        
        if not attendance_record or not attendance_record.get('check_in'):
            return jsonify({'error': 'Must check in first'}), 400
        
        if attendance_record.get('check_out'):
            return jsonify({'error': 'Already checked out today'}), 400
        
        # Verify face recognition if image provided
        data = request.get_json()
        if data and data.get('face_image'):
            recognized_employee_id = recognize_face(data['face_image'])
            if recognized_employee_id != employee_id:
                return jsonify({'error': 'Face recognition failed'}), 400
        
        # Update attendance record
        check_out_time = datetime.now()
        attendance_collection.update_one(
            {'_id': attendance_record['_id']},
            {'$set': {'check_out': check_out_time}}
        )
        
        return jsonify({
            'success': True,
            'message': 'Checked out successfully',
            'check_out_time': check_out_time
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/attendance', methods=['GET'])
def get_all_attendance():
    try:
        # Admin auth check
        if not session.get('is_admin'):
            return jsonify({'error': 'Not authorized'}), 401
        # Get query parameters
        date_filter = request.args.get('date')
        employee_filter = request.args.get('employee_id')
        
        # Build query
        query = {}
        if date_filter:
            query['date'] = datetime.strptime(date_filter, '%Y-%m-%d').date()
        if employee_filter:
            query['employee_id'] = employee_filter
        
        # Get attendance records
        raw_records = list(attendance_collection.find(query).sort('date', -1))

        # Get employee details
        employee_ids = list(set([record['employee_id'] for record in raw_records]))
        employees = {emp['employee_id']: emp for emp in employees_collection.find(
            {'employee_id': {'$in': employee_ids}}
        )}

        # Normalize and enrich records for frontend display
        attendance_records = []
        for record in raw_records:
            check_in_dt = record.get('check_in')
            check_out_dt = record.get('check_out')
            working_hours = None
            if check_in_dt and check_out_dt:
                duration = check_out_dt - check_in_dt
                working_hours = round(duration.total_seconds() / 3600.0, 2)

            attendance_records.append({
                'employee_id': record['employee_id'],
                'employee_name': employees.get(record['employee_id'], {}).get('name', 'Unknown'),
                'date': record['date'].isoformat() if hasattr(record.get('date'), 'isoformat') else str(record.get('date')),
                'check_in': check_in_dt.isoformat() if check_in_dt else None,
                'check_out': check_out_dt.isoformat() if check_out_dt else None,
                'working_hours': working_hours,
                'status': 'present' if check_in_dt else 'absent'
            })

        return jsonify({
            'success': True,
            'attendance_records': attendance_records
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/employees', methods=['GET'])
def get_all_employees():
    try:
        # Admin auth check
        if not session.get('is_admin'):
            return jsonify({'error': 'Not authorized'}), 401
        employees = list(employees_collection.find({}, {'password': 0, 'face_encoding': 0}))
        return jsonify({
            'success': True,
            'employees': employees
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/login', methods=['POST'])
def api_admin_login():
    try:
        data = request.get_json()
        admin_id = data.get('employee_id')
        password = data.get('password')

        if not admin_id or not password:
            return jsonify({'error': 'Missing credentials'}), 400

        admin_user = employees_collection.find_one({'employee_id': admin_id, 'is_active': True, 'is_admin': True})
        if admin_user and check_password_hash(admin_user['password'], password):
            session['is_admin'] = True
            session['admin_id'] = admin_user['employee_id']
            session['admin_name'] = admin_user.get('name')
            return jsonify({'success': True, 'message': 'Admin login successful'})

        return jsonify({'error': 'Invalid admin credentials'}), 401
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/logout', methods=['POST'])
def api_admin_logout():
    session.pop('is_admin', None)
    session.pop('admin_id', None)
    session.pop('admin_name', None)
    return jsonify({'success': True, 'message': 'Admin logged out'})

@app.route('/employee_dashboard')
def employee_dashboard():
    if 'employee_id' not in session:
        return redirect(url_for('employee'))
    return render_template('employee_dashboard.html')

if __name__ == '__main__':
    # Load face encodings on startup
    load_face_encodings()
    
    # Start face recognition worker
    face_recognition_active = True
    face_thread = threading.Thread(target=face_recognition_worker)
    face_thread.daemon = True
    face_thread.start()
    
    app.run(debug=Config.DEBUG, host=Config.HOST, port=Config.PORT)
