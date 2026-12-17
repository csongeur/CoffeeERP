<?php

require "auth.php";
require "adat_ellenorzes.php";

$adat = adat_beolvasas();
$id = id_ellenorzes($adat["id"] ?? null);
$tipus = szoveg_ellenorzes($adat["tipus"] ?? null, "Gép típusa", 255);
$datum = datum_ellenorzes($adat["datum"] ?? null);
$ar = szam_ellenorzes($adat["ar"] ?? null, "Ár");
$megjegyzes = szoveg_ellenorzes($adat["megjegyzes"] ?? "", "Megjegyzés", 10000, false);

require "db.php";

try {
    $stmt = $pdo->prepare("SELECT id FROM nyers_gepek WHERE id = :id");
    $stmt->execute([":id" => $id]);
    if (!$stmt->fetch()) {
        adat_hiba("Ez a nyers gép már nem található.", 404);
    }
    $stmt = $pdo->prepare("UPDATE nyers_gepek SET tipus = :tipus, datum = :datum, ar = :ar, megjegyzes = :megjegyzes WHERE id = :id");
    $stmt->execute([":id" => $id, ":tipus" => $tipus, ":datum" => $datum, ":ar" => $ar, ":megjegyzes" => $megjegyzes]);
    echo json_encode(["ok" => true], JSON_UNESCAPED_UNICODE);
} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(["ok" => false, "error" => "Nem sikerült módosítani a nyers gépet."], JSON_UNESCAPED_UNICODE);
}
