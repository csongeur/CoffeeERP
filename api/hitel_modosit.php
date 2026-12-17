<?php

require "auth.php";
require "adat_ellenorzes.php";

$adat = adat_beolvasas();
$adat["id"] = id_ellenorzes($adat["id"] ?? null);
$adat["partner"] = szoveg_ellenorzes($adat["partner"] ?? null, "Partner", 255);
$aru_kuldve = array_key_exists("aru", $adat);
$adat["aru"] = szoveg_ellenorzes($adat["aru"] ?? "", "Áru megnevezése", 255, false);
$adat["osszeg"] = szam_ellenorzes($adat["osszeg"] ?? null, "Összeg");

require "db.php";

try {
    $stmt = $pdo->prepare("SELECT id FROM hitelek WHERE id = :id");
    $stmt->execute([":id" => $adat["id"]]);
    if (!$stmt->fetch()) {
        adat_hiba("Ez a bejegyzés már nem található. Frissítsd a listát.", 404);
    }
    $sql = "UPDATE hitelek SET partner = :partner, osszeg = :osszeg";
    $parameterek = [
        ":partner" => $adat["partner"],
        ":osszeg" => $adat["osszeg"],
        ":id" => $adat["id"]
    ];
    if ($aru_kuldve) {
        $sql .= ", aru = :aru";
        $parameterek[":aru"] = $adat["aru"];
    }
    $sql .= " WHERE id = :id";
    $stmt = $pdo->prepare($sql);
    $stmt->execute($parameterek);

    echo json_encode(["ok" => true], JSON_UNESCAPED_UNICODE);
} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(["ok" => false, "error" => "Nem sikerült menteni a változtatást."], JSON_UNESCAPED_UNICODE);
}
