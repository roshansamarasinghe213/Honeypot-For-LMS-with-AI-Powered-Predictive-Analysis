<?php
include 'db_connection.php'; // Ensure this file correctly establishes the database connection

// Debug: Log incoming request parameters
error_log("GET parameters: " . print_r($_GET, true));

// Check if 'role' parameter exists
if (isset($_GET['role'])) {
    $role = $_GET['role'];
    error_log("Role received: " . $role); // Log received role for debugging

    // Query to fetch users with the specified role
    $sql = "SELECT user_id As id, username, role FROM user WHERE role = ?";
    $stmt = $conn->prepare($sql);
    $stmt->bind_param("s", $role);
    $stmt->execute();
    $result = $stmt->get_result();

    $users = [];
    while ($row = $result->fetch_assoc()) {
        $users[] = $row;
    }

    // Return the results as JSON
    echo json_encode($users);
} else {
    error_log("Role parameter missing!"); // Log the missing role error
    echo json_encode(['error' => 'Role not specified']);
}
?>
