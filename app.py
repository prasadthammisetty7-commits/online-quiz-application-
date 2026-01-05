from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import sqlite3
import os
import hashlib
from datetime import datetime

app = Flask(__name__)
app.secret_key = "quiz_secret_key_12345_change_this_in_production"
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['PERMANENT_SESSION_LIFETIME'] = 3600

# ---------- DATABASE ----------
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

# ---------- PASSWORD HASHING ----------
def hash_password(password, salt=None):
    if salt is None:
        import secrets
        salt = secrets.token_hex(16)
    password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
    return password_hash, salt

def verify_password(stored_hash, password):
    try:
        if not stored_hash or not password:
            return False
        salt, hash_value = stored_hash.split('$')
        new_hash, _ = hash_password(password, salt)
        return new_hash == hash_value
    except:
        return False

# ---------- AUTHENTICATION MIDDLEWARE ----------
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ---------- HELPER: GET SAFE FORM VALUE ----------
def get_safe_form_value(key, default=""):
    """Safely get form value without causing Optional errors"""
    value = request.form.get(key, default)
    return value.strip() if value else default

# ---------- LOGIN/REGISTER ----------
@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        # Safely get form values with defaults
        username = get_safe_form_value("username")
        password = get_safe_form_value("password")
        action = get_safe_form_value("action", "login")
        
        if not username or not password:
            return render_template("login.html", error="Username and password are required")
        
        conn = get_db()
        cur = conn.cursor()
        
        if action == "register":
            # Check if username exists
            cur.execute("SELECT id FROM users WHERE username = ?", (username,))
            if cur.fetchone():
                conn.close()
                return render_template("login.html", error="Username already exists")
            
            # Validate password
            if len(password) < 6:
                conn.close()
                return render_template("login.html", error="Password must be at least 6 characters")
            
            # Create new user
            password_hash, salt = hash_password(password)
            stored_hash = f"{salt}${password_hash}"
            
            try:
                cur.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", 
                          (username, stored_hash))
                user_id = cur.lastrowid
                conn.commit()
                
                session['user_id'] = user_id
                session['username'] = username
                session.permanent = True
                
                conn.close()
                print(f"✅ New user registered: {username}")
                return redirect(url_for('subject'))
                
            except Exception as e:
                conn.close()
                return render_template("login.html", error=f"Registration failed: {str(e)}")
        
        else:  # Login action
            # Get user from database
            cur.execute("SELECT id, username, password_hash FROM users WHERE username = ?", (username,))
            user = cur.fetchone()
            conn.close()
            
            if user and verify_password(user['password_hash'], password):
                session['user_id'] = user['id']
                session['username'] = user['username']
                session.permanent = True
                
                print(f"✅ User logged in: {username}")
                return redirect(url_for('subject'))
            else:
                return render_template("login.html", error="Invalid username or password")
    
    return render_template("login.html")

# ---------- SUBJECT SELECTION ----------
@app.route("/subject", methods=["GET", "POST"])
@login_required
def subject():
    if request.method == "POST":
        subject = get_safe_form_value("subject")
        
        if not subject:
            subjects = get_subjects()
            return render_template("subject.html", 
                                 username=session.get('username', 'Guest'),
                                 subjects=subjects,
                                 error="Please select a subject")
        
        session['subject'] = subject
        print(f"📚 Subject selected: {subject} by {session.get('username')}")
        return redirect(url_for('quiz'))
    
    subjects = get_subjects()
    return render_template("subject.html", 
                         username=session.get('username', 'Guest'),
                         subjects=subjects)

def get_subjects():
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT DISTINCT subject FROM questions ORDER BY subject")
        rows = cur.fetchall()
        conn.close()
        
        subjects = [row[0] for row in rows] if rows else []
        
        if not subjects:
            return ["Python", "Java", "HTML", "C Programming", "Mathematics", "DSA"]
        
        return subjects
    except Exception as e:
        print(f"Error getting subjects: {e}")
        return ["Python", "Java", "HTML", "C Programming", "Mathematics", "DSA"]

# ---------- QUIZ PAGE ----------
@app.route("/quiz")
@login_required
def quiz():
    if 'subject' not in session:
        return redirect(url_for('subject'))
    
    return render_template("quiz.html", 
                         username=session.get('username', 'Guest'),
                         subject=session.get('subject', 'General'))

# ---------- API: GET RANDOM QUESTIONS ----------
@app.route("/api/questions")
@login_required
def get_questions():
    if 'subject' not in session:
        return jsonify({"success": False, "error": "No subject selected"}), 400
    
    subject = session['subject']
    try:
        limit = min(int(request.args.get("limit", 10)), 20)
    except:
        limit = 10
    
    try:
        conn = get_db()
        cur = conn.cursor()
        
        cur.execute("""
            SELECT id, question, option1, option2, option3, option4
            FROM questions 
            WHERE subject = ?
            ORDER BY RANDOM()
            LIMIT ?
        """, (subject, limit))
        
        rows = cur.fetchall()
        questions = []
        
        for row in rows:
            questions.append({
                "id": row["id"],
                "question": row["question"],
                "options": [
                    row["option1"] or "",
                    row["option2"] or "",
                    row["option3"] or "",
                    row["option4"] or ""
                ]
            })
        
        conn.close()
        
        if not questions:
            return jsonify({"success": False, "error": "No questions found for this subject"}), 404
        
        return jsonify({
            "success": True,
            "subject": subject,
            "count": len(questions),
            "questions": questions
        })
        
    except Exception as e:
        print(f"Error getting questions: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# ---------- API: SUBMIT QUIZ ----------
@app.route("/api/submit", methods=["POST"])
@login_required
def submit():
    if 'subject' not in session:
        return jsonify({"success": False, "error": "No subject selected"}), 400
    
    try:
        data = request.get_json(silent=True) or {}
        answers = data.get("answers", {})
        
        print(f"📥 Received {len(answers)} answers")
        print(f"Answers data: {answers}")
        
        if not answers:
            return jsonify({"success": False, "error": "No answers provided"}), 400
        
        conn = get_db()
        cur = conn.cursor()
        score = 0
        total = len(answers)
        
        # Check each answer
        for qid_str, user_answer in answers.items():
            try:
                qid = int(qid_str)
            except:
                continue  # Skip invalid question IDs
            
            # Get correct answer from database
            cur.execute("SELECT correct FROM questions WHERE id = ?", (qid,))
            result = cur.fetchone()
            
            if result:
                correct_answer_raw = result["correct"]
                if correct_answer_raw is None:
                    continue
                    
                correct_answer = str(correct_answer_raw).strip().upper()
                user_answer_str = str(user_answer).strip().upper() if user_answer else ""
                
                print(f"🔍 Q{qid}: User='{user_answer_str}' | Correct='{correct_answer}' | Match={user_answer_str == correct_answer}")
                
                if user_answer_str and user_answer_str == correct_answer:
                    score += 1
        
        # Calculate percentage
        percentage = (score / total * 100) if total > 0 else 0
        
        # Save result with user_id
        cur.execute("""
            INSERT INTO results (user_id, username, subject, score, total, percentage, submitted_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            session['user_id'],
            session.get('username', 'Unknown'),
            session.get('subject', 'General'),
            score,
            total,
            percentage,
            datetime.now().isoformat()
        ))
        
        conn.commit()
        conn.close()
        
        print(f"📊 Final Score: {score}/{total} ({percentage:.1f}%)")
        
        # Clear subject from session
        subject_name = session.pop('subject', 'Unknown')
        
        return jsonify({
            "success": True,
            "score": score,
            "total": total,
            "percentage": round(percentage, 1),
            "subject": subject_name,
            "message": f"You scored {score}/{total} ({round(percentage, 1)}%)"
        })
        
    except Exception as e:
        print(f"❌ Error in submit: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# ---------- GET USER RESULTS ----------
@app.route("/api/results")
@login_required
def get_results():
    try:
        conn = get_db()
        cur = conn.cursor()
        
        cur.execute("""
            SELECT id, subject, score, total, percentage, submitted_at
            FROM results 
            WHERE user_id = ?
            ORDER BY submitted_at DESC
            LIMIT 10
        """, (session.get('user_id'),))
        
        rows = cur.fetchall()
        results = []
        
        for row in rows:
            results.append({
                "id": row["id"] or 0,
                "subject": row["subject"] or "Unknown",
                "score": row["score"] or 0,
                "total": row["total"] or 0,
                "percentage": row["percentage"] or 0.0,
                "submitted_at": row["submitted_at"] or ""
            })
        
        conn.close()
        
        return jsonify({
            "success": True,
            "username": session.get('username', 'Guest'),
            "results": results
        })
    except Exception as e:
        print(f"Error getting results: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# ---------- DASHBOARD ----------

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", username=session.get('username', 'Guest'))

# ---------- PROFILE ----------
@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        current_password = get_safe_form_value("current_password")
        new_password = get_safe_form_value("new_password")
        confirm_password = get_safe_form_value("confirm_password")
        
        if not current_password or not new_password:
            return render_template("profile.html", 
                                 username=session.get('username', 'Guest'),
                                 error="All fields are required")
        
        if new_password != confirm_password:
            return render_template("profile.html", 
                                 username=session.get('username', 'Guest'),
                                 error="New passwords don't match")
        
        if len(new_password) < 6:
            return render_template("profile.html", 
                                 username=session.get('username', 'Guest'),
                                 error="Password must be at least 6 characters")
        
        conn = get_db()
        cur = conn.cursor()
        
        # Get current password hash
        cur.execute("SELECT password_hash FROM users WHERE id = ?", (session.get('user_id'),))
        user = cur.fetchone()
        
        if user and verify_password(user['password_hash'], current_password):
            # Update password
            new_hash, salt = hash_password(new_password)
            stored_hash = f"{salt}${new_hash}"
            
            cur.execute("UPDATE users SET password_hash = ? WHERE id = ?", 
                       (stored_hash, session.get('user_id')))
            conn.commit()
            conn.close()
            
            return render_template("profile.html", 
                                 username=session.get('username', 'Guest'),
                                 success="Password updated successfully")
        else:
            conn.close()
            return render_template("profile.html", 
                                 username=session.get('username', 'Guest'),
                                 error="Current password is incorrect")
    
    return render_template("profile.html", username=session.get('username', 'Guest'))

# ---------- DEBUG ----------
@app.route("/debug")
def debug():
    return jsonify({
        "session": dict(session),
        "authenticated": 'user_id' in session,
        "user_id": session.get('user_id'),
        "username": session.get('username'),
        "subject": session.get('subject')
    })

# ---------- HEALTH CHECK ----------
@app.route("/health")
def health():
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT 1")
        conn.close()
        return jsonify({"status": "healthy", "database": "connected"})
    except:
        return jsonify({"status": "unhealthy", "database": "disconnected"}), 500

# ---------- RUN ----------
if __name__ == "__main__":
    print("=" * 60)
    print("🚀 QUIZ APPLICATION STARTING...")
    print("=" * 60)
    print("📊 Available endpoints:")
    print("  GET  /              - Login/Register")
    print("  GET  /subject       - Subject selection")
    print("  GET  /quiz          - Quiz interface")
    print("  GET  /dashboard     - User dashboard")
    print("  GET  /profile       - User profile")
    print("  GET  /logout        - Logout")
    print("  GET  /debug         - Debug session")
    print("  GET  /health        - Health check")
    print("  GET  /api/questions - Get quiz questions")
    print("  POST /api/submit    - Submit quiz")
    print("  GET  /api/results   - Get user results")
    print("=" * 60)
    print("👤 Default credentials:")
    print("  Username: admin")
    print("  Password: admin123")
    print("=" * 60)
    
    # Ensure required directories exist
    os.makedirs("templates", exist_ok=True)
    
    app.run(debug=True, host="0.0.0.0", port=5000, use_reloader=False)
