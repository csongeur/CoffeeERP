<?php

require "auth.php";
require "adat_ellenorzes.php";
require "email_seged.php";

$adat = adat_beolvasas();
$adat["datum"] = datum_ellenorzes($adat["datum"] ?? null);
$adat["sorszam"] = szoveg_ellenorzes($adat["sorszam"] ?? null, "Sorszám", 100);
if (!preg_match('/^[0-9]+$/D', $adat["sorszam"]) || ltrim($adat["sorszam"], "0") === "") {
    adat_hiba("A sorszám pozitív egész szám legyen.");
}
$adat["tipus"] = szoveg_ellenorzes($adat["tipus"] ?? null, "Típus", 255);
$adat["ar"] = szam_ellenorzes($adat["ar"] ?? null, "Ár");
$adat["megjegyzes"] = szoveg_ellenorzes($adat["megjegyzes"] ?? "", "Megjegyzés", 10000, false);
$kuldes = utasitas_kuldes_ellenorzes($adat["utasitas_kuldes"] ?? false);
$adat["email"] = email_ellenorzes($adat["email"] ?? "", $kuldes);

require "db.php";

try {
    $stmt = $pdo->prepare("INSERT INTO gepeladas (datum, sorszam, tipus, ar, megjegyzes, email) VALUES (:datum, :sorszam, :tipus, :ar, :megjegyzes, :email)");
    $stmt->execute([
        ":datum" => $adat["datum"],
        ":sorszam" => $adat["sorszam"],
        ":tipus" => $adat["tipus"],
        ":ar" => $adat["ar"],
        ":megjegyzes" => $adat["megjegyzes"],
        ":email" => $adat["email"]
    ]);

    $uj_id = $pdo->lastInsertId();
} catch (PDOException $e) {
    if ($e->getCode() === "23000") {
        adat_hiba("Ez a sorszám már szerepel. Frissítsd a listát vagy adj meg másik sorszámot.", 409);
    }
    http_response_code(500);
    echo json_encode(["ok" => false, "error" => "Nem sikerült menteni a változtatást."], JSON_UNESCAPED_UNICODE);
    exit;
}

$eredmeny = ["ok" => true, "id" => $uj_id];
$eredmeny = array_merge($eredmeny, email_kuldes_valasz($adat["email"], $kuldes));
echo json_encode($eredmeny, JSON_UNESCAPED_UNICODE);
