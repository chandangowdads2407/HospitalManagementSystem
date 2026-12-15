
from flask import Flask, render_template, request, redirect, url_for, flash , session , jsonify
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date

app = Flask(__name__)
app.secret_key = "carewell_secret_key"

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Chandu@2407",
    database="hospital_management"
)
if db.is_connected():
    print("Successfully connected to Hospital Management Database!")


@app.route("/")
def home():
    return render_template("index.html")



@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        patient_name = request.form["patient_name"]
        date_of_birth = request.form["date_of_birth"]
        gender = request.form["gender"]
        phone_number = request.form["phone_number"]
        email = request.form.get("email") or None
        address = request.form.get("address") or None

        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:
            flash("Passwords do not match!", "error")
            return redirect(url_for("register"))

        password_hash = generate_password_hash(password)

        cursor = db.cursor()

        query = """
            INSERT INTO Patients
            (patient_name, date_of_birth, gender, phone_number,
             email, address, password_hash)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            patient_name,
            date_of_birth,
            gender,
            phone_number,
            email,
            address,
            password_hash
        )

        try:
            cursor.execute(query, values)
            db.commit()

            flash("Patient Registered Successfully!", "success")

        except mysql.connector.IntegrityError:
            db.rollback()
            flash("Phone number or email already exists!", "error")

        finally:
            cursor.close()

        return redirect(url_for("register"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        phone_number = request.form["phone_number"]
        password = request.form["password"]

        cursor = db.cursor(dictionary=True)

        query = """
            SELECT patient_id, patient_name, phone_number, password_hash
            FROM Patients
            WHERE phone_number = %s
        """

        cursor.execute(query, (phone_number,))
        patient = cursor.fetchone()
        cursor.close()

        if patient and patient["password_hash"] and check_password_hash(
            patient["password_hash"], password
        ):

            session["patient_id"] = patient["patient_id"]
            session["patient_name"] = patient["patient_name"]

            flash("Login successful!", "success")
            return redirect(url_for("patient_dashboard"))

        else:
            flash("Invalid phone number or password!", "error")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/doctor-login", methods=["GET", "POST"])
def doctor_login():

    if request.method == "POST":

        phone_number = request.form["phone_number"]
        password = request.form["password"]

        cursor = db.cursor(dictionary=True)

        query = """
            SELECT *
            FROM Doctors
            WHERE phone_number = %s
        """

        cursor.execute(query, (phone_number,))
        doctor = cursor.fetchone()
        cursor.close()

        if doctor and doctor["password_hash"] and check_password_hash(
            doctor["password_hash"], password
        ):

            session.clear()
            session["doctor_id"] = doctor["doctor_id"]
            session["doctor_name"] = doctor["doctor_name"]

            return redirect(url_for("doctor_dashboard"))

        else:
            flash("Invalid phone number or password!", "error")
            return redirect(url_for("doctor_login"))

    return render_template("doctor_login.html")


@app.route("/receptionist-login", methods=["GET", "POST"])
def receptionist_login():

    if request.method == "POST":
        print("RECEPTIONIST LOGIN FORM SUBMITTED")

        phone_number = request.form["phone_number"]
        password = request.form["password"]

        cursor = db.cursor(dictionary=True)

        query = """
            SELECT *
            FROM Receptionists
            WHERE phone_number = %s
            AND employment_status = 'Active'
        """

        cursor.execute(query, (phone_number,))
        receptionist = cursor.fetchone()
        cursor.close()

        if receptionist and check_password_hash(
            receptionist["password_hash"], password
        ):

            session.clear()
            session["receptionist_id"] = receptionist["receptionist_id"]
            session["receptionist_name"] = receptionist["receptionist_name"]

            return redirect(url_for("receptionist_dashboard"))

        else:
            flash("Invalid phone number or password!", "error")
            return redirect(url_for("receptionist_login"))

    return render_template("receptionist_login.html")

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        phone_number = request.form["phone_number"]
        password = request.form["password"]

        cursor = db.cursor(dictionary=True)

        query = """
            SELECT *
            FROM Admins
            WHERE phone_number = %s
        """

        cursor.execute(query, (phone_number,))
        admin = cursor.fetchone()
        cursor.close()

        if admin and check_password_hash(
            admin["password_hash"], password
        ):

            session.clear()
            session["admin_id"] = admin["admin_id"]
            session["admin_name"] = admin["admin_name"]

            return redirect(url_for("admin_dashboard"))

        else:
            flash("Invalid phone number or password!", "error")
            return redirect(url_for("admin_login"))

    return render_template("admin_login.html")

@app.route("/admin-dashboard")
def admin_dashboard():

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) AS total FROM Patients")
    total_patients = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM Doctors")
    total_doctors = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM Receptionists")
    total_receptionists = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM Departments")
    total_departments = cursor.fetchone()["total"]

    cursor.close()

    return render_template(
        "admin_dashboard.html",
        total_patients=total_patients,
        total_doctors=total_doctors,
        total_receptionists=total_receptionists,
        total_departments=total_departments
    )

@app.route("/admin-view-patients")
def admin_view_patients():

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            patient_id,
            patient_name,
            date_of_birth,
            gender,
            phone_number,
            email
        FROM Patients
        ORDER BY patient_id DESC
    """

    cursor.execute(query)
    patients = cursor.fetchall()
    cursor.close()

    return render_template(
        "admin_view_patients.html",
        patients=patients
    )

@app.route("/admin-register-patient", methods=["GET", "POST"])
def admin_register_patient():

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    if request.method == "POST":

        patient_name = request.form["patient_name"]
        date_of_birth = request.form["date_of_birth"]
        gender = request.form["gender"]
        phone_number = request.form["phone_number"]
        email = request.form.get("email") or None
        address = request.form.get("address") or None

        cursor = db.cursor()

        query = """
            INSERT INTO Patients
            (patient_name, date_of_birth, gender,
             phone_number, email, address)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            patient_name,
            date_of_birth,
            gender,
            phone_number,
            email,
            address
        )

        try:
            cursor.execute(query, values)
            db.commit()

            flash("Patient Registered Successfully!", "success")

        except mysql.connector.IntegrityError:
            db.rollback()
            flash("Phone number or email already exists!", "error")

        finally:
            cursor.close()

        return redirect(url_for("admin_register_patient"))

    return render_template("admin_register_patient.html")

@app.route("/admin-doctors")
def admin_doctors():

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    return render_template("admin_doctors.html")

@app.route("/admin-view-doctors")
def admin_view_doctors():

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            d.doctor_id,
            d.doctor_name,
            d.specialization,
            d.phone_number,
            d.email,
            dep.department_name
        FROM Doctors d
        JOIN Departments dep
        ON d.department_id = dep.department_id
        ORDER BY d.doctor_id DESC
    """

    cursor.execute(query)
    doctors = cursor.fetchall()
    cursor.close()

    return render_template(
        "admin_view_doctors.html",
        doctors=doctors
    )

@app.route("/admin-view-departments")
def admin_view_departments():

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            department_id,
            department_name,
            description
        FROM Departments
        ORDER BY department_id DESC
    """

    cursor.execute(query)
    departments = cursor.fetchall()
    cursor.close()

    return render_template(
        "admin_view_departments.html",
        departments=departments
    )
@app.route("/admin-edit-department/<int:department_id>", methods=["GET", "POST"])
def admin_edit_department(department_id):

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM Departments WHERE department_id = %s",
        (department_id,)
    )

    department = cursor.fetchone()

    if department is None:
        cursor.close()
        flash("Department not found!", "error")
        return redirect(url_for("admin_view_departments"))

    if request.method == "POST":

        department_name = request.form["department_name"]
        description = request.form.get("description") or None

        query = """
            UPDATE Departments
            SET department_name = %s,
                description = %s
            WHERE department_id = %s
        """

        values = (
            department_name,
            description,
            department_id
        )

        try:
            cursor.execute(query, values)
            db.commit()

            flash("Department details updated successfully!", "success")

            cursor.close()
            return redirect(url_for("admin_view_departments"))

        except mysql.connector.IntegrityError:
            db.rollback()
            flash("Department name already exists!", "error")

    cursor.close()

    return render_template(
        "admin_edit_department.html",
        department=department
    )
@app.route("/admin-delete-department/<int:department_id>", methods=["POST"])
def admin_delete_department(department_id):

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    cursor = db.cursor()

    try:
        # Check whether doctors are assigned to this department
        cursor.execute(
            "SELECT COUNT(*) FROM Doctors WHERE department_id = %s",
            (department_id,)
        )

        total_doctors = cursor.fetchone()[0]

        if total_doctors > 0:
            flash(
                "Cannot delete this department because doctors are assigned to it!",
                "error"
            )

        else:
            cursor.execute(
                "DELETE FROM Departments WHERE department_id = %s",
                (department_id,)
            )

            if cursor.rowcount == 0:
                flash("Department not found!", "error")
            else:
                db.commit()
                flash("Department deleted successfully!", "success")

    except mysql.connector.Error:
        db.rollback()
        flash("Unable to delete this department!", "error")

    finally:
        cursor.close()

    return redirect(url_for("admin_view_departments"))
    

@app.route("/admin-add-department", methods=["GET", "POST"])
def admin_add_department():

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    if request.method == "POST":

        department_name = request.form["department_name"]
        description = request.form.get("description") or None

        cursor = db.cursor()

        query = """
            INSERT INTO Departments
            (department_name, description)
            VALUES (%s, %s)
        """

        values = (department_name, description)

        try:
            cursor.execute(query, values)
            db.commit()

            flash("Department Added Successfully!", "success")

        except mysql.connector.IntegrityError:
            db.rollback()
            flash("Department name already exists!", "error")

        finally:
            cursor.close()

        return redirect(url_for("admin_add_department"))

    return render_template("admin_add_department.html")

@app.route("/admin-add-doctor", methods=["GET", "POST"])
def admin_add_doctor():

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    if request.method == "POST":

        doctor_name = request.form["doctor_name"]
        specialization = request.form["specialization"]
        phone_number = request.form["phone_number"]
        email = request.form.get("email") or None
        department_id = request.form["department_id"]

        cursor = db.cursor()

        query = """
            INSERT INTO Doctors
            (doctor_name, specialization, phone_number,
             email, department_id)
            VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            doctor_name,
            specialization,
            phone_number,
            email,
            department_id
        )

        try:
            cursor.execute(query, values)
            db.commit()

            flash("Doctor Added Successfully!", "success")

        except mysql.connector.IntegrityError:
            db.rollback()
            flash("Phone number or email already exists!", "error")

        finally:
            cursor.close()

        return redirect(url_for("admin_add_doctor"))

    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT department_id, department_name
        FROM Departments
        ORDER BY department_name
    """)

    departments = cursor.fetchall()
    cursor.close()

    return render_template(
        "admin_add_doctor.html",
        departments=departments
    )

@app.route("/admin-receptionists")
def admin_receptionists():

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    return render_template("admin_receptionists.html")

@app.route("/admin-departments")
def admin_departments():

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    return render_template("admin_departments.html")
    
@app.route("/admin-view-receptionists")
def admin_view_receptionists():

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            receptionist_id,
            receptionist_name,
            date_of_birth,
            gender,
            phone_number,
            email,
            address,
            joining_date,
            shift,
            employment_status
        FROM Receptionists
        ORDER BY receptionist_id DESC
    """

    cursor.execute(query)
    receptionists = cursor.fetchall()
    cursor.close()

    return render_template(
        "admin_view_receptionists.html",
        receptionists=receptionists
    )


@app.route("/admin-edit-receptionist/<int:receptionist_id>", methods=["GET", "POST"])
def admin_edit_receptionist(receptionist_id):

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM Receptionists WHERE receptionist_id = %s",
        (receptionist_id,)
    )

    receptionist = cursor.fetchone()

    if receptionist is None:
        cursor.close()
        flash("Receptionist not found!", "error")
        return redirect(url_for("admin_view_receptionists"))

    if request.method == "POST":

        receptionist_name = request.form["receptionist_name"]
        date_of_birth = request.form.get("date_of_birth") or None
        gender = request.form.get("gender") or None
        phone_number = request.form["phone_number"]
        email = request.form["email"]
        address = request.form.get("address") or None
        joining_date = request.form.get("joining_date") or None
        shift = request.form.get("shift") or None
        employment_status = request.form["employment_status"]

        query = """
            UPDATE Receptionists
            SET
                receptionist_name = %s,
                date_of_birth = %s,
                gender = %s,
                phone_number = %s,
                email = %s,
                address = %s,
                joining_date = %s,
                shift = %s,
                employment_status = %s
            WHERE receptionist_id = %s
        """

        values = (
            receptionist_name,
            date_of_birth,
            gender,
            phone_number,
            email,
            address,
            joining_date,
            shift,
            employment_status,
            receptionist_id
        )

        try:
            cursor.execute(query, values)
            db.commit()
            flash("Receptionist details updated successfully!", "success")
            cursor.close()
            return redirect(url_for("admin_view_receptionists"))

        except mysql.connector.IntegrityError:
            db.rollback()
            flash("Phone number or email already exists!", "error")

    cursor.close()

    return render_template(
        "admin_edit_receptionist.html",
        receptionist=receptionist
    )


@app.route("/admin-delete-receptionist/<int:receptionist_id>", methods=["POST"])
def admin_delete_receptionist(receptionist_id):

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    cursor = db.cursor()

    try:
        cursor.execute(
            "DELETE FROM Receptionists WHERE receptionist_id = %s",
            (receptionist_id,)
        )

        if cursor.rowcount == 0:
            flash("Receptionist not found!", "error")
        else:
            db.commit()
            flash("Receptionist deleted successfully!", "success")

    except mysql.connector.Error:
        db.rollback()
        flash(
            "Unable to delete receptionist. Related records may exist.",
            "error"
        )

    finally:
        cursor.close()

    return redirect(url_for("admin_view_receptionists"))

@app.route("/admin-add-receptionist", methods=["GET", "POST"])
def admin_add_receptionist():

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    if request.method == "POST":

        receptionist_name = request.form["receptionist_name"]
        date_of_birth = request.form.get("date_of_birth") or None
        gender = request.form.get("gender") or None
        phone_number = request.form["phone_number"]
        email = request.form["email"]
        address = request.form.get("address") or None
        joining_date = request.form.get("joining_date") or None
        shift = request.form.get("shift") or None
        employment_status = request.form["employment_status"]

        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:
            flash("Passwords do not match!", "error")
            return redirect(url_for("admin_add_receptionist"))

        password_hash = generate_password_hash(password)

        cursor = db.cursor()

        query = """
            INSERT INTO Receptionists
            (
                receptionist_name,
                date_of_birth,
                gender,
                phone_number,
                email,
                address,
                joining_date,
                shift,
                employment_status,
                password_hash
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            receptionist_name,
            date_of_birth,
            gender,
            phone_number,
            email,
            address,
            joining_date,
            shift,
            employment_status,
            password_hash
        )

        try:
            cursor.execute(query, values)
            db.commit()

            flash("Receptionist Added Successfully!", "success")

        except mysql.connector.IntegrityError:
            db.rollback()
            flash("Phone number or email already exists!", "error")

        finally:
            cursor.close()

        return redirect(url_for("admin_add_receptionist"))

    return render_template("admin_add_receptionist.html")


@app.route("/receptionist-dashboard")
def receptionist_dashboard():

    if "receptionist_id" not in session:
        flash("Please login as a receptionist first!", "error")
        return redirect(url_for("receptionist_login"))

    return render_template(
        "receptionist_dashboard.html"
    )

@app.route("/receptionist-patients")
def receptionist_patients():

    if "receptionist_id" not in session:
        flash("Please login as a receptionist first!", "error")
        return redirect(url_for("receptionist_login"))

    return render_template("receptionist_patients.html")

@app.route("/receptionist-register-patient", methods=["GET", "POST"])
def receptionist_register_patient():

    if "receptionist_id" not in session:
        flash("Please login as a receptionist first!", "error")
        return redirect(url_for("receptionist_login"))

    if request.method == "POST":

        patient_name = request.form["patient_name"]
        date_of_birth = request.form["date_of_birth"]
        gender = request.form["gender"]
        phone_number = request.form["phone_number"]
        email = request.form.get("email") or None
        address = request.form.get("address") or None

        cursor = db.cursor()

        query = """
            INSERT INTO Patients
            (patient_name, date_of_birth, gender,
             phone_number, email, address)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            patient_name,
            date_of_birth,
            gender,
            phone_number,
            email,
            address
        )

        try:
            cursor.execute(query, values)
            db.commit()

            flash("Patient Registered Successfully!", "success")

        except mysql.connector.IntegrityError:
            db.rollback()
            flash("Phone number or email already exists!", "error")

        finally:
            cursor.close()

        return redirect(url_for("receptionist_register_patient"))

    return render_template("receptionist_register_patient.html")


@app.route("/receptionist-view-patients")
def receptionist_view_patients():

    if "receptionist_id" not in session:
        flash("Please login as a receptionist first!", "error")
        return redirect(url_for("receptionist_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            patient_id,
            patient_name,
            date_of_birth,
            gender,
            phone_number,
            email
        FROM Patients
        ORDER BY patient_id DESC
    """

    cursor.execute(query)
    patients = cursor.fetchall()

    cursor.close()

    return render_template(
        "receptionist_view_patients.html",
        patients=patients
    )

@app.route("/receptionist-patient-details/<int:patient_id>")
def receptionist_patient_details(patient_id):

    if "receptionist_id" not in session:
        flash("Please login as a receptionist first!", "error")
        return redirect(url_for("receptionist_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            patient_id,
            patient_name,
            date_of_birth,
            gender,
            phone_number,
            email,
            address
        FROM Patients
        WHERE patient_id = %s
    """

    cursor.execute(query, (patient_id,))
    patient = cursor.fetchone()

    cursor.close()

    if not patient:
        flash("Patient not found!", "error")
        return redirect(url_for("receptionist_view_patients"))

    return render_template(
        "receptionist_patient_details.html",
        patient=patient
    )

@app.route("/receptionist-appointments")
def receptionist_appointments():

    if "receptionist_id" not in session:
        flash("Please login as a receptionist first!", "error")
        return redirect(url_for("receptionist_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            a.appointment_id,
            p.patient_name,
            d.doctor_name,
            a.appointment_date,
            a.appointment_time,
            a.reason,
            a.status
        FROM Appointments a
        JOIN Patients p
            ON a.patient_id = p.patient_id
        JOIN Doctors d
            ON a.doctor_id = d.doctor_id
        ORDER BY a.appointment_date DESC,
                 a.appointment_time DESC
    """

    cursor.execute(query)
    appointments = cursor.fetchall()

    cursor.close()

    return render_template(
        "receptionist_appointments.html",
        appointments=appointments
    )

@app.route("/doctor-appointments")
def doctor_appointments():

    if "doctor_id" not in session:
        flash("Please login as a doctor first!", "error")
        return redirect(url_for("doctor_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            a.appointment_id,
            p.patient_name,
            p.phone_number,
            a.appointment_date,
            a.appointment_time,
            a.reason,
            a.status
        FROM Appointments a
        INNER JOIN Patients p
            ON a.patient_id = p.patient_id
        WHERE a.doctor_id = %s
        ORDER BY a.appointment_date DESC,
                 a.appointment_time DESC
    """

    cursor.execute(query, (session["doctor_id"],))
    appointments = cursor.fetchall()
    print("Logged-in Doctor ID:", session["doctor_id"])
    print("Appointments fetched:", appointments)
    print("Total appointments:", len(appointments))
    cursor.close()

    return render_template(
        "doctor_appointments.html",
        appointments=appointments
    )


@app.route("/confirm-appointment/<int:appointment_id>", methods=["POST"])
def confirm_appointment(appointment_id):

    if "doctor_id" not in session:
        flash("Please login as a doctor first!", "error")
        return redirect(url_for("doctor_login"))

    cursor = db.cursor()

    query = """
        UPDATE Appointments
        SET status = 'Confirmed'
        WHERE appointment_id = %s
        AND doctor_id = %s
        AND status = 'Pending'
    """

    cursor.execute(
        query,
        (appointment_id, session["doctor_id"])
    )

    db.commit()
    cursor.close()

    flash("Appointment confirmed successfully!", "success")

    return redirect(url_for("doctor_appointments"))


@app.route("/reject-appointment/<int:appointment_id>", methods=["POST"])
def reject_appointment(appointment_id):

    if "doctor_id" not in session:
        flash("Please login as a doctor first!", "error")
        return redirect(url_for("doctor_login"))

    cursor = db.cursor()

    query = """
        UPDATE Appointments
        SET status = 'Rejected'
        WHERE appointment_id = %s
        AND doctor_id = %s
        AND status = 'Pending'
    """

    cursor.execute(
        query,
        (appointment_id, session["doctor_id"])
    )

    db.commit()
    cursor.close()

    flash("Appointment rejected successfully!", "success")

    return redirect(url_for("doctor_appointments"))


@app.route("/doctor-dashboard")
def doctor_dashboard():

    if "doctor_id" not in session:
        flash("Please login as a doctor first!", "error")
        return redirect(url_for("doctor_login"))

    return render_template(
        "doctor_dashboard.html",
        doctor_name=session["doctor_name"]
    )

@app.route("/doctor-profile")
def doctor_profile():

    if "doctor_id" not in session:
        flash("Please login as a doctor first!", "error")
        return redirect(url_for("doctor_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            d.doctor_id,
            d.doctor_name,
            d.specialization,
            d.phone_number,
            d.email,
            dep.department_name
        FROM Doctors d
        INNER JOIN Departments dep
            ON d.department_id = dep.department_id
        WHERE d.doctor_id = %s
    """

    cursor.execute(query, (session["doctor_id"],))
    doctor = cursor.fetchone()
    cursor.close()

    return render_template(
        "doctor_profile.html",
        doctor=doctor
    )


@app.route("/patient-dashboard")
def patient_dashboard():

    if "patient_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login"))

    return render_template(
        "patient_dashboard.html",
        patient_name=session["patient_name"]
    )



@app.route("/appointments", methods=["GET", "POST"])
def book_appointment():

    if "patient_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login"))

    cursor = db.cursor(dictionary=True)

    if request.method == "POST":

        department_id = request.form["department_id"]
        doctor_id = request.form["doctor_id"]
        appointment_date = request.form["appointment_date"]
        appointment_time = request.form["appointment_time"]
        reason = request.form.get("reason") or None

        # Check appointment date
        selected_date = date.fromisoformat(appointment_date)

        if selected_date < date.today():
            flash("Please select a valid future date!", "error")
            cursor.close()
            return redirect(url_for("book_appointment"))

        # Verify that the selected doctor belongs to the department
        cursor.execute(
            """
            SELECT doctor_id
            FROM Doctors
            WHERE doctor_id = %s AND department_id = %s
            """,
            (doctor_id, department_id)
        )

        doctor = cursor.fetchone()

        if doctor is None:
            flash("Invalid doctor selection!", "error")
            cursor.close()
            return redirect(url_for("book_appointment"))

        # Save appointment
        query = """
            INSERT INTO Appointments
            (patient_id, doctor_id, appointment_date,
             appointment_time, reason)
            VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            session["patient_id"],
            doctor_id,
            appointment_date,
            appointment_time,
            reason
        )

        cursor.execute(query, values)
        db.commit()
        cursor.close()

        flash("Appointment booked successfully!", "success")
        return redirect(url_for("patient_dashboard"))
    query = """
        SELECT department_id, department_name
        FROM Departments
        ORDER BY department_name
    """

    cursor.execute(query)
    departments = cursor.fetchall()
    cursor.close()

    return render_template(
        "book_appointment.html",
        departments=departments
    )


@app.route("/receptionist-book-appointment", methods=["GET", "POST"])
def receptionist_book_appointment():

    if "receptionist_id" not in session:
        flash("Please login as a receptionist first!", "error")
        return redirect(url_for("receptionist_login"))

    cursor = db.cursor(dictionary=True)

    if request.method == "POST":

        patient_id = request.form["patient_id"]
        department_id = request.form["department_id"]
        doctor_id = request.form["doctor_id"]
        appointment_date = request.form["appointment_date"]
        appointment_time = request.form["appointment_time"]
        reason = request.form.get("reason") or None

        selected_date = date.fromisoformat(appointment_date)

        if selected_date < date.today():
            flash("Please select a valid future date!", "error")
            cursor.close()
            return redirect(url_for("receptionist_book_appointment"))

        cursor.execute(
            """
            SELECT patient_id
            FROM Patients
            WHERE patient_id = %s
            """,
            (patient_id,)
        )

        patient = cursor.fetchone()

        cursor.execute(
            """
            SELECT doctor_id
            FROM Doctors
            WHERE doctor_id = %s AND department_id = %s
            """,
            (doctor_id, department_id)
        )

        doctor = cursor.fetchone()

        if not patient or not doctor:
            flash("Invalid patient or doctor selection!", "error")
            cursor.close()
            return redirect(url_for("receptionist_book_appointment"))

        query = """
            INSERT INTO Appointments
            (patient_id, doctor_id, appointment_date,
             appointment_time, reason)
            VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            patient_id,
            doctor_id,
            appointment_date,
            appointment_time,
            reason
        )

        cursor.execute(query, values)
        db.commit()
        cursor.close()

        flash("Appointment booked successfully!", "success")
        return redirect(url_for("receptionist_appointments"))

    cursor.execute(
        """
        SELECT patient_id, patient_name
        FROM Patients
        ORDER BY patient_name
        """
    )
    patients = cursor.fetchall()

    cursor.execute(
        """
        SELECT department_id, department_name
        FROM Departments
        ORDER BY department_name
        """
    )
    departments = cursor.fetchall()

    cursor.close()

    return render_template(
        "receptionist_book_appointment.html",
        patients=patients,
        departments=departments
    )


@app.route("/receptionist-medical-records")
def receptionist_medical_records():

    if "receptionist_id" not in session:
        flash("Please login as a receptionist first!", "error")
        return redirect(url_for("receptionist_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            mr.record_id,
            p.patient_name,
            mr.record_date,
            mr.diagnosis
        FROM MedicalRecords mr
        JOIN Patients p
            ON mr.patient_id = p.patient_id
        ORDER BY mr.record_date DESC
    """

    cursor.execute(query)
    records = cursor.fetchall()

    cursor.close()

    return render_template(
        "receptionist_medical_records.html",
        records=records
    )

@app.route("/receptionist-doctors")
def receptionist_doctors():

    if "receptionist_id" not in session:
        flash("Please login as a receptionist first!", "error")
        return redirect(url_for("receptionist_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            d.doctor_id,
            d.doctor_name,
            d.specialization,
            d.phone_number,
            d.email,
            dep.department_name
        FROM Doctors d
        JOIN Departments dep
            ON d.department_id = dep.department_id
        ORDER BY d.doctor_name
    """

    cursor.execute(query)
    doctors = cursor.fetchall()

    cursor.close()

    return render_template(
        "receptionist_doctors.html",
        doctors=doctors
    )

@app.route("/receptionist-departments")
def receptionist_departments():

    if "receptionist_id" not in session:
        flash("Please login as a receptionist first!", "error")
        return redirect(url_for("receptionist_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            department_id,
            department_name,
            description
        FROM Departments
        ORDER BY department_name
    """

    cursor.execute(query)
    departments = cursor.fetchall()
    cursor.close()

    return render_template(
        "receptionist_departments.html",
        departments=departments
    )

@app.route("/receptionist-profile")
def receptionist_profile():

    if "receptionist_id" not in session:
        flash("Please login as a receptionist first!", "error")
        return redirect(url_for("receptionist_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            receptionist_id,
            receptionist_name,
            date_of_birth,
            gender,
            phone_number,
            email,
            address,
            joining_date,
            shift,
            employment_status
        FROM Receptionists
        WHERE receptionist_id = %s
    """

    cursor.execute(query, (session["receptionist_id"],))
    receptionist = cursor.fetchone()
    cursor.close()

    if not receptionist:
        flash("Receptionist profile not found!", "error")
        return redirect(url_for("receptionist_dashboard"))

    return render_template(
        "receptionist_profile.html",
        receptionist=receptionist
    )

@app.route("/edit-receptionist-profile", methods=["GET", "POST"])
def edit_receptionist_profile():

    if "receptionist_id" not in session:
        flash("Please login as a receptionist first!", "error")
        return redirect(url_for("receptionist_login"))

    cursor = db.cursor(dictionary=True)

    if request.method == "POST":

        receptionist_name = request.form["receptionist_name"]
        date_of_birth = request.form["date_of_birth"] or None
        gender = request.form["gender"]
        phone_number = request.form["phone_number"]
        email = request.form["email"]
        address = request.form["address"]

        query = """
            UPDATE Receptionists
            SET receptionist_name = %s,
                date_of_birth = %s,
                gender = %s,
                phone_number = %s,
                email = %s,
                address = %s
            WHERE receptionist_id = %s
        """

        values = (
            receptionist_name,
            date_of_birth,
            gender,
            phone_number,
            email,
            address,
            session["receptionist_id"]
        )

        try:
            cursor.execute(query, values)
            db.commit()

            session["receptionist_name"] = receptionist_name

            flash("Profile updated successfully!", "success")

        except mysql.connector.IntegrityError:
            db.rollback()
            flash("Phone number or email already exists!", "error")

        finally:
            cursor.close()

        return redirect(url_for("edit_receptionist_profile"))

    cursor.execute(
        """
        SELECT *
        FROM Receptionists
        WHERE receptionist_id = %s
        """,
        (session["receptionist_id"],)
    )

    receptionist = cursor.fetchone()
    cursor.close()

    return render_template(
        "edit_receptionist_profile.html",
        receptionist=receptionist
    )
@app.route("/get-doctors/<int:department_id>")
def get_doctors(department_id):

    if "patient_id" not in session and "receptionist_id" not in session:
        return jsonify([]), 401

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT doctor_id, doctor_name, specialization
        FROM Doctors
        WHERE department_id = %s
        ORDER BY doctor_name
    """

    cursor.execute(query, (department_id,))
    doctors = cursor.fetchall()
    cursor.close()

    return jsonify(doctors)


@app.route("/my-profile")
def my_profile():

    if "patient_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT patient_id, patient_name, date_of_birth,
               gender, phone_number, email, address
        FROM Patients
        WHERE patient_id = %s
    """

    cursor.execute(query, (session["patient_id"],))
    patient = cursor.fetchone()
    cursor.close()

    if patient is None:
        session.clear()
        flash("Patient record not found. Please login again!", "error")
        return redirect(url_for("login"))

    return render_template(
        "my_profile.html",
        patient=patient
    )

@app.route("/medical-records")
def medical_records():

    if "patient_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            m.record_id,
            d.doctor_name,
            m.record_date,
            m.diagnosis,
            m.prescription,
            m.notes
        FROM MedicalRecords m
        INNER JOIN Doctors d
            ON m.doctor_id = d.doctor_id
        WHERE m.patient_id = %s
        ORDER BY m.record_date DESC
    """

    cursor.execute(query, (session["patient_id"],))
    records = cursor.fetchall()
    cursor.close()

    return render_template(
        "medical_records.html",
        records=records
    )

@app.route("/my-appointments")
def my_appointments():

    if "patient_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            a.appointment_id,
            d.doctor_name,
            dep.department_name,
            a.appointment_date,
            a.appointment_time,
            a.reason,
            a.status
        FROM Appointments a
        INNER JOIN Doctors d
            ON a.doctor_id = d.doctor_id
        INNER JOIN Departments dep
            ON d.department_id = dep.department_id
        WHERE a.patient_id = %s
        ORDER BY a.appointment_date DESC,
                 a.appointment_time DESC
    """

    cursor.execute(query, (session["patient_id"],))
    appointments = cursor.fetchall()
    cursor.close()

    return render_template(
        "my_appointments.html",
        appointments=appointments
    )


@app.route("/cancel-appointment/<int:appointment_id>", methods=["POST"])
def cancel_appointment(appointment_id):

    if "patient_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login"))

    cursor = db.cursor()

    query = """
        UPDATE Appointments
        SET status = 'Cancelled'
        WHERE appointment_id = %s
        AND patient_id = %s
        AND status IN ('Pending', 'Confirmed')
    """

    cursor.execute(
        query,
        (appointment_id, session["patient_id"])
    )

    db.commit()

    if cursor.rowcount > 0:
        flash("Appointment cancelled successfully!", "success")
    else:
        flash("Unable to cancel this appointment!", "error")

    cursor.close()

    return redirect(url_for("my_appointments"))


@app.route("/doctor-patients")
def doctor_patients():

    if "doctor_id" not in session:
        flash("Please login as a doctor first!", "error")
        return redirect(url_for("doctor_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT DISTINCT
            p.patient_id,
            p.patient_name,
            p.phone_number
        FROM Patients p
        INNER JOIN Appointments a
            ON p.patient_id = a.patient_id
        WHERE a.doctor_id = %s
        ORDER BY p.patient_name
    """

    cursor.execute(query, (session["doctor_id"],))
    patients = cursor.fetchall()
    cursor.close()

    return render_template(
        "doctor_patients.html",
        patients=patients
    )


@app.route("/doctor-patient-records/<int:patient_id>")
def doctor_patient_records(patient_id):

    if "doctor_id" not in session:
        flash("Please login as a doctor first!", "error")
        return redirect(url_for("doctor_login"))

    cursor = db.cursor(dictionary=True)

    # Verify that this patient has an appointment with this doctor
    cursor.execute(
        """
        SELECT patient_id, patient_name
        FROM Patients
        WHERE patient_id = %s
        AND EXISTS (
            SELECT 1
            FROM Appointments
            WHERE Appointments.patient_id = Patients.patient_id
            AND Appointments.doctor_id = %s
        )
        """,
        (patient_id, session["doctor_id"])
    )

    patient = cursor.fetchone()

    if not patient:
        cursor.close()
        flash("Patient not found or not assigned to you!", "error")
        return redirect(url_for("doctor_patients"))

    # Fetch the patient's medical records
    cursor.execute(
        """
        SELECT
            record_id,
            record_date,
            diagnosis,
            prescription,
            notes
        FROM MedicalRecords
        WHERE patient_id = %s
        AND doctor_id = %s
        ORDER BY record_date DESC
        """,
        (patient_id, session["doctor_id"])
    )

    records = cursor.fetchall()
    cursor.close()

    return render_template(
        "doctor_patient_records.html",
        patient=patient,
        records=records
    )


@app.route("/add-medical-record/<int:patient_id>", methods=["GET", "POST"])
def add_medical_record(patient_id):

    if "doctor_id" not in session:
        flash("Please login as a doctor first!", "error")
        return redirect(url_for("doctor_login"))

    cursor = db.cursor(dictionary=True)

    # Verify patient assignment
    cursor.execute(
        """
        SELECT patient_id, patient_name
        FROM Patients
        WHERE patient_id = %s
        AND EXISTS (
            SELECT 1
            FROM Appointments
            WHERE Appointments.patient_id = Patients.patient_id
            AND Appointments.doctor_id = %s
        )
        """,
        (patient_id, session["doctor_id"])
    )

    patient = cursor.fetchone()

    if not patient:
        cursor.close()
        flash("Patient not found or not assigned to you!", "error")
        return redirect(url_for("doctor_patients"))

    if request.method == "POST":

        record_date = request.form["record_date"]
        diagnosis = request.form["diagnosis"]
        prescription = request.form["prescription"]
        notes = request.form["notes"]

        cursor.execute(
            """
            INSERT INTO MedicalRecords
            (patient_id, doctor_id, record_date, diagnosis, prescription, notes)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                patient_id,
                session["doctor_id"],
                record_date,
                diagnosis,
                prescription,
                notes
            )
        )

        db.commit()
        cursor.close()

        flash("Medical record added successfully!", "success")

        return redirect(
            url_for(
                "doctor_patient_records",
                patient_id=patient_id
            )
        )

    cursor.close()

    return render_template(
        "add_medical_record.html",
        patient=patient
    )


@app.route("/edit-medical-record/<int:record_id>", methods=["GET", "POST"])
def edit_medical_record(record_id):

    if "doctor_id" not in session:
        flash("Please login as a doctor first!", "error")
        return redirect(url_for("doctor_login"))

    cursor = db.cursor(dictionary=True)

    # Verify that this record belongs to the logged-in doctor
    # and that the patient has an appointment with the doctor.
    query = """
        SELECT
            m.record_id,
            m.patient_id,
            m.record_date,
            m.diagnosis,
            m.prescription,
            m.notes,
            p.patient_name
        FROM MedicalRecords m
        INNER JOIN Patients p
            ON m.patient_id = p.patient_id
        WHERE m.record_id = %s
        AND m.doctor_id = %s
        AND EXISTS (
            SELECT 1
            FROM Appointments a
            WHERE a.patient_id = m.patient_id
            AND a.doctor_id = %s
        )
    """

    cursor.execute(
        query,
        (record_id, session["doctor_id"], session["doctor_id"])
    )

    record = cursor.fetchone()

    if not record:
        cursor.close()
        flash("Medical record not found or access denied!", "error")
        return redirect(url_for("doctor_patients"))

    if request.method == "POST":

        record_date = request.form["record_date"]
        diagnosis = request.form["diagnosis"]
        prescription = request.form["prescription"]
        notes = request.form["notes"]

        update_query = """
            UPDATE MedicalRecords
            SET record_date = %s,
                diagnosis = %s,
                prescription = %s,
                notes = %s
            WHERE record_id = %s
            AND doctor_id = %s
        """

        cursor.execute(
            update_query,
            (
                record_date,
                diagnosis,
                prescription,
                notes,
                record_id,
                session["doctor_id"]
            )
        )

        db.commit()
        patient_id = record["patient_id"]
        cursor.close()

        flash("Medical record updated successfully!", "success")

        return redirect(
            url_for(
                "doctor_patient_records",
                patient_id=patient_id
            )
        )

    cursor.close()

    return render_template(
        "edit_medical_record.html",
        record=record
    )


@app.route("/delete-medical-record/<int:record_id>", methods=["POST"])
def delete_medical_record(record_id):

    if "doctor_id" not in session:
        flash("Please login as a doctor first!", "error")
        return redirect(url_for("doctor_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT patient_id
        FROM MedicalRecords
        WHERE record_id = %s
        AND doctor_id = %s
        AND EXISTS (
            SELECT 1
            FROM Appointments
            WHERE Appointments.patient_id = MedicalRecords.patient_id
            AND Appointments.doctor_id = %s
        )
    """

    cursor.execute(query, (
        record_id,
        session["doctor_id"],
        session["doctor_id"]
    ))

    record = cursor.fetchone()

    if not record:
        cursor.close()
        flash("Medical record not found or access denied!", "error")
        return redirect(url_for("doctor_dashboard"))

    patient_id = record["patient_id"]

    delete_query = """
        DELETE FROM MedicalRecords
        WHERE record_id = %s
        AND doctor_id = %s
    """

    cursor.execute(delete_query, (
        record_id,
        session["doctor_id"]
    ))

    db.commit()
    cursor.close()

    flash("Medical record deleted successfully!", "success")

    return redirect(
        url_for("doctor_patient_records", patient_id=patient_id)
    )


@app.route("/logout")
def logout():

    session.clear()

    flash("You have been logged out successfully!", "success")

    return redirect(url_for("login"))




@app.route("/change-receptionist-password", methods=["GET", "POST"])
def change_receptionist_password():

    if "receptionist_id" not in session:
        flash("Please login as a receptionist first!", "error")
        return redirect(url_for("receptionist_login"))

    if request.method == "POST":

        current_password = request.form["current_password"]
        new_password = request.form["new_password"]
        confirm_password = request.form["confirm_password"]

        cursor = db.cursor(dictionary=True)

        cursor.execute(
            "SELECT password_hash FROM Receptionists WHERE receptionist_id = %s",
            (session["receptionist_id"],)
        )

        receptionist = cursor.fetchone()

        if not receptionist or not check_password_hash(
            receptionist["password_hash"], current_password
        ):
            cursor.close()
            flash("Current password is incorrect!", "error")
            return redirect(url_for("change_receptionist_password"))

        if new_password != confirm_password:
            cursor.close()
            flash("New passwords do not match!", "error")
            return redirect(url_for("change_receptionist_password"))

        if len(new_password) < 8:
            cursor.close()
            flash("New password must contain at least 8 characters!", "error")
            return redirect(url_for("change_receptionist_password"))

        new_password_hash = generate_password_hash(new_password)

        cursor.execute(
            "UPDATE Receptionists SET password_hash = %s WHERE receptionist_id = %s",
            (new_password_hash, session["receptionist_id"])
        )

        db.commit()
        cursor.close()

        flash("Password changed successfully!", "success")
        return redirect(url_for("receptionist_profile"))

    return render_template("change_receptionist_password.html")


@app.route("/admin-appointments")
def admin_appointments():

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    status_filter = request.args.get("status", "All")

    allowed_statuses = [
        "All",
        "Pending",
        "Confirmed",
        "Rejected",
        "Cancelled"
    ]

    if status_filter not in allowed_statuses:
        status_filter = "All"

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            a.appointment_id,
            p.patient_name,
            doc.doctor_name,
            a.appointment_date,
            a.appointment_time,
            a.reason,
            a.status
        FROM Appointments a
        JOIN Patients p
            ON a.patient_id = p.patient_id
        JOIN Doctors doc
            ON a.doctor_id = doc.doctor_id
    """

    if status_filter != "All":
        query += " WHERE a.status = %s"

        query += """
            ORDER BY a.appointment_date DESC,
                     a.appointment_time DESC
        """

        cursor.execute(query, (status_filter,))

    else:
        query += """
            ORDER BY a.appointment_date DESC,
                     a.appointment_time DESC
        """

        cursor.execute(query)

        appointments = cursor.fetchall()

            # Get appointment summary counts
        summary_query = """
                SELECT
             COUNT(*) AS total,
            COALESCE(SUM(status = 'Pending'), 0) AS pending,
            COALESCE(SUM(status = 'Confirmed'), 0) AS confirmed,
            COALESCE(SUM(status = 'Rejected'), 0) AS rejected,
            COALESCE(SUM(status = 'Cancelled'), 0) AS cancelled
            FROM Appointments
            """

        cursor.execute(summary_query)
        summary = cursor.fetchone()

        cursor.close()

        return render_template(
            "admin_appointments.html",
            appointments=appointments,
            status_filter=status_filter,
            summary=summary
    )

@app.route("/admin-cancel-appointment/<int:appointment_id>", methods=["POST"])
def admin_cancel_appointment(appointment_id):

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    cursor = db.cursor()

    query = """
        UPDATE Appointments
        SET status = 'Cancelled'
        WHERE appointment_id = %s
        AND status IN ('Pending', 'Confirmed')
    """

    cursor.execute(query, (appointment_id,))

    if cursor.rowcount > 0:
        db.commit()
        flash("Appointment cancelled successfully!", "success")
    else:
        db.rollback()
        flash(
            "Appointment cannot be cancelled. It may already be rejected or cancelled.",
            "error"
        )

    cursor.close()

    return redirect(url_for("admin_appointments"))

@app.route("/admin-appointment-details/<int:appointment_id>")
def admin_appointment_details(appointment_id):

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            a.appointment_id,
            p.patient_name,
            p.phone_number,
            p.email,
            doc.doctor_name,
            d.department_name,
            a.appointment_date,
            a.appointment_time,
            a.reason,
            a.status
        FROM Appointments a
        JOIN Patients p
            ON a.patient_id = p.patient_id
        JOIN Doctors doc
            ON a.doctor_id = doc.doctor_id
        JOIN Departments d
            ON doc.department_id = d.department_id
        WHERE a.appointment_id = %s
    """

    cursor.execute(query, (appointment_id,))
    appointment = cursor.fetchone()

    cursor.close()

    if not appointment:
        flash("Appointment not found!", "error")
        return redirect(url_for("admin_appointments"))

    return render_template(
        "admin_appointment_details.html",
        appointment=appointment
    )


@app.route("/admin-medical-records")
def admin_medical_records():

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            mr.record_id,
            p.patient_name,
            doc.doctor_name,
            mr.record_date,
            mr.diagnosis,
            mr.prescription,
            mr.notes
        FROM MedicalRecords mr
        JOIN Patients p
            ON mr.patient_id = p.patient_id
        JOIN Doctors doc
            ON mr.doctor_id = doc.doctor_id
        ORDER BY mr.record_date DESC
    """

    cursor.execute(query)
    records = cursor.fetchall()

    cursor.close()

    return render_template(
        "admin_medical_records.html",
        records=records
    )


@app.route("/admin-medical-record-details/<int:record_id>")
def admin_medical_record_details(record_id):

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT
            mr.record_id,
            p.patient_name,
            p.phone_number,
            p.email,
            doc.doctor_name,
            mr.record_date,
            mr.diagnosis,
            mr.prescription,
            mr.notes,
            mr.created_at
        FROM MedicalRecords mr
        JOIN Patients p
            ON mr.patient_id = p.patient_id
        JOIN Doctors doc
            ON mr.doctor_id = doc.doctor_id
        WHERE mr.record_id = %s
    """

    cursor.execute(query, (record_id,))
    record = cursor.fetchone()

    cursor.close()

    if not record:
        flash("Medical record not found!", "error")
        return redirect(url_for("admin_medical_records"))

    return render_template(
        "admin_medical_record_details.html",
        record=record
    )

@app.route("/admin-profile")
def admin_profile():

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    cursor = db.cursor(dictionary=True)

    query = """
        SELECT admin_id, admin_name, phone_number, email, created_at
        FROM admins
        WHERE admin_id = %s
    """

    cursor.execute(query, (session["admin_id"],))
    admin = cursor.fetchone()

    cursor.close()

    if not admin:
        flash("Admin details not found!", "error")
        return redirect(url_for("admin_login"))

    return render_template("admin_profile.html", admin=admin)


@app.route("/admin-edit-profile", methods=["GET", "POST"])
def admin_edit_profile():

    if "admin_id" not in session:
        flash("Please login as an admin first!", "error")
        return redirect(url_for("admin_login"))

    cursor = db.cursor(dictionary=True)

    if request.method == "POST":

        admin_name = request.form["admin_name"].strip()
        phone_number = request.form["phone_number"].strip()
        email = request.form["email"].strip()

        cursor.execute("""
            SELECT admin_id
            FROM admins
            WHERE (phone_number = %s OR email = %s)
            AND admin_id != %s
        """, (phone_number, email, session["admin_id"]))

        existing_admin = cursor.fetchone()

        if existing_admin:
            cursor.close()
            flash("Phone number or email already exists!", "error")
            return redirect(url_for("admin_edit_profile"))

        cursor.execute("""
            UPDATE admins
            SET admin_name = %s,
                phone_number = %s,
                email = %s
            WHERE admin_id = %s
        """, (admin_name, phone_number, email, session["admin_id"]))

        db.commit()
        cursor.close()

        flash("Profile updated successfully!", "success")
        return redirect(url_for("admin_profile"))

    cursor.execute("""
        SELECT admin_name, phone_number, email
        FROM admins
        WHERE admin_id = %s
    """, (session["admin_id"],))

    admin = cursor.fetchone()
    cursor.close()

    if not admin:
        flash("Admin details not found!", "error")
        return redirect(url_for("admin_login"))

    return render_template("admin_edit_profile.html", admin=admin)

if __name__ == "__main__":
    app.run(debug=True)