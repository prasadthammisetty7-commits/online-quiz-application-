#!/usr/bin/env python3
import sys
import os

print("=== QUIZ APP TEST SCRIPT ===")
print("\n1. Checking if database exists...")
if os.path.exists("database.db"):
    print("   ✓ database.db exists")
else:
    print("   ✗ database.db NOT FOUND!")
    print("   Run: python create_db.py")
    sys.exit(1)

print("\n2. Checking Python modules...")
try:
    import sqlite3
    print("   ✓ sqlite3 available")
except:
    print("   ✗ sqlite3 not available")

try:
    import flask
    print("   ✓ Flask available")
except:
    print("   ✗ Flask not available")

print("\n3. Testing database connection...")
try:
    import sqlite3
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM questions")
    count = cursor.fetchone()[0]
    print(f"   ✓ Database connected, {count} questions found")
    conn.close()
except Exception as e:
    print(f"   ✗ Database error: {e}")

print("\n4. Checking templates...")
templates_needed = ["login.html", "subject.html", "quiz.html"]
all_exist = True
for template in templates_needed:
    path = os.path.join("templates", template)
    if os.path.exists(path):
        print(f"   ✓ {template} exists")
    else:
        print(f"   ✗ {template} NOT FOUND in templates/ folder")
        all_exist = False

print("\n=== INSTRUCTIONS ===")
print("1. Start Flask server: python app.py")
print("2. Open browser to: http://localhost:5000")
print("3. If port 5000 is busy, Flask will show alternative port")
print("\nIf Flask says 'Address already in use':")
print("- Close other Python programs")
print("- Or use: python app.py --port 5001")
print("- Then go to: http://localhost:5001")

print("\n=== TROUBLESHOOTING ===")
print("Common issues:")
print("1. Flask not installed: pip install flask")
print("2. Port 5000 in use: Kill process or use different port")
print("3. No templates folder: Create 'templates' folder with HTML files")
print("4. Wrong working directory: Make sure you're in project folder")

# Check if Flask might be running
print("\n=== CHECKING IF FLASK IS RUNNING ===")
try:
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', 5000))
    if result == 0:
        print("   ⚠️  Port 5000 is open - Flask might be running!")
        print("   Go to: http://localhost:5000")
    else:
        print("   ✗ Port 5000 is closed - Flask is NOT running")
        print("   Start Flask with: python app.py")
    sock.close()
except:
    print("   Could not check port")

input("\nPress Enter to exit...")
