<?php

require "auth.php";
require "db.php";

$adat = json_decode(
    file_get_contents("php://input"),
    true
);

if (!$adat || !isset($adat["id"])) {
    http_response_code(400);

    echo json_encode([
        "ok" => false,
        "error" => "Missing ID"
    ]);

    exit;
}

try {
    $stmt = $pdo->prepare(
        "DELETE FROM szerviz WHERE id = :id"
    );

    $stmt->execute([
        ":id" => $adat["id"]
    ]);

    echo json_encode([
        "ok" => true
    ]);

} catch (PDOException $e) {
    http_response_code(500);

    echo json_encode([
        "ok" => false,
        "error" => "Database error"
    ]);
}
