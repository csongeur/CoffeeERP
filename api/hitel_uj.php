<?php

require "auth.php";
require "adat_ellenorzes.php";

$adat = adat_beolvasas();
$adat["partner"] = szoveg_ellenorzes($adat["partner"] ?? null, "Partner", 255);
$adat["aru"] = szoveg_ellenorzes($adat["aru"] ?? "", "Áru megnevezése", 255, false);
$adat["osszeg"] = szam_ellenorzes($adat["osszeg"] ?? null, "Összeg");

require "db.php";

try {
    $stmt = $pdo->prepare("INSERT INTO hitelek (partner, aru, osszeg) VALUES (:partner, :aru, :osszeg)");
    $stmt->execute([
        ":partner" => $adat["partner"],
        ":aru" => $adat["aru"],
        ":osszeg" => $adat["osszeg"]
    ]);

    echo json_encode(["ok" => true, "id" => $pdo->lastInsertId()], JSON_UNESCAPED_UNICODE);
} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(["ok" => false, "error" => "Nem sikerült menteni a változtatást."], JSON_UNESCAPED_UNICODE);
}
