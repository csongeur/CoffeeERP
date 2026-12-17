<?php

require "auth.php";
require "db.php";

$q = trim($_GET["q"] ?? "");

if ($q === "") {
    echo json_encode([], JSON_UNESCAPED_UNICODE);
    exit;
}

try {

    $stmt = $pdo->prepare("
        SELECT *
        FROM szerviz
        WHERE azonosito = :q
           OR nev = :q
           OR telefon = :q
        ORDER BY id DESC
        LIMIT 100
    ");

    $stmt->execute([
        ":q" => $q
    ]);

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
