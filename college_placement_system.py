import sqlite3

conn = sqlite3.connect("placement.db")
cur = conn.cursor()

cur.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        branch TEXT NOT NULL,
        cgpa REAL NOT NULL,
        contact TEXT,
        placed INTEGER DEFAULT 0
    )
""")

cur.execute("""
    CREATE TABLE IF NOT EXISTS companies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        package REAL NOT NULL,
        min_cgpa REAL NOT NULL,
        eligible_branch TEXT NOT NULL
    )
""")

cur.execute("""
    CREATE TABLE IF NOT EXISTS placements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        company_id INTEGER,
        FOREIGN KEY(student_id) REFERENCES students(id),
        FOREIGN KEY(company_id) REFERENCES companies(id)
    )
""")

conn.commit()


def add_student():
    name = input("Enter student name: ")
    branch = input("Enter branch (e.g. CSE, ECE): ")
    cgpa = float(input("Enter CGPA: "))
    contact = input("Enter contact number: ")
    cur.execute("INSERT INTO students (name, branch, cgpa, contact) VALUES (?, ?, ?, ?)",
                (name, branch, cgpa, contact))
    conn.commit()
    print("Student added successfully.")


def view_students():
    cur.execute("SELECT * FROM students")
    rows = cur.fetchall()
    if not rows:
        print("No students found.")
        return
    print(f"\n{'ID':<5} {'Name':<20} {'Branch':<8} {'CGPA':<6} {'Contact':<12} {'Placed'}")
    print("-" * 60)
    for r in rows:
        placed = "Yes" if r[5] else "No"
        print(f"{r[0]:<5} {r[1]:<20} {r[2]:<8} {r[3]:<6} {r[4]:<12} {placed}")


def add_company():
    name = input("Enter company name: ")
    package = float(input("Enter package offered (LPA): "))
    min_cgpa = float(input("Enter minimum CGPA required: "))
    branch = input("Enter eligible branch (e.g. CSE, ECE, ALL): ")
    cur.execute("INSERT INTO companies (name, package, min_cgpa, eligible_branch) VALUES (?, ?, ?, ?)",
                (name, package, min_cgpa, branch))
    conn.commit()
    print("Company added successfully.")


def view_companies():
    cur.execute("SELECT * FROM companies")
    rows = cur.fetchall()
    if not rows:
        print("No companies found.")
        return
    print(f"\n{'ID':<5} {'Company':<20} {'Package':<10} {'Min CGPA':<10} {'Branch'}")
    print("-" * 55)
    for r in rows:
        print(f"{r[0]:<5} {r[1]:<20} {r[2]:<10} {r[3]:<10} {r[4]}")


def check_eligible():
    view_companies()
    cid = int(input("\nEnter Company ID to check eligibility: "))
    cur.execute("SELECT * FROM companies WHERE id = ?", (cid,))
    company = cur.fetchone()
    if not company:
        print("Company not found.")
        return
    branch_filter = "" if company[4].upper() == "ALL" else " AND branch = ?"
    query = f"SELECT * FROM students WHERE cgpa >= ? AND placed = 0{branch_filter}"
    params = (company[3], company[4]) if company[4].upper() != "ALL" else (company[3],)
    cur.execute(query, params)
    students = cur.fetchall()
    print(f"\nEligible students for {company[1]} (Package: {company[2]} LPA):")
    if not students:
        print("No eligible students found.")
        return
    print(f"\n{'ID':<5} {'Name':<20} {'Branch':<8} {'CGPA'}")
    print("-" * 40)
    for s in students:
        print(f"{s[0]:<5} {s[1]:<20} {s[2]:<8} {s[3]}")


def record_placement():
    view_students()
    sid = int(input("\nEnter Student ID: "))
    view_companies()
    cid = int(input("Enter Company ID: "))
    cur.execute("SELECT * FROM students WHERE id = ?", (sid,))
    student = cur.fetchone()
    cur.execute("SELECT * FROM companies WHERE id = ?", (cid,))
    company = cur.fetchone()
    if not student or not company:
        print("Invalid student or company ID.")
        return
    if student[5]:
        print("Student is already placed.")
        return
    cur.execute("INSERT INTO placements (student_id, company_id) VALUES (?, ?)", (sid, cid))
    cur.execute("UPDATE students SET placed = 1 WHERE id = ?", (sid,))
    conn.commit()
    print(f"{student[1]} successfully placed at {company[1]}.")


def view_report():
    cur.execute("""
        SELECT s.name, s.branch, s.cgpa, c.name, c.package
        FROM students s
        LEFT JOIN placements p ON s.id = p.student_id
        LEFT JOIN companies c ON p.company_id = c.id
    """)
    rows = cur.fetchall()
    print(f"\n{'Student':<20} {'Branch':<8} {'CGPA':<6} {'Company':<20} {'Package'}")
    print("-" * 65)
    for r in rows:
        company = r[3] if r[3] else "Not Placed"
        package = str(r[4]) + " LPA" if r[4] else "-"
        print(f"{r[0]:<20} {r[1]:<8} {r[2]:<6} {company:<20} {package}")


def menu():
    while True:
        print("\n===== College Placement System =====")
        print("1. Add Student")
        print("2. View All Students")
        print("3. Add Company")
        print("4. View All Companies")
        print("5. Check Eligible Students for a Company")
        print("6. Record Placement")
        print("7. View Placement Report")
        print("8. Exit")
        choice = input("Enter choice: ")

        if choice == "1":
            add_student()
        elif choice == "2":
            view_students()
        elif choice == "3":
            add_company()
        elif choice == "4":
            view_companies()
        elif choice == "5":
            check_eligible()
        elif choice == "6":
            record_placement()
        elif choice == "7":
            view_report()
        elif choice == "8":
            print("Goodbye!")
            conn.close()
            break
        else:
            print("Invalid choice. Try again.")


menu()
