<?php
include '../db_connection.php'; // Using provided database connection

$sql = "SELECT id, name, email, role FROM user";
$result = $conn->query($sql);

$users = [];
while ($row = $result->fetch_assoc()) {
    $users[] = $row;
}

echo json_encode($users);
?>