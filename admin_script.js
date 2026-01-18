document.addEventListener("DOMContentLoaded", function() {
    fetchUsers();
});

// Fetch Users
function fetchUsers() {
    fetch("fetch_users.php")
        .then(response => response.json())
        .then(data => {
            let table = document.getElementById("userTable");
            table.innerHTML = "";
            data.forEach(user => {
                table.innerHTML += `
                    <tr>
                        <td>${user.user_id}</td>
                        <td>${user.username}</td>
                        <td>${user.email}</td>
                        <td>${user.role}</td>
                        <td>
                            <button class="btn btn-warning btn-sm" onclick="editUser(${user.user_id}, '${user.username}', '${user.email}', '${user.role}')">Edit</button>
                            <button class="btn btn-danger btn-sm" onclick="deleteUser(${user.user_id})">Delete</button>
                        </td>
                    </tr>
                `;
            });
        });
}


// Add User
function addUser() {
    let name = document.getElementById("name").value;
    let email = document.getElementById("email").value;
    let role = document.getElementById("role").value;

    fetch("add_user.php", {
        method: "POST",
        body: new URLSearchParams({ name, email, role }),
        headers: { "Content-Type": "application/x-www-form-urlencoded" }
    }).then(() => fetchUsers());
}

// Edit User
function editUser(user_id, username, email, role) {
    document.getElementById("edit_user_id").value = user_id;
    document.getElementById("edit_username").value = username;
    document.getElementById("edit_email").value = email;
    document.getElementById("edit_role").value = role;

    const editModal = new bootstrap.Modal(document.getElementById("editUserModal"));
    editModal.show();
}

// Save Edited User
function saveUser() {
    let user_id = document.getElementById("edit_user_id").value;
    let username = document.getElementById("edit_username").value;
    let email = document.getElementById("edit_email").value;
    let role = document.getElementById("edit_role").value;

    fetch("update_user.php", {
        method: "POST",
        body: new URLSearchParams({ user_id, username, email, role }),
        headers: { "Content-Type": "application/x-www-form-urlencoded" }
    }).then(() => {
        fetchUsers();
        const editModal = bootstrap.Modal.getInstance(document.getElementById("editUserModal"));
        editModal.hide();
    });
}

// Delete User
function deleteUser(user_id) {
    if (confirm("Are you sure you want to delete this user?")) {
        fetch("delete_user.php", {
            method: "POST",
            body: new URLSearchParams({ user_id }),
            headers: { "Content-Type": "application/x-www-form-urlencoded" }
        }).then(() => fetchUsers());
    }
}


function showTab(tabId) {
    // Hide all sections
    const sections = document.querySelectorAll("main > section");
    sections.forEach(section => {
        section.style.display = "none";
    });

    // Show the selected section
    document.getElementById(tabId).style.display = "block";

    // If Honeypot Monitoring is selected, fetch assignments data
    if (tabId === "AssignmentMonitoring") {
        fetchAssignments();
    }
}

// Fetch assignments data for Honeypot Monitoring
function fetchAssignments() {
    fetch("fetch_assignments.php")
        .then(response => response.json())
        .then(data => {
            let table = document.getElementById("assignmentsTable");
            table.innerHTML = "";
            data.forEach(assignment => {
                table.innerHTML += `
                    <tr>
                        <td>${assignment.assignment_id}</td>
                        <td>${assignment.title}</td>
                        <td>${assignment.description}</td>
                    </tr>
                `;
            });
        });
}

 
