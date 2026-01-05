import sqlite3
import os
import hashlib

# Remove old database if exists
if os.path.exists("database.db"):
    print("Removing old database...")
    try:
        os.remove("database.db")
    except:
        print("Could not remove old database, continuing...")

# Create database connection
conn = sqlite3.connect("database.db")
cur = conn.cursor()

# Create users table
cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

# Create questions table
cur.execute("""
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject TEXT NOT NULL,
    question TEXT NOT NULL,
    option1 TEXT NOT NULL,
    option2 TEXT NOT NULL,
    option3 TEXT NOT NULL,
    option4 TEXT NOT NULL,
    correct TEXT NOT NULL
)
""")

# Create results table
cur.execute("""
CREATE TABLE IF NOT EXISTS results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    username TEXT NOT NULL,
    subject TEXT NOT NULL,
    score INTEGER NOT NULL,
    total INTEGER NOT NULL,
    percentage REAL NOT NULL,
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

# Create indexes
cur.execute("CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)")
cur.execute("CREATE INDEX IF NOT EXISTS idx_questions_subject ON questions(subject)")
cur.execute("CREATE INDEX IF NOT EXISTS idx_results_user_id ON results(user_id)")

# Add default admin user (password: admin123)
import secrets
def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)
    password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
    return password_hash, salt

admin_password = "admin123"
admin_hash, admin_salt = hash_password(admin_password)
admin_stored_hash = f"{admin_salt}${admin_hash}"

try:
    cur.execute("INSERT OR IGNORE INTO users (username, password_hash) VALUES (?, ?)", 
                ("admin", admin_stored_hash))
    print("Default admin user created: admin / admin123")
except:
    print("Admin user already exists or could not be created")

# PYTHON QUESTIONS
python_questions = [
    ("Python", "What is the output of print(type([]))?", "<class 'list'>", "<class 'array'>", "<class 'tuple'>", "<class 'dict'>", "A"),
    ("Python", "Which keyword is used to define a function in Python?", "func", "define", "def", "function", "C"),
    ("Python", "How do you create a list in Python?", "list = ()", "list = []", "list = {}", "list = <>", "B"),
    ("Python", "What does the 'len()' function do?", "Returns the length", "Converts to lowercase", "Sorts the list", "Finds maximum", "A"),
    ("Python", "Which method is used to add an element to a list?", "add()", "append()", "insert()", "push()", "B"),
    ("Python", "What is the correct syntax to import a module?", "import module", "include module", "require module", "use module", "A"),
    ("Python", "How do you start a for loop in Python?", "for i in range:", "for i in range()", "for i in range", "for i in range():", "D"),
    ("Python", "Which operator is used for exponentiation?", "^", "**", "^^", "//", "B"),
    ("Python", "What is the output of print(2 + 3 * 4)?", "20", "14", "24", "9", "B"),
    ("Python", "How do you create a comment in Python?", "// comment", "# comment", "/* comment */", "<!-- comment -->", "B"),
    ("Python", "Which data type is mutable in Python?", "int", "string", "tuple", "list", "D"),
    ("Python", "What does OOP stand for?", "Object-Oriented Programming", "Object-Option Programming", "Object-Output Process", "Oriented Object Program", "A"),
    ("Python", "How do you open a file for reading?", "file.open('r')", "open(file, 'read')", "open(file, 'r')", "read(file)", "C"),
    ("Python", "What is Django?", "A Python web framework", "A database", "A Python IDE", "A testing tool", "A"),
    ("Python", "Which module is used for mathematical operations?", "calc", "math", "numpy", "pandas", "B"),
]

# JAVA QUESTIONS
java_questions = [
    ("Java", "What is the default value of boolean in Java?", "true", "false", "0", "null", "B"),
    ("Java", "Which keyword is used to create a class in Java?", "class", "Class", "className", "struct", "A"),
    ("Java", "What does JVM stand for?", "Java Virtual Machine", "Java Variable Machine", "Java Visual Machine", "Java Verified Machine", "A"),
    ("Java", "Which collection maintains insertion order?", "HashSet", "TreeSet", "LinkedList", "HashMap", "C"),
    ("Java", "How do you create an object in Java?", "ClassName obj = new ClassName()", "ClassName obj = ClassName()", "obj = new ClassName()", "new obj = ClassName()", "A"),
    ("Java", "Which keyword is used for inheritance?", "extends", "inherits", "implements", "super", "A"),
    ("Java", "What is the entry point of a Java program?", "start()", "init()", "main()", "run()", "C"),
    ("Java", "Which package contains Scanner class?", "java.util", "java.io", "java.lang", "java.net", "A"),
    ("Java", "What is used to handle exceptions?", "try-catch", "error-handle", "exception", "catch-throw", "A"),
    ("Java", "Which is not a Java feature?", "Platform Independent", "Object-Oriented", "Use of pointers", "Multithreaded", "C"),
    ("Java", "What is the size of int in Java?", "2 bytes", "4 bytes", "8 bytes", "Depends on OS", "B"),
    ("Java", "Which keyword creates a constant?", "final", "const", "static", "constant", "A"),
    ("Java", "What is method overloading?", "Same name, different parameters", "Different name, same parameters", "Same name, same parameters", "Inherited methods", "A"),
    ("Java", "Which is not a primitive data type?", "int", "float", "String", "boolean", "C"),
    ("Java", "What does JDK stand for?", "Java Development Kit", "Java Design Kit", "Java Deployment Kit", "Java Debugging Kit", "A"),
]

# HTML QUESTIONS
html_questions = [
    ("HTML", "What does HTML stand for?", "Hyper Text Markup Language", "High Tech Modern Language", "Hyper Transfer Markup Language", "Home Tool Markup Language", "A"),
    ("HTML", "Which tag is used for the largest heading?", "<h6>", "<h1>", "<head>", "<header>", "B"),
    ("HTML", "How do you create a hyperlink?", "<a href='url'>link</a>", "<link>url</link>", "<href>url</href>", "<url>link</url>", "A"),
    ("HTML", "Which tag inserts a line break?", "<br>", "<lb>", "<break>", "<newline>", "A"),
    ("HTML", "How do you add a comment in HTML?", "// comment", "<!-- comment -->", "/* comment */", "<! comment>", "B"),
    ("HTML", "Which attribute is used for inline styling?", "class", "id", "style", "css", "C"),
    ("HTML", "What is the correct DOCTYPE for HTML5?", "<!DOCTYPE html>", "<!DOCTYPE HTML5>", "<!DOCTYPE>", "<HTML>", "A"),
    ("HTML", "Which tag creates a numbered list?", "<ul>", "<ol>", "<li>", "<list>", "B"),
    ("HTML", "How do you make text bold?", "<strong> or <b>", "<bold>", "<em>", "<i>", "A"),
    ("HTML", "Which tag defines a table row?", "<tr>", "<td>", "<th>", "<table>", "A"),
    ("HTML", "What does CSS stand for?", "Cascading Style Sheets", "Computer Style Sheets", "Creative Style System", "Colorful Style Sheets", "A"),
    ("HTML", "Which is a block-level element?", "<div>", "<span>", "<a>", "<img>", "A"),
    ("HTML", "How do you add an image?", "<img src='image.jpg'>", "<image src='image.jpg'>", "<picture src='image.jpg'>", "<src img='image.jpg'>", "A"),
    ("HTML", "Which is a semantic element?", "<header>", "<div>", "<span>", "<container>", "A"),
    ("HTML", "What does DOM stand for?", "Document Object Model", "Data Object Model", "Document Oriented Model", "Display Object Method", "A"),
]

# C PROGRAMMING QUESTIONS
c_questions = [
    ("C Programming", "What is the size of int in 32-bit C?", "2 bytes", "4 bytes", "8 bytes", "Depends on compiler", "B"),
    ("C Programming", "Which operator is used for pointer dereferencing?", "*", "&", "->", ".", "A"),
    ("C Programming", "What does malloc() function do?", "Frees memory", "Allocates memory", "Opens file", "Closes file", "B"),
    ("C Programming", "How do you print in C?", "print()", "console.log()", "printf()", "System.out.println()", "C"),
    ("C Programming", "Which loop is guaranteed to execute at least once?", "for", "while", "do-while", "if-else", "C"),
    ("C Programming", "What is a pointer?", "Variable that stores address", "Variable that stores value", "Function", "Data type", "A"),
    ("C Programming", "Which header file is for input/output?", "<stdio.h>", "<stdlib.h>", "<math.h>", "<string.h>", "A"),
    ("C Programming", "What is ++ operator called?", "Increment", "Decrement", "Addition", "Multiplication", "A"),
    ("C Programming", "How to declare a constant in C?", "#define or const", "constant", "final", "static", "A"),
    ("C Programming", "Which is not a valid variable name?", "2var", "_var", "var2", "my_var", "A"),
    ("C Programming", "What is the output of printf('%d', 5/2)?", "2", "2.5", "2.0", "3", "A"),
    ("C Programming", "Which is not a storage class?", "auto", "register", "static", "constant", "D"),
    ("C Programming", "What does NULL represent?", "Empty pointer", "Zero", "End of string", "False", "A"),
    ("C Programming", "Which is used for dynamic memory allocation?", "malloc()", "alloc()", "new", "create()", "A"),
    ("C Programming", "What is a structure?", "User-defined data type", "Predefined data type", "Function", "Operator", "A"),
]

# MATHEMATICS QUESTIONS
math_questions = [
    ("Mathematics", "What is 15 × 7?", "95", "105", "115", "125", "B"),
    ("Mathematics", "What is the square root of 144?", "11", "12", "13", "14", "B"),
    ("Mathematics", "What is 3/4 as a percentage?", "25%", "50%", "75%", "100%", "C"),
    ("Mathematics", "Solve: 2x + 5 = 15", "x = 5", "x = 10", "x = 7.5", "x = 2.5", "A"),
    ("Mathematics", "What is the area of a circle with radius 7?", "49π", "14π", "28π", "7π", "A"),
    ("Mathematics", "What is 8² + 6²?", "100", "64", "36", "28", "A"),
    ("Mathematics", "What is the value of π (pi)?", "2.14", "3.14", "4.14", "3.41", "B"),
    ("Mathematics", "What is 25% of 200?", "25", "50", "75", "100", "B"),
    ("Mathematics", "Simplify: (3 + 5) × 2", "16", "13", "11", "8", "A"),
    ("Mathematics", "What is the next prime number after 7?", "8", "9", "10", "11", "D"),
    ("Mathematics", "What is 12 ÷ 0.5?", "6", "12", "24", "48", "C"),
    ("Mathematics", "What is the average of 10, 20, 30?", "20", "25", "30", "15", "A"),
    ("Mathematics", "If a triangle has angles 60° and 70°, what is the third angle?", "50°", "60°", "70°", "80°", "A"),
    ("Mathematics", "What is 0.75 as a fraction?", "1/4", "1/2", "3/4", "4/5", "C"),
    ("Mathematics", "What is 2³ × 2²?", "16", "32", "64", "8", "B"),
]

# DSA QUESTIONS
dsa_questions = [
    ("DSA", "Which data structure uses LIFO?", "Queue", "Stack", "Array", "Linked List", "B"),
    ("DSA", "What is time complexity of binary search?", "O(n)", "O(log n)", "O(n²)", "O(1)", "B"),
    ("DSA", "Which is not a sorting algorithm?", "Quick Sort", "Bubble Sort", "Binary Sort", "Merge Sort", "C"),
    ("DSA", "What does FIFO stand for?", "First In First Out", "First In Last Out", "Fast In Fast Out", "First Input First Output", "A"),
    ("DSA", "Which data structure uses pointers?", "Array", "Stack", "Queue", "Linked List", "D"),
    ("DSA", "What is the height of a binary tree with 31 nodes?", "4", "5", "6", "7", "B"),
    ("DSA", "Which algorithm uses divide and conquer?", "Bubble Sort", "Merge Sort", "Selection Sort", "Insertion Sort", "B"),
    ("DSA", "What is a complete binary tree?", "All levels filled except last", "Only root has children", "All nodes have 2 children", "No nodes have children", "A"),
    ("DSA", "Which is a linear data structure?", "Tree", "Graph", "Array", "Heap", "C"),
    ("DSA", "What does DFS stand for?", "Depth First Search", "Depth First Sort", "Data First Search", "Depth Finding Search", "A"),
    ("DSA", "What is a hash table?", "Key-value storage", "Sorted array", "Tree structure", "Linked list", "A"),
    ("DSA", "Which has O(1) time complexity?", "Array access by index", "Binary search", "Linear search", "Merge sort", "A"),
    ("DSA", "What is recursion?", "Function calling itself", "Loop structure", "Data structure", "Sorting algorithm", "A"),
    ("DSA", "What is a leaf node?", "Node with no children", "Root node", "Middle node", "Parent node", "A"),
    ("DSA", "What is Big O notation?", "Measures time complexity", "Sorting algorithm", "Data structure", "Programming language", "A"),
]

# Combine all questions
all_questions = python_questions + java_questions + html_questions + c_questions + math_questions + dsa_questions

# Insert all questions
question_count = 0
try:
    for question in all_questions:
        cur.execute("""
            INSERT INTO questions (subject, question, option1, option2, option3, option4, correct)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, question)
        question_count += 1
    print(f"Inserted {question_count} questions successfully")
except Exception as e:
    print(f"Error inserting questions: {e}")

# Commit changes
conn.commit()

# Verify data
print("\n" + "="*60)
print("DATABASE CREATION COMPLETE")
print("="*60)

try:
    # Count questions
    cur.execute("SELECT COUNT(*) FROM questions")
    total_questions = cur.fetchone()[0]
    print(f"Total questions in database: {total_questions}")
    
    # List subjects
    cur.execute("SELECT DISTINCT subject FROM questions ORDER BY subject")
    subjects = cur.fetchall()
    print("\nSubjects available:")
    for subject in subjects:
        cur.execute("SELECT COUNT(*) FROM questions WHERE subject = ?", (subject[0],))
        count = cur.fetchone()[0]
        print(f"  • {subject[0]}: {count} questions")
    
    # Count users
    cur.execute("SELECT COUNT(*) FROM users")
    user_count = cur.fetchone()[0]
    print(f"\nTotal users: {user_count}")
    
    # Show default login
    print("\n" + "="*60)
    print("DEFAULT LOGIN CREDENTIALS:")
    print("Username: admin")
    print("Password: admin123")
    print("="*60)
    
except Exception as e:
    print(f"Error verifying data: {e}")

# Close connection
conn.close()

print("\nNEXT STEPS:")
print("1. Run: python app.py")
print("2. Open: http://localhost:5000")
print("3. Login with admin/admin123 or register new account")
print("="*60)
