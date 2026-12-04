// ==================================================
// STUDENT RECORD MANAGEMENT SYSTEM
// FRONTEND JAVASCRIPT
// ==================================================

const API = "/api";


// ==================================================
// COMMON API FUNCTION
// ==================================================

async function apiRequest(url, options = {}) {

    const response = await fetch(url, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...(options.headers || {})
        }
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(data.error || "Something went wrong");
    }

    return data;
}


// ==================================================
// LOGIN PAGE
// ==================================================

const loginForm = document.getElementById("loginForm");

if (loginForm) {

    loginForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const username = document.getElementById("username").value;
        const password = document.getElementById("password").value;

        const message = document.getElementById("loginMessage");

        try {

            const result = await apiRequest(`${API}/login`, {
                method: "POST",
                body: JSON.stringify({
                    username: username,
                    password: password
                })
            });

            message.textContent = result.message;
            message.style.color = "green";

            window.location.href = "/";

        } catch (error) {

            message.textContent = error.message;
            message.style.color = "red";

        }

    });

}


// ==================================================
// DASHBOARD ELEMENTS
// ==================================================

const tableBody = document.getElementById("studentTableBody");

const totalStudents = document.getElementById("totalStudents");
const averageMarks = document.getElementById("averageMarks");
const averageAttendance = document.getElementById("averageAttendance");

const addForm = document.getElementById("addStudentForm");
const academicForm = document.getElementById("academicForm");

const searchInput = document.getElementById("searchInput");

const backupBtn = document.getElementById("backupBtn");
const backupMessage = document.getElementById("backupMessage");

let currentRole = "";


// ==================================================
// LOAD USER INFORMATION
// ==================================================

async function loadUser() {

    const user = await apiRequest(`${API}/me`);

    currentRole = user.role;

    const welcomeUser = document.getElementById("welcomeUser");
    const userRole = document.getElementById("userRole");

    if (welcomeUser) {
        welcomeUser.textContent = "Welcome, " + user.username;
    }

    if (userRole) {
        userRole.textContent = user.role.toUpperCase();
    }

    // Students have read-only access

    if (currentRole === "student") {

        document.getElementById("addStudentPanel").style.display = "none";

        document.getElementById("academicPanel").style.display = "none";

        document.getElementById("actionsHeading").style.display = "none";

        if (searchInput) {
            searchInput.style.display = "none";
        }

        document.getElementById("searchBtn").style.display = "none";

        if (backupBtn) {
            backupBtn.style.display = "none";
        }

        document.getElementById("exportBtn").style.display = "none";
    }

    // Faculty cannot add or delete students

    if (currentRole === "faculty") {

        document.getElementById("addStudentPanel").style.display = "none";

        if (backupBtn) {
            backupBtn.style.display = "inline-block";
        }
    }

    // Admin access

    if (currentRole === "admin" && backupBtn) {
        backupBtn.style.display = "inline-block";
    }

}


// ==================================================
// LOAD STUDENT RECORDS
// ==================================================

async function loadStudents(search = "") {

    if (!tableBody) return;

    tableBody.innerHTML = `
        <tr>
            <td colspan="7">Loading records...</td>
        </tr>
    `;

    try {

        const students = await apiRequest(
            `${API}/students?search=${encodeURIComponent(search)}`
        );

        tableBody.innerHTML = "";

        if (students.length === 0) {

            tableBody.innerHTML = `
                <tr>
                    <td colspan="7">No student records found.</td>
                </tr>
            `;

        }

        students.forEach(student => {

            const row = document.createElement("tr");

            const actions = currentRole === "admin"
                ? `
                    <button class="edit-btn" data-id="${student.id}">
                        Edit
                    </button>

                    <button class="delete-btn" data-id="${student.id}">
                        Delete
                    </button>
                  `
                : "";

            row.innerHTML = `
                <td>${escapeHTML(student.roll_no)}</td>
                <td>${escapeHTML(student.name)}</td>
                <td>${escapeHTML(student.course)}</td>
                <td>${escapeHTML(student.email || "")}</td>
                <td>${student.marks}%</td>
                <td>${student.attendance}%</td>
                <td>${actions}</td>
            `;

            tableBody.appendChild(row);

        });

        updateSummary(students);

    } catch (error) {

        tableBody.innerHTML = `
            <tr>
                <td colspan="7" style="color:red">
                    Error loading records: ${escapeHTML(error.message)}
                </td>
            </tr>
        `;

        console.error("Student loading error:", error);

    }

}


// ==================================================
// HTML ESCAPING
// ==================================================

function escapeHTML(value) {

    return String(value).replace(/[&<>"']/g, function(character) {

        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        };

        return entities[character];

    });

}


// ==================================================
// UPDATE DASHBOARD SUMMARY
// ==================================================

function updateSummary(students) {

    const total = students.length;

    const marks = students.reduce(
        (sum, student) => sum + Number(student.marks),
        0
    );

    const attendance = students.reduce(
        (sum, student) => sum + Number(student.attendance),
        0
    );

    totalStudents.textContent = total;

    averageMarks.textContent =
        total ? (marks / total).toFixed(1) + "%" : "0%";

    averageAttendance.textContent =
        total ? (attendance / total).toFixed(1) + "%" : "0%";

}


// ==================================================
// ADD STUDENT
// ==================================================

if (addForm) {

    addForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const student = {

            roll_no: document.getElementById("rollNo").value,

            name: document.getElementById("studentName").value,

            course: document.getElementById("course").value,

            email: document.getElementById("email").value

        };

        const message = document.getElementById("addMessage");

        try {

            const result = await apiRequest(`${API}/students`, {

                method: "POST",

                body: JSON.stringify(student)

            });

            message.textContent = result.message;
            message.style.color = "green";

            addForm.reset();

            loadStudents();

        } catch (error) {

            message.textContent = error.message;
            message.style.color = "red";

        }

    });

}


// ==================================================
// EDIT STUDENT
// ==================================================

if (tableBody) {

    tableBody.addEventListener("click", async function(event) {

        const editButton = event.target.closest(".edit-btn");
        const deleteButton = event.target.closest(".delete-btn");

        if (editButton) {

            const id = editButton.dataset.id;

            const current = await apiRequest(`${API}/students`);

            const student = current.find(
                item => String(item.id) === String(id)
            );

            if (!student) return;

            const rollNo = prompt("Enter Roll Number:", student.roll_no);
            if (rollNo === null) return;

            const name = prompt("Enter Student Name:", student.name);
            if (name === null) return;

            const course = prompt("Enter Course:", student.course);
            if (course === null) return;

            const email = prompt("Enter Email:", student.email || "");
            if (email === null) return;

            try {

                await apiRequest(`${API}/students/${id}`, {

                    method: "PUT",

                    body: JSON.stringify({
                        roll_no: rollNo,
                        name: name,
                        course: course,
                        email: email
                    })

                });

                alert("Student updated successfully!");

                loadStudents();

            } catch (error) {

                alert(error.message);

            }

        }


        // DELETE STUDENT

        if (deleteButton) {

            const id = deleteButton.dataset.id;

            if (!confirm("Are you sure you want to delete this student?")) {
                return;
            }

            try {

                const result = await apiRequest(
                    `${API}/students/${id}`,
                    { method: "DELETE" }
                );

                alert(result.message);

                loadStudents();

            } catch (error) {

                alert(error.message);

            }

        }

    });

}


// ==================================================
// UPDATE MARKS AND ATTENDANCE
// ==================================================

if (academicForm) {

    academicForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const id = document.getElementById("academicId").value;

        const marks = document.getElementById("marks").value;

        const attendance = document.getElementById("attendance").value;

        const message = document.getElementById("academicMessage");

        try {

            const result = await apiRequest(
                `${API}/students/${id}/academic`,
                {
                    method: "PUT",

                    body: JSON.stringify({
                        marks: marks,
                        attendance: attendance
                    })
                }
            );

            message.textContent = result.message;
            message.style.color = "green";

            academicForm.reset();

            loadStudents();

        } catch (error) {

            message.textContent = error.message;
            message.style.color = "red";

        }

    });

}


// ==================================================
// SEARCH STUDENTS
// ==================================================

const searchBtn = document.getElementById("searchBtn");

if (searchBtn) {

    searchBtn.addEventListener("click", function() {

        loadStudents(searchInput.value);

    });

}


// ==================================================
// REFRESH DASHBOARD
// ==================================================

const refreshBtn = document.getElementById("refreshBtn");

if (refreshBtn) {

    refreshBtn.addEventListener("click", function() {

        if (searchInput) {
            searchInput.value = "";
        }

        loadStudents();

    });

}


// ==================================================
// EXPORT CSV
// ==================================================

const exportBtn = document.getElementById("exportBtn");

if (exportBtn) {

    exportBtn.addEventListener("click", function() {

        window.location.href = `${API}/export`;

    });

}


// ==================================================
// AWS S3 BACKUP USING FLOCI
// ==================================================

if (backupBtn) {

    backupBtn.addEventListener("click", async function() {

        backupBtn.disabled = true;

        backupBtn.textContent = "Uploading...";

        backupMessage.textContent =
            "Uploading student records to S3...";

        backupMessage.style.color = "#2563eb";

        try {

            const result = await apiRequest(
                `${API}/backup`,
                { method: "POST" }
            );

            backupMessage.textContent = "✅ " + result.message;

            backupMessage.style.color = "green";

            alert("Student records successfully backed up to Floci S3!");

        } catch (error) {

            backupMessage.textContent = "❌ " + error.message;

            backupMessage.style.color = "red";

        } finally {

            backupBtn.disabled = false;

            backupBtn.textContent = "Backup to AWS S3";

        }

    });

}


// ==================================================
// LOGOUT
// ==================================================

const logoutBtn = document.getElementById("logoutBtn");

if (logoutBtn) {

    logoutBtn.addEventListener("click", async function() {

        try {

            await apiRequest(`${API}/logout`, {
                method: "POST"
            });

            window.location.href = "/";

        } catch (error) {

            alert(error.message);

        }

    });

}


// ==================================================
// INITIALIZE DASHBOARD
// ==================================================

if (tableBody) {

    async function initializeDashboard() {

        try {

            await loadUser();

            await loadStudents();

        } catch (error) {

            console.error("Dashboard initialization error:", error);

            tableBody.innerHTML = `
                <tr>
                    <td colspan="7" style="color:red">
                        ${escapeHTML(error.message)}
                    </td>
                </tr>
            `;

        }

    }

    initializeDashboard();

}