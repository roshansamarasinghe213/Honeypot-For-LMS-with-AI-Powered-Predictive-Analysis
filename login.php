<?php
include 'db_connection.php';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $email = $_POST['email'] ?? null; // Use null coalescing to avoid undefined array key error
    $password = $_POST['password'] ?? null;

    // Validate inputs
    if (empty($email) || empty($password)) {
        die("Both fields are required.");
    }

    // Fetch user details from the database
    $query = "SELECT password, role FROM user WHERE email = ?";
    $stmt = $conn->prepare($query);
    if (!$stmt) {
        die("Error preparing statement: " . $conn->error);
    }

    $stmt->bind_param("s", $email);
    $stmt->execute();
    $stmt->store_result();

    if ($stmt->num_rows > 0) {
        $stmt->bind_result($hashedPassword, $role);
        $stmt->fetch();

        // Validate password
        if (password_verify($password, $hashedPassword)) {
            // Redirect based on role
            if ($role === "admin") {
                header("Location: admin_das.html");
                exit;
            } elseif ($role === "student") {
                header("Location: Home.html");
                exit;
            } elseif ($role === "lecture") {
                header("Location: lectuer.html"); 
                exit;
            } else {
                die("Role not recognized.");
            }
        } else {
            echo "Invalid password.";
        }
    } else {
        echo "Invalid email.";
    }

    $stmt->close();
    $conn->close();
}
?>
