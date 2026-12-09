from flask import Flask ,render_template, request, redirect,url_for, session , jsonify
import bcrypt
import mysql.connector
try:
    import local_config as config
except ImportError:
    import local_config_example as config

app = Flask(__name__)

app.secret_key = config.SECRET_KEY

def get_connection():
    return mysql.connector.connect(
        host=config.DB_HOST,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        database=config.DB_NAME
    )
                              


@app.route('/')
def home():
    return render_template('home.html')

@app.route('/loginpage')
def loginpage():
    return render_template('login.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/Signup',methods=['POST'])
def signup():

    name = request.form["Name"]
    email = request.form["Email"]
    password = request.form["Password"]
    confirmPassword = request.form["ConfirmPassword"]
    secretKey = request.form["SecretKey"]

    connection = get_connection()
    cursor = connection.cursor()

    if (password != confirmPassword):

            return render_template(
         "register.html",
         message="Passwords do not match"
         )
    
    check_admin_query = "SELECT Email FROM admin WHERE Email = %s"
    cursor.execute(check_admin_query, (email,))
    user_result = cursor.fetchone()

    if user_result is not None:
         return render_template(
         "register.html",
         message="Email already exists"
         )

    check_key_query = " SELECT * FROM adminkeys WHERE SecretKey = %s AND Status = 'Unused' "

    cursor.execute(check_key_query, (secretKey,))

    key_result = cursor.fetchone()

    if (key_result is None):
        
         return render_template(
        "register.html",
        message="Invalid or Used Secret Key"
        )


    password_bytes = password.encode()
    salt = bcrypt.gensalt()

    hash_password = bcrypt.hashpw(password_bytes , salt)

    sql = """ INSERT INTO admin (Name, Email, Password)
        VALUES(%s,%s,%s) """
    
    values = (name , email , hash_password.decode())

    update_key_query = " UPDATE adminkeys SET Status = 'Used' WHERE SecretKey = %s "

    cursor.execute(
                    "INSERT INTO Login(Name,Email,Password,Role) VALUES(%s,%s,%s,%s)",
        (name,email, hash_password, "admin")
        )

    cursor.execute(sql,values)
    cursor.execute(update_key_query, (secretKey,))
    connection.commit()

    cursor.close()
    connection.close()

    return render_template(
            'register.html',
             message="Registration Successful"
            )


@app.route('/Login', methods=['POST'])
def login():


    email = request.form["Email"]
    password = request.form["Password"]
  

    connection = get_connection()
    cursor = connection.cursor()

    query = "SELECT Name, Password,Role FROM Login WHERE Email = %s"

    cursor.execute(query, (email,))
    result = cursor.fetchone()

    if (result is None):

            return render_template(
            "login.html",
            message="Account does not exist"
            )

    name = result[0]
    storedpw = result[1]
    role = result[2]

    if (bcrypt.checkpw(password.encode(), storedpw.encode())==False):
            return render_template(
            "login.html",
            message="Invalid Password"
            )

    cursor.close()
    connection.close() 

    session["Name"] = name
    session["Role"] = role
    session["Email"] = email

    return redirect(url_for("dashboard"))


@app.route("/dashboardPage")
def dashboardPage():


    if (session["Role"] == "admin"):

             return render_template(
                                     "adminDashboard.html",
                                     name=session["Name"],
                                    role=session["Role"]
            )

    else:

        return render_template(
                                  "employeeDashboard.html",
                                  name=session["Name"],
                         role=session["Role"]
            )
    
@app.route('/dashboard')
def dashboard():
     return render_template( "dashboard.html",
                                     name=session["Name"],
                                     role=session["Role"]
                                  )


@app.route("/addEmployeePage")
def addEmployeePage():

    return render_template("addEmployee.html")


@app.route("/addEmployee", methods=["POST"])
def addEmployee():

    employeeID = request.form["EmployeeID"]
    name = request.form["Name"]
    email = request.form["Email"]
    gender = request.form["Gender"]
    maritalStatus = request.form["MaritalStatus"]
    department = request.form["Department"]
    dob = request.form["DOB"]
    salary = request.form["Salary"]
    joiningYear = request.form["JoiningYear"]
    password = request.form["Password"]

    connection = get_connection()
    cursor = connection.cursor()

    password_bytes = password.encode()
    salt = bcrypt.gensalt()

    hash_password = bcrypt.hashpw(password_bytes, salt)

    check_id_query = "SELECT * FROM employee WHERE EmployeeID = %s"

    cursor.execute(check_id_query, (employeeID,))

    id_result = cursor.fetchone()

    if (id_result is not None):

            return jsonify({
            "success": False,
            "message": "EmpId already exists"
            })

    check_email_query = "SELECT * FROM employee WHERE Email = %s"

    cursor.execute(check_email_query, (email,))

    email_result = cursor.fetchone()

    if (email_result is not None):

        return jsonify({
         "success": False,
        "message": "Email already exists"
            })

    sql = """
    INSERT INTO employee
    (EmployeeID, Name, Email, Password, Gender,
     MaritalStatus, Department, DOB, Salary, JoiningYear)

    VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """

    values = (
        employeeID,name,email,hash_password.decode(),gender,
        maritalStatus,department,dob,salary,joiningYear
    )
    cursor.execute(
    "INSERT INTO Login(Name,Email,Password,Role) VALUES(%s,%s,%s,%s)",
    (name,email, hash_password.decode(), "Employee")
    )
    cursor.execute(sql, values)

    connection.commit()
    cursor.close()
    connection.close()

    return jsonify({
    "success": True,
    "message": "Employee Added Successfully"
    })



@app.route("/viewEmployeePage")
def viewEmployeePage():

    return render_template("viewEmployee.html")

@app.route("/viewEmployee")
def viewEmployee():

    connection = get_connection()
    dictCursor = connection.cursor(dictionary=True)

    dictCursor.execute("SELECT * FROM employee")

    employees = dictCursor.fetchall()
    dictCursor.close()   
    connection.close()

    return jsonify(employees)

@app.route("/updateEmployeePage")
def updateEmployeePage():

    return render_template("updateEmployee.html")

@app.route("/getEmployee/<employeeID>")
def getEmployee(employeeID):

    connection = get_connection()
    cursor = connection.cursor()

    query = "SELECT * FROM employee WHERE EmployeeID = %s"

    cursor = connection.cursor(dictionary=True)

    cursor.execute(query, (employeeID,))

    employee = cursor.fetchone()

    if employee:

        return jsonify({
            "success": True,
            "employee": employee
        })
    cursor.close()
    connection.close()
    return jsonify({
        "success": False,
        "message": "Employee not found"
    })

@app.route("/updateEmployee", methods=["POST"])
def updateEmployee():

    employeeID = request.form["EmployeeID"]
    name = request.form["Name"]
    email = request.form["Email"]
    gender = request.form["Gender"]
    maritalStatus = request.form["MaritalStatus"]
    department = request.form["Department"]
    dob = request.form["DOB"]
    salary = request.form["Salary"]
    joiningYear = request.form["JoiningYear"]

    connection = get_connection()
    cursor = connection.cursor()

    query = """
    UPDATE employee SET Name = %s,Email = %s,Gender = %s,
    MaritalStatus = %s,Department = %s,
    DOB = %s,Salary = %s,JoiningYear = %s
    WHERE EmployeeID = %s
    """
    cursor = connection.cursor()

    cursor.execute(query, (
    name,email,gender,
    maritalStatus,department,
    dob,salary,joiningYear,
    employeeID
    ))
    connection.commit()
    cursor.close()
    connection.close()

    return jsonify({
    "success": True,
    "message": "Employee updated successfully"
    })

@app.route("/deleteEmployee", methods=["POST"])
def deleteEmployee():

    employeeID = request.form["EmployeeID"]

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT Email FROM employee WHERE EmployeeID = %s",
        (employeeID,)
    )

    employee = cursor.fetchone()

    if not employee:
        cursor.close()
        connection.close()

        return jsonify({
            "success": False,
            "message": "Employee not found"
        })

    email = employee["Email"]

    cursor.execute(
        "DELETE FROM employee WHERE EmployeeID = %s",
        (employeeID,)
    )

    cursor.execute(
        "DELETE FROM login WHERE Email = %s",
        (email,)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return jsonify({
        "success": True,
        "message": "Employee deleted successfully"
    })

@app.route("/filterEmployeePage")
def filterEmployeePage():

    return render_template("filterEmployee.html")

@app.route("/filterEmployee", methods=["POST"])
def filterEmployee():

    filterType = request.form["filterType"]
    filterValue = request.form["filterValue"]
    connection = get_connection()
    cursor = connection.cursor()

    query = f"""
    SELECT *
    FROM employee
    WHERE {filterType} = %s
    """

    cursor = connection.cursor(dictionary=True)

    cursor.execute(query, (filterValue,))

    employees = cursor.fetchall()

    if (not employees):

        return jsonify({
            "success": False,
            "message": "No Employee Found"
        })

    cursor.close()
    connection.close()

    return jsonify({
        "success": True,
        "employees": employees
    })

@app.route("/profilePage")
def profilePage():

    return render_template("profile.html")

@app.route("/getProfile")
def getProfile():

    email = session["Email"]
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            EmployeeID,
            Name,
            Email,
            Department,
            Gender,
            MaritalStatus,
            DOB,
            JoiningYear,
            Salary
        FROM Employee
        WHERE Email = %s
    """, (email,))

    employee = cursor.fetchone()

    cursor.close()

    if employee:

            return jsonify({
                            "success": True,
                            "employee": employee
                            })

    return jsonify({
    "success": False,
    "message": "Profile not found"
    })





@app.route("/changePasswordPage")
def changePasswordPage():

    return render_template("changePassword.html")

@app.route("/changePassword", methods=["POST"])
def changePassword():

    currentPassword = request.form["currentPassword"]
    newPassword = request.form["newPassword"]
    confirmPassword = request.form["confirmPassword"]

    connection = get_connection()
    cursor = connection.cursor()

    if (newPassword != confirmPassword):

        return jsonify({
        "success": False,
        "message": "Passwords do not match"
        })

    role = session["Role"]
    email = session["Email"]


    query = "SELECT Password FROM Login WHERE Email = %s"

    cursor.execute(query, (email,))

    result = cursor.fetchone()

    if (result is None):
             return jsonify({
            "success": False,
            "message": "User not found"
            })

    if (bcrypt.checkpw(currentPassword.encode(), result[0].encode()) == False):

            return jsonify({
            "success": False,
         "message": "Current Password is Incorrect"
         })

    hashedPassword = bcrypt.hashpw(newPassword.encode(),bcrypt.gensalt()).decode()


    query = "UPDATE Login SET Password = %s WHERE Email = %s"

    cursor.execute(query, (hashedPassword, email))


    if (role == "admin"):

            query = "UPDATE Admin SET Password = %s WHERE Email = %s"

    else:

            query = "UPDATE Employee SET Password = %s WHERE Email = %s"

    cursor.execute(query, (hashedPassword, email))

    connection.commit()

    return jsonify({
    "success": True,
    "message": "Password Changed Successfully"
    })

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))

app.run(debug=True)

