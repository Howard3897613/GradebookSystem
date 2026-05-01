from flask import Flask, render_react, render_template, request, redirect, url_for, session, send_file
import sqlite3
import csv
import os
from io import StringIO

app = Flask(__name__)
app.secret_key = 'secret_key_for_flask'
DATABASE = 'grades_system.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    if 'username' in session:
        if session['role'] == 'teacher':
            return redirect(url_for('teacher_dashboard'))
        else:
            return redirect(url_for('student_dashboard'))
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password)).fetchone()
    db.close()
    
    if user:
        session['username'] = user['username']
        session['role'] = user['role']
        return redirect(url_for('index'))
    return '登入失敗，請檢查帳號密碼。'

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/teacher')
def teacher_dashboard():
    if session.get('role') != 'teacher':
        return redirect(url_for('index'))
    
    db = get_db()
    grades = db.execute('SELECT * FROM grades').fetchall()
    db.close()
    return render_template('teacher.html', grades=grades)

@app.route('/student')
def student_dashboard():
    if session.get('role') != 'student':
        return redirect(url_for('index'))
    
    db = get_db()
    grades = db.execute('SELECT * FROM grades WHERE username = ?', (session['username'],)).fetchall()
    db.close()
    return render_template('student.html', grades=grades)

@app.route('/import', methods=['POST'])
def import_csv():
    if session.get('role') != 'teacher':
        return redirect(url_for('index'))
    
    file = request.files['file']
    if file:
        stream = StringIO(file.stream.read().decode("UTF8"), newline=None)
        csv_input = csv.DictReader(stream)
        db = get_db()
        for row in csv_input:
            db.execute('INSERT INTO grades (username, subject, score) VALUES (?, ?, ?)',
                       (row['username'], row['subject'], row['score']))
        db.commit()
        db.close()
    return redirect(url_for('teacher_dashboard'))

@app.route('/export')
def export_csv():
    if 'username' not in session:
        return redirect(url_for('index'))
    
    db = get_db()
    if session['role'] == 'teacher':
        grades = db.execute('SELECT username, subject, score FROM grades').fetchall()
    else:
        grades = db.execute('SELECT username, subject, score FROM grades WHERE username = ?', (session['username'],)).fetchall()
    db.close()
    
    si = StringIO()
    cw = csv.writer(si)
    cw.writerow(['username', 'subject', 'score'])
    for row in grades:
        cw.writerow([row['username'], row['subject'], row['score']])
    
    output = si.getvalue()
    return send_file(StringIO(output), mimetype='text/csv', as_attachment=True, download_name='grades.csv')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
