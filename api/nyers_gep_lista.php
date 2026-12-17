<?php

require "auth.php";
require "db.php";

try {
    $stmt = $pdo->query("SELECT id, tipus, datum, ar, megjegyzes FROM nyers_gepek ORDER BY datum DESC, id DESC");
    echo json_encode($stmt->fetchAll(PDO::FETCH_ASSOC), JSON_UNESCAPED_UNICODE);
} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(["ok" => false, "error" => "Nem sikerült lekérni az adatokat."], JSON_UNESCAPED_UNICODE);
}
