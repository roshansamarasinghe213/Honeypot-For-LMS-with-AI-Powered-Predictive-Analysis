<?php
// Include the database connection
require_once 'db_connection.php';

// Debugging: Log incoming data for inspection (optional, can be removed in production)
error_log("POST Data: " . print_r($_POST, true));
error_log("FILES Data: " . print_r($_FILES, true));

// Collect form data
$courseRegId = $_POST['courseRegId'] ?? null;
$courseName = $_POST['courseName'] ?? null;
$lecturerName = $_POST['lecturerName'] ?? null;
$courseDescription = $_POST['courseDescription'] ?? null;
$courseContent = $_FILES['courseContent'] ?? null;

// Validate inputs
if (!$courseRegId || !$courseName || !$lecturerName || !$courseDescription || !$courseContent) {
    echo json_encode(["success" => false, "message" => "All fields are required."]);
    exit;
}

// Validate the uploaded file
$allowedFileTypes = ['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
if (!in_array($courseContent["type"], $allowedFileTypes)) {
    echo json_encode(["success" => false, "message" => "Invalid file type. Only PDF and Word documents are allowed."]);
    exit;
}

// Save the uploaded file
$uploadDir = "uploads/";
if (!is_dir($uploadDir)) {
    mkdir($uploadDir, 0755, true); // Create the directory if it doesn't exist
}
$uploadFile = $uploadDir . uniqid() . "_" . basename($courseContent["name"]); // Ensure unique file names

if (!move_uploaded_file($courseContent["tmp_name"], $uploadFile)) {
    echo json_encode(["success" => false, "message" => "Failed to upload course content."]);
    exit;
}

// Find the instructor ID by lecturer name
$lecturerStmt = $conn->prepare("SELECT user_id FROM user WHERE username = ? AND role = 'lecture'");
$lecturerStmt->bind_param("s", $lecturerName);
$lecturerStmt->execute();
$lecturerResult = $lecturerStmt->get_result();

if ($lecturerResult->num_rows > 0) {
    $lecturerRow = $lecturerResult->fetch_assoc();
    $instructorId = $lecturerRow['user_id'];
} else {
    echo json_encode(["success" => false, "message" => "Lecturer not found."]);
    exit;
}

// Insert course data into the database
$stmt = $conn->prepare("INSERT INTO courses (Course_Reg_ID, title, description, instructor_id, content_path, created_at) VALUES (?, ?, ?, ?, ?, NOW())");
$stmt->bind_param("sssis", $courseRegId, $courseName, $courseDescription, $instructorId, $uploadFile);

if ($stmt->execute()) {
    echo json_encode(["success" => true, "message" => "Course created successfully!"]);
} else {
    echo json_encode(["success" => false, "message" => "Failed to create course. Database error: " . $stmt->error]);
}

// Close resources
$stmt->close();
$lecturerStmt->close();
$conn->close();
?>
