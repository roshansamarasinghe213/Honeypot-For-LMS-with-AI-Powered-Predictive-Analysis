<?php
include '../db_connection.php';

$data = json_decode(file_get_contents("php://input"), true);
$name = $data['name'];
$email = $data['email'];
$role = $data['role'];

$sql = "INSERT INTO user (name, email, role) VALUES ('$name', '$email', '$role')";

if ($conn->query($sql)) {
    echo json_encode(["message" => "User created successfully"]);
} else {
    echo json_encode(["message" => "Error creating user"]);
}
?>