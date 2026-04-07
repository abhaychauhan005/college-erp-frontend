from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
# Secret key is required to use 'session' safely in Flask
app.secret_key = 'super_secret_college_key' 

# --- DUMMY DATA ---
stats = {'students': 1250, 'faculty': 85, 'courses': 12, 'departments': 5}

students_data = [
    {'id': 'S101', 'name': 'Rahul Kumar', 'course': 'BCA', 'year': '2nd'},
    {'id': 'S102', 'name': 'Priya Sharma', 'course': 'BCA', 'year': '2nd'},
    {'id': 'S103', 'name': 'Amit Singh', 'course': 'BBA', 'year': '1st'}
]

faculty_data = [
    {'id': 'F01', 'name': 'Dr. Sharma', 'department': 'Computer Science'},
    {'id': 'F02', 'name': 'Prof. Verma', 'department': 'Management'}
]

attendance_data = [
    {'name': 'Rahul Kumar', 'present': 45, 'total': 50, 'percentage': 90},
    {'name': 'Priya Sharma', 'present': 35, 'total': 50, 'percentage': 70}, 
]

marks_data = [
    {'name': 'Rahul Kumar', 'midterm': 38, 'final': 75, 'assignment': 18, 'grade': 'A'},
    {'name': 'Priya Sharma', 'midterm': 30, 'final': 65, 'assignment': 15, 'grade': 'B'},
]

fees_data = [
    {'name': 'Rahul Kumar', 'total': 50000, 'paid': 50000, 'status': 'Paid', 'balance': 0},
    {'name': 'Priya Sharma', 'total': 50000, 'paid': 25000, 'status': 'Partial', 'balance': 25000},
    {'name': 'Amit Singh', 'total': 50000, 'paid': 0, 'status': 'Unpaid', 'balance': 50000},
]

timetable_data = [
    {'day': 'Monday', 'subject': 'Data Structures', 'time': '10:00 AM - 11:30 AM', 'type': 'theory'},
    {'day': 'Tuesday', 'subject': 'Web Development Lab', 'time': '12:00 PM - 02:00 PM', 'type': 'lab'},
]

# --- ROUTES ---

@app.route('/')
def login():
    # If already logged in, go straight to dashboard
    if 'role' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def do_login():
    # Save the role and username in the user's browser session
    session['role'] = request.form.get('role')
    # For dummy filtering, if student logs in as "Rahul Kumar", we use it to filter
    session['username'] = request.form.get('username') 
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    # Clear the session when logging out
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'role' not in session: return redirect(url_for('login'))
    return render_template('dashboard.html', stats=stats)

@app.route('/students')
def students():
    if 'role' not in session: return redirect(url_for('login'))
    
    # If a student logs in, they only see themselves
    if session['role'] == 'student':
        filtered_students = [s for s in students_data if s['name'].lower() == session['username'].lower()]
        return render_template('students.html', students=filtered_students)
    
    return render_template('students.html', students=students_data)

@app.route('/faculty')
def faculty():
    if 'role' not in session: return redirect(url_for('login'))
    return render_template('faculty.html', faculty=faculty_data)

@app.route('/attendance')
def attendance():
    if 'role' not in session: return redirect(url_for('login'))
    
    # Student sees only their attendance
    if session['role'] == 'student':
        filtered_att = [a for a in attendance_data if a['name'].lower() == session['username'].lower()]
        return render_template('attendance.html', attendance=filtered_att)
        
    return render_template('attendance.html', attendance=attendance_data)

@app.route('/marks')
def marks():
    if 'role' not in session: return redirect(url_for('login'))
    
    if session['role'] == 'student':
        filtered_marks = [m for m in marks_data if m['name'].lower() == session['username'].lower()]
        return render_template('marks.html', marks=filtered_marks)
        
    return render_template('marks.html', marks=marks_data)

@app.route('/fees')
def fees():
    if 'role' not in session: return redirect(url_for('login'))
    
    if session['role'] == 'student':
        filtered_fees = [f for f in fees_data if f['name'].lower() == session['username'].lower()]
        return render_template('fees.html', fees=filtered_fees)
        
    return render_template('fees.html', fees=fees_data)

@app.route('/timetable')
def timetable():
    if 'role' not in session: return redirect(url_for('login'))
    return render_template('timetable.html', timetable=timetable_data)

# --- ACTION ROUTES (PROTECTED) ---

@app.route('/add_student', methods=['POST'])
def add_student():
    # Only Admin can add students
    if session.get('role') != 'admin':
        return "Access Denied: Only Admins can add students", 403

    new_student = {
        'id': request.form.get('id'),
        'name': request.form.get('name'),
        'course': request.form.get('course'),
        'year': request.form.get('year')
    }
    students_data.append(new_student)
    stats['students'] += 1
    return redirect(url_for('students'))

@app.route('/mark_attendance', methods=['POST'])
def mark_attendance():
    # Admin and Faculty can mark attendance
    if session.get('role') not in ['admin', 'faculty']:
        return "Access Denied", 403
    
    # Simple logic to add +1 to present for a dummy student
    student_name = request.form.get('student_name')
    for record in attendance_data:
        if record['name'] == student_name:
            record['present'] += 1
            record['total'] += 1
            record['percentage'] = int((record['present'] / record['total']) * 100)
            break
            
    return redirect(url_for('attendance'))

if __name__ == '__main__':
    app.run(debug=True)