<?php

require "auth.php";
require "adat_ellenorzes.php";

$adat = adat_beolvasas();
$id = id_ellenorzes($adat["id"] ?? null);

require "db.php";

try {
    $stmt = $pdo->prepare("DELETE FROM nyers_gepek WHERE id = :id");
    $stmt->execute([":id" => $id]);
    echo json_encode(["ok" => true], JSON_UNESCAPED_UNICODE);
} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(["ok" => false, "error" => "Nem sikerült törölni a nyers gépet."], JSON_UNESCAPED_UNICODE);
}
