<?php

require "auth.php";
require "db.php";

try {
    $stmt = $pdo->query(
        "SELECT * FROM szerviz ORDER BY id ASC"
    );

    echo json_encode(
        $stmt->fetchAll(PDO::FETCH_ASSOC),
        JSON_UNESCAPED_UNICODE
    );

} catch (PDOException $e) {
    http_response_code(500);

    echo json_encode([
        "ok" => false,
        "error" => "Database error"
    ]);
}
