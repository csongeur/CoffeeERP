<?php

require "auth.php";
require "adat_ellenorzes.php";

$adat = adat_beolvasas();
$adat["id"] = id_ellenorzes($adat["id"] ?? null);

require "db.php";

try {
    $stmt = $pdo->prepare("SELECT id FROM gepeladas WHERE id = :id");
    $stmt->execute([":id" => $adat["id"]]);
    if (!$stmt->fetch()) {
        adat_hiba("Ez a bejegyzés már nem található. Frissítsd a listát.", 404);
    }
    $stmt = $pdo->prepare("DELETE FROM gepeladas WHERE id = :id");
    $stmt->execute([
        ":id" => $adat["id"]
    ]);

    echo json_encode(["ok" => true], JSON_UNESCAPED_UNICODE);
} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(["ok" => false, "error" => "Nem sikerült menteni a változtatást."], JSON_UNESCAPED_UNICODE);
}
