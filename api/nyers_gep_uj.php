<?php

require "auth.php";
require "adat_ellenorzes.php";

$adat = adat_beolvasas();
$tipus = szoveg_ellenorzes($adat["tipus"] ?? null, "Gép típusa", 255);
$datum = datum_ellenorzes($adat["datum"] ?? null);
$ar = szam_ellenorzes($adat["ar"] ?? null, "Ár");
$megjegyzes = szoveg_ellenorzes($adat["megjegyzes"] ?? "", "Megjegyzés", 10000, false);

require "db.php";

try {
    $stmt = $pdo->prepare("INSERT INTO nyers_gepek (tipus, datum, ar, megjegyzes) VALUES (:tipus, :datum, :ar, :megjegyzes)");
    $stmt->execute([":tipus" => $tipus, ":datum" => $datum, ":ar" => $ar, ":megjegyzes" => $megjegyzes]);
    echo json_encode(["ok" => true, "id" => $pdo->lastInsertId()], JSON_UNESCAPED_UNICODE);
} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(["ok" => false, "error" => "Nem sikerült menteni a nyers gépet."], JSON_UNESCAPED_UNICODE);
}
