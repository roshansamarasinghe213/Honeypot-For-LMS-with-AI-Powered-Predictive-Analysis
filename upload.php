<?php
include 'db_connection.php'; // Database connection file

// Check if file is uploaded
if ($_SERVER["REQUEST_METHOD"] == "POST" && isset($_FILES["fileToUpload"])) {
    $targetDir = "uploads/";
    $fileName = basename($_FILES["fileToUpload"]["name"]);
    $targetFilePath = $targetDir . time() . "_" . $fileName;
    $fileType = strtolower(pathinfo($targetFilePath, PATHINFO_EXTENSION));

    // Allowed file types
    $allowedTypes = array("pdf", "doc", "docx", "txt");

    // Validate file type
    if (!in_array($fileType, $allowedTypes)) {
        die("Error: Only PDF, DOC, DOCX, and TXT files are allowed.");
    }

    // Move the file to the target directory
    if (move_uploaded_file($_FILES["fileToUpload"]["tmp_name"], $targetFilePath)) {
        // Insert into the database
        $student_id = $_POST['student_id']; 
        $assignment_id = $_POST['assignment_id'];

        $stmt = $conn->prepare("INSERT INTO submissions (assignment_id, student_id, content) VALUES (?, ?, ?)");
        $stmt->bind_param("iis", $assignment_id, $student_id, $targetFilePath);
        
        if ($stmt->execute()) {
            echo "File uploaded and stored successfully!";
        } else {
            echo "Database error: " . $stmt->error;
        }
        
        $stmt->close();
    } else {
        echo "Error uploading file.";
    }
}

$conn->close();
?>
