# Employee Attendance System

A fully functional Employee Attendance System designed to automate employee tracking using live face recognition, location verification, and automatic attendance marking. This system provides a seamless experience for both employees and administrators while ensuring security and efficiency.

## 🚀 Key Features

### Employee Features
- **Automatic Registration**: Auto-generates unique Employee ID and secure password
- **Face Registration**: Live webcam feed for face capture during registration
- **Secure Login**: Employee ID and password authentication with location verification
- **Live Dashboard**: Real-time webcam feed with automatic face recognition
- **Auto Attendance**: Face detection runs every 15 seconds for automatic check-in/check-out
- **Attendance History**: View last 5 attendance records and total working hours
- **Profile Management**: View and manage personal information

### Admin Features
- **Comprehensive Dashboard**: View all employee attendance records
- **Advanced Filtering**: Filter attendance by date and employee ID
- **Real-time Statistics**: Total employees, present/absent counts, total working hours
- **Employee Management**: View all registered employees with their details
- **Data Export**: Export attendance data for reporting
- **Auto-refresh**: Data updates every 30 seconds

### Technical Features
- **Live Face Recognition**: Automatic face detection every 15 seconds
- **Location Verification**: GPS-based location tracking for security
- **Responsive Design**: Professional UI that works on all devices
- **Real-time Updates**: Live data synchronization across the system
- **Secure Authentication**: Password hashing and session management
- **Database Integration**: MongoDB for reliable data storage

## 🛠️ Technology Stack

- **Backend**: Python Flask
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Database**: MongoDB
- **Face Recognition**: Python face_recognition library
- **Webcam Integration**: OpenCV and WebRTC
- **UI Framework**: Bootstrap 5
- **Data Tables**: DataTables.js
- **Icons**: Font Awesome

## 📋 Prerequisites

Before running the application, ensure you have the following installed:

1. **Python 3.8+**
2. **MongoDB** (Community Server)
3. **Git** (for cloning the repository)
4. **Webcam** (for face recognition features)

### System Requirements
- **RAM**: Minimum 4GB (8GB recommended for face recognition)
- **Storage**: At least 2GB free space
- **Camera**: USB webcam or built-in camera
- **Browser**: Modern browser with WebRTC support (Chrome, Firefox, Safari, Edge)

## 🚀 Installation & Setup

### Step 1: Clone the Repository
```bash
git clone <repository-url>
cd "Emp face"
```

### Step 2: Install Python Dependencies
```bash
cd server
pip install -r requirements.txt
```

### Step 3: Install and Start MongoDB

#### Windows:
1. Download MongoDB Community Server from [mongodb.com](https://www.mongodb.com/try/download/community)
2. Install MongoDB with default settings
3. Start MongoDB service:
   ```bash
   net start MongoDB
   ```

#### macOS:
```bash
# Using Homebrew
brew tap mongodb/brew
brew install mongodb-community
brew services start mongodb/brew/mongodb-community
```

#### Linux (Ubuntu/Debian):
```bash
# Import MongoDB public key
wget -qO - https://www.mongodb.org/static/pgp/server-6.0.asc | sudo apt-key add -

# Create list file
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu focal/mongodb-org/6.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-6.0.list

# Update package database
sudo apt-get update

# Install MongoDB
sudo apt-get install -y mongodb-org

# Start MongoDB
sudo systemctl start mongod
sudo systemctl enable mongod
```

### Step 4: Configure the Application

1. **Update MongoDB Connection** (if needed):
   - Edit `server/app.py` line 15
   - Change `'mongodb://localhost:27017/'` if your MongoDB runs on a different host/port

2. **Update Secret Key** (for production):
   - Edit `server/app.py` line 12
   - Change `'your-secret-key-change-this-in-production'` to a secure random string

### Step 5: Run the Application

```bash
cd server
python app.py
```

The application will start on `http://localhost:5000`

## 📱 Usage Guide

### For Employees

1. **Access the System**:
   - Open your browser and go to `http://localhost:5000`
   - Click "Employee Login"

2. **Registration** (First Time):
   - Click "Register Here" on the login page
   - Fill in your personal information
   - Allow camera access when prompted
   - Position your face in the camera view
   - Click "Register Employee"
   - **Save your Employee ID and Password** (displayed after registration)

3. **Login**:
   - Enter your Employee ID and Password
   - Click "Login"

4. **Using the Dashboard**:
   - View your profile information
   - Check in/out manually using the buttons
   - Face recognition runs automatically every 15 seconds
   - View your attendance history and total working hours

### For Administrators

1. **Access Admin Portal**:
   - Go to `http://localhost:5000`
   - Click "Admin Dashboard"

2. **View Statistics**:
   - Total employees count
   - Present/absent employees today
   - Total working hours

3. **Filter Attendance**:
   - Use date filter to view specific dates
   - Use employee ID filter to view specific employee records
   - Click "Apply Filters" to update the view

4. **Manage Data**:
   - View all attendance records in the table
   - Export data using browser's print/save functionality
   - Monitor real-time updates (auto-refresh every 30 seconds)

## 🔧 Configuration Options

### Face Recognition Settings
- **Recognition Interval**: Currently set to 15 seconds (configurable in `employee.html`)
- **Face Tolerance**: Set to 0.6 for balance between accuracy and flexibility
- **Camera Resolution**: Automatically adjusts based on device capabilities

### Security Settings
- **Password Hashing**: Uses Werkzeug's secure password hashing
- **Session Management**: Flask sessions with secure cookies
- **Location Verification**: Optional GPS-based location checking

### Database Settings
- **Database Name**: `employee_attendance`
- **Collections**: `employees`, `attendance`
- **Indexing**: Automatic indexing on employee_id and date fields

## 🐛 Troubleshooting

### Common Issues

1. **Camera Not Working**:
   - Ensure camera permissions are granted in your browser
   - Check if another application is using the camera
   - Try refreshing the page

2. **Face Recognition Not Working**:
   - Ensure good lighting conditions
   - Position face clearly in camera view
   - Check if face_recognition library is properly installed

3. **MongoDB Connection Error**:
   - Verify MongoDB is running: `mongosh` or `mongo`
   - Check connection string in `app.py`
   - Ensure MongoDB service is started

4. **Python Dependencies Issues**:
   - Update pip: `pip install --upgrade pip`
   - Install dependencies individually if needed
   - Use virtual environment: `python -m venv venv`

5. **Port Already in Use**:
   - Change port in `app.py`: `app.run(port=5001)`
   - Kill process using port: `lsof -ti:5000 | xargs kill -9`

### Performance Optimization

1. **For Better Face Recognition**:
   - Use good lighting
   - Ensure stable internet connection
   - Close unnecessary browser tabs

2. **For Large Datasets**:
   - Consider adding database indexes
   - Implement pagination for large attendance records
   - Use MongoDB aggregation for complex queries

## 🔒 Security Considerations

1. **Production Deployment**:
   - Change the secret key in `app.py`
   - Use HTTPS for secure communication
   - Implement proper user authentication for admin access
   - Set up MongoDB authentication

2. **Data Privacy**:
   - Face encodings are stored as mathematical representations
   - Original images are not stored
   - Location data is optional and can be disabled

3. **Access Control**:
   - Implement role-based access control
   - Add admin authentication
   - Use secure session management

## 📊 Database Schema

### Employees Collection
```json
{
  "_id": "ObjectId",
  "employee_id": "EMP12345678",
  "name": "John Doe",
  "email": "john@company.com",
  "department": "IT",
  "position": "Developer",
  "password": "hashed_password",
  "face_encoding": [0.1, 0.2, ...],
  "location": {
    "latitude": 40.7128,
    "longitude": -74.0060
  },
  "created_at": "2024-01-01T00:00:00Z",
  "is_active": true
}
```

### Attendance Collection
```json
{
  "_id": "ObjectId",
  "employee_id": "EMP12345678",
  "date": "2024-01-01",
  "check_in": "2024-01-01T09:00:00Z",
  "check_out": "2024-01-01T17:00:00Z",
  "status": "present"
}
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -am 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
1. Check the troubleshooting section above
2. Review the code comments for technical details
3. Create an issue in the repository
4. Contact the development team

## 🔄 Updates and Maintenance

### Regular Maintenance Tasks
1. **Database Cleanup**: Remove old attendance records periodically
2. **Face Encoding Updates**: Re-register faces if recognition accuracy decreases
3. **Security Updates**: Keep dependencies updated
4. **Backup**: Regular database backups

### Future Enhancements
- Mobile app development
- Advanced reporting features
- Integration with HR systems
- Multi-location support
- Advanced analytics dashboard

---

**Note**: This system is designed for educational and small business use. For enterprise deployment, additional security measures and scalability considerations should be implemented.
