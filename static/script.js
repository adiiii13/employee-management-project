const dashboardBtn = document.getElementById("dashboardBtn");
const addEmployeeBtn = document.getElementById("addEmployeeBtn");
const employeeBtn = document.getElementById("employeeBtn");
const updateBtn = document.getElementById("updateBtn");
const changePasswordBtn = document.getElementById("changePasswordBtn");
const filterBtn = document.getElementById("filterBtn");
const logoutBtn = document.getElementById("logoutBtn");
const profileBtn = document.getElementById("profileBtn");


function initializeDashboard() {

    const quotes = [
        "Success is the sum of small efforts repeated every day.",
        "The future depends on what you do today.",
        "Discipline is choosing between what you want now and what you want most.",
        "Hard work beats talent when talent doesn't work hard.",
        "Every accomplishment starts with the decision to try."
    ];

    document.getElementById("quote").innerHTML =
        quotes[Math.floor(Math.random() * quotes.length)];

    function updateDateTime() {

        const now = new Date();

        document.getElementById("currentDate").innerHTML =
            now.toLocaleDateString("en-GB", {
                weekday: "long",
                day: "numeric",
                month: "long",
                year: "numeric"
            });

        document.getElementById("currentTime").innerHTML =
            now.toLocaleTimeString();
    }

    updateDateTime();

    setInterval(updateDateTime, 1000);
}

const content = document.getElementById("content");

const loadPage = async (url) => {

    const response = await fetch(url);

    const html = await response.text();

    content.innerHTML = html;


};



const loadEmployees = async () => {

    const employeeTableBody = document.getElementById("employeeTableBody");
    
    const response = await fetch("/viewEmployee");

    const employees = await response.json();

    employeeTableBody.innerHTML = "";

    employees.forEach(employee => {

        const row = `
    <tr>

    <td>${employee.EmployeeID}</td>
    <td>${employee.Name}</td>
    <td>${employee.Email}</td>
    <td>${employee.Gender}</td>
    <td>${new Date().getFullYear() - employee.JoiningYear} Years</td>
    <td>${employee.MaritalStatus}</td>
    <td>${employee.Department}</td>
    <td>${employee.DOB}</td>
    <td>${employee.Salary}</td>
    <td>${employee.JoiningYear}</td>

    </tr>  `;

        employeeTableBody.innerHTML += row;

    });

};

if (dashboardBtn) {

    dashboardBtn.addEventListener("click", async () => {


        await loadPage("/dashboardPage");
        initializeDashboard();



    

    });

}



if (addEmployeeBtn) {

    addEmployeeBtn.addEventListener("click", async () => {

        await loadPage("/addEmployeePage");

        const form = document.getElementById("addEmployeeForm");

        form.addEventListener("submit", async (event) => {

            event.preventDefault();

            const formData = new FormData(form);

            const response = await fetch("/addEmployee", {
                method: "POST",
                body: formData
            });

            const data = await response.json();

            alert(data.message);

            if (data.success) {
                form.reset();
            }

        });

    });

}

if (employeeBtn) {

    employeeBtn.addEventListener("click", async () => {

        await loadPage("/viewEmployeePage");

        loadEmployees();

    });

}

if (updateBtn) {

    updateBtn.addEventListener("click", async () => {

        await loadPage("/updateEmployeePage");

        const searchBtn = document.getElementById("searchEmployeeBtn");
        const updateForm = document.getElementById("updateEmployeeForm");
        const deleteBtn = document.getElementById("deleteEmployeeBtn");

        deleteBtn.disabled = true;

        
        searchBtn.addEventListener("click", async () => {

            const employeeID = document.getElementById("searchEmployeeID").value;

            if (employeeID === "") {
                alert("Please enter Employee ID");
                return;
            }

            const response = await fetch("/getEmployee/" + employeeID);
            const data = await response.json();

            if (data.success) {

                document.getElementById("updateEmployeeID").value = data.employee.EmployeeID;
                document.getElementById("updateName").value = data.employee.Name;
                document.getElementById("updateEmail").value = data.employee.Email;
                document.getElementById("updateGender").value = data.employee.Gender;
                document.getElementById("updateMaritalStatus").value = data.employee.MaritalStatus;
                document.getElementById("updateDepartment").value = data.employee.Department;
                document.getElementById("updateDOB").value =
                    new Date(data.employee.DOB).toISOString().split("T")[0];
                document.getElementById("updateSalary").value = data.employee.Salary;
                document.getElementById("updateJoiningYear").value =
                    data.employee.JoiningYear.toString();

                document.getElementById("updateFormContainer").style.display = "block";

                deleteBtn.disabled = false;

            } else {

                alert(data.message);

                document.getElementById("updateFormContainer").style.display = "none";

                deleteBtn.disabled = true;
            }

        });

    
        deleteBtn.addEventListener("click", async () => {

            const confirmDelete = confirm("Are you sure you want to delete this employee?");

            if (!confirmDelete) {
                return;
            }

            const employeeID = document.getElementById("updateEmployeeID").value;

            const formData = new FormData();
            formData.append("EmployeeID", employeeID);

            const response = await fetch("/deleteEmployee", {
                method: "POST",
                body: formData
            });

            const result = await response.json();

            alert(result.message);

            if (result.success) {

                updateForm.reset();
                document.getElementById("searchEmployeeID").value = "";
                document.getElementById("updateFormContainer").style.display = "none";
                deleteBtn.disabled = true;

            }

        });

        
        updateForm.addEventListener("submit", async (e) => {

            e.preventDefault();

            const employeeID = document.getElementById("updateEmployeeID").value;
            const name = document.getElementById("updateName").value;
            const email = document.getElementById("updateEmail").value;
            const gender = document.getElementById("updateGender").value;
            const maritalStatus = document.getElementById("updateMaritalStatus").value;
            const department = document.getElementById("updateDepartment").value;
            const dob = document.getElementById("updateDOB").value;
            const salary = document.getElementById("updateSalary").value;
            const joiningYear = document.getElementById("updateJoiningYear").value;

            const confirmUpdate = confirm("Are you sure you want to update this employee?");

            if (!confirmUpdate) {
                return;
            }

            const formData = new FormData();

            formData.append("EmployeeID", employeeID);
            formData.append("Name", name);
            formData.append("Email", email);
            formData.append("Gender", gender);
            formData.append("MaritalStatus", maritalStatus);
            formData.append("Department", department);
            formData.append("DOB", dob);
            formData.append("Salary", salary);
            formData.append("JoiningYear", joiningYear);

            const response = await fetch("/updateEmployee", {

                method: "POST",
                body: formData

            });

            const result = await response.json();

            alert(result.message);

            if (result.success) {

                updateForm.reset();
                document.getElementById("searchEmployeeID").value = "";
                document.getElementById("updateFormContainer").style.display = "none";
                deleteBtn.disabled = true;

            }

        });

    });

}

changePasswordBtn.addEventListener("click", async () => {

    await loadPage("/changePasswordPage");
    
    const form = document.getElementById("changePasswordForm");

    form.addEventListener("submit", async (event) => {

    event.preventDefault();

    const formData = new FormData(form);

    const response = await fetch("/changePassword", {

        method: "POST",

        body: formData

    });

    const result = await response.json();

    alert(result.message);

    if (result.success) {

        form.reset();

    }

});

});

if (filterBtn) {

filterBtn.addEventListener("click", async () => {

    await loadPage("/filterEmployeePage");

    
    const filterType = document.getElementById("filterType");
    const filterValue = document.getElementById("filterValue");
    const filterEmployeeBtn = document.getElementById("filterEmployeeBtn");


    filterType.addEventListener("change", () => {

        if(filterType.value == "Gender"){
    
            filterValue.innerHTML = `
                <option value="Male">Male</option>
                <option value="Female">Female</option>
            `;
        }
    
        else if(filterType.value == "MaritalStatus"){
    
            filterValue.innerHTML = `
                <option value="Married">Married</option>
                <option value="Unmarried">Unmarried</option>
            `;
        }
    
        else if(filterType.value == "Department"){
    
            filterValue.innerHTML = `
                <option value="Data Analyst">Data Analyst</option>
                <option value="HR">HR</option>
                <option value="Software Engineer">Software Engineer</option>
                
            `;
        }
    
        else if(filterType.value == "JoiningYear"){
    
            filterValue.innerHTML = `
                <option value="2022">2022</option>
                <option value="2023">2023</option>
                <option value="2024">2024</option>
                <option value="2025">2025</option>
            `;
        }
    
        else if(filterType.value == "Experience"){
    
            filterValue.innerHTML = `
                <option value="1">1</option>
                <option value="2">2</option>
                <option value="3">3</option>
                <option value="4">4</option>
                <option value="5">5</option>
            `;
        }
    
    });

  
    filterEmployeeBtn.addEventListener("click", async () => {

        const formData = new FormData();
    
        formData.append("filterType", filterType.value);
        formData.append("filterValue", filterValue.value);
    
        const response = await fetch("/filterEmployee", {
    
            method: "POST",
    
            body: formData
    
        });
    
        const data = await response.json();
    
        if(!data.success){
    
            alert(data.message);
    
            return;
    
        }
    
        const tableBody = document.getElementById("filterTableBody");
    
        tableBody.innerHTML = "";
    
        data.employees.forEach(employee => {
    
            tableBody.innerHTML += `
                <tr>
    
                    <td>${employee.EmployeeID}</td>
                    <td>${employee.Name}</td>
                    <td>${employee.Email}</td>
                    <td>${employee.Gender}</td>
                    <td>${new Date().getFullYear() - employee.JoiningYear} Years</td>
                    <td>${employee.MaritalStatus}</td>
                    <td>${employee.Department}</td>
                    <td>${employee.DOB}</td>
                    <td>${employee.Salary}</td>
                    <td>${employee.JoiningYear}</td>
    
                </tr>
            `;
    
        });
    
    });

});

}

if (profileBtn) {

    profileBtn.addEventListener("click", async () => {

        await loadPage("/profilePage");

        const response = await fetch("/getProfile");

        const data = await response.json();

        if(!data.success){
    
            alert(data.message);
    
            return;
    
        }

        document.getElementById("employeeID").innerText = data.employee.EmployeeID;
        document.getElementById("name").innerText = data.employee.Name;
        document.getElementById("email").innerText = data.employee.Email;
        document.getElementById("department").innerText = data.employee.Department;
        document.getElementById("gender").innerText = data.employee.Gender;
        const experience = new Date().getFullYear() - data.employee.JoiningYear;
        document.getElementById("experience").innerText = experience + " Years";
        document.getElementById("maritalStatus").innerText = data.employee.MaritalStatus;
        const dob = new Date(data.employee.DOB);
        document.getElementById("dob").innerText = dob.toLocaleDateString("en-GB");
        document.getElementById("joiningYear").innerText = data.employee.JoiningYear;
        document.getElementById("salary").innerText = data.employee.Salary;

    });

}

logoutBtn.addEventListener("click", () => {

    
    window.location.href = "/logout";
    console.log(alert("Logout Successfully !"))

});

document.addEventListener("DOMContentLoaded", async function () {

    const content = document.getElementById("content");

    if(content){

        await loadPage("/dashboardPage");

        initializeDashboard();

    }

});

