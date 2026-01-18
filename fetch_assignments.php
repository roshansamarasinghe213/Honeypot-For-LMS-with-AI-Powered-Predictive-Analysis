<?php
include 'db_connection.php';

$sql = "SELECT assignment_id, title, description FROM assignments";
$result = $conn->query($sql);

$assignments = [];

if ($result->num_rows > 0) {
    while ($row = $result->fetch_assoc()) {
        $assignments[] = $row;
    }
}

echo json_encode($assignments);
$conn->close();
?>
