<?php

require "auth.php";
require "adat_ellenorzes.php";
require "email_seged.php";

$adat = adat_beolvasas();
$adat["id"] = id_ellenorzes($adat["id"] ?? null);
$adat["datum"] = datum_ellenorzes($adat["datum"] ?? null);
$adat["sorszam"] = szoveg_ellenorzes($adat["sorszam"] ?? null, "Sorszám", 100);
if (!preg_match('/^[0-9]+$/D', $adat["sorszam"]) || ltrim($adat["sorszam"], "0") === "") {
    adat_hiba("A sorszám pozitív egész szám legyen.");
}
$adat["tipus"] = szoveg_ellenorzes($adat["tipus"] ?? null, "Típus", 255);
$adat["ar"] = szam_ellenorzes($adat["ar"] ?? null, "Ár");
$adat["megjegyzes"] = szoveg_ellenorzes($adat["megjegyzes"] ?? "", "Megjegyzés", 10000, false);
$kuldes = utasitas_kuldes_ellenorzes($adat["utasitas_kuldes"] ?? false);
$email_megadva = array_key_exists("email", $adat);
$adat["email"] = email_ellenorzes($adat["email"] ?? "", $kuldes);

require "db.php";

try {
    $stmt = $pdo->prepare("SELECT id, email FROM gepeladas WHERE id = :id");
    $stmt->execute([":id" => $adat["id"]]);
    $regi_adat = $stmt->fetch();
    if (!$regi_adat) {
        adat_hiba("Ez a bejegyzés már nem található. Frissítsd a listát.", 404);
    }
    if (!$email_megadva) {
        $adat["email"] = $regi_adat["email"];
    }
    $stmt = $pdo->prepare("UPDATE gepeladas SET datum = :datum, sorszam = :sorszam, tipus = :tipus, ar = :ar, megjegyzes = :megjegyzes, email = :email WHERE id = :id");
    $stmt->execute([
        ":datum" => $adat["datum"],
        ":sorszam" => $adat["sorszam"],
        ":tipus" => $adat["tipus"],
        ":ar" => $adat["ar"],
        ":megjegyzes" => $adat["megjegyzes"],
        ":email" => $adat["email"],
        ":id" => $adat["id"]
    ]);

} catch (PDOException $e) {
    if ($e->getCode() === "23000") {
        adat_hiba("Ez a sorszám már szerepel. Frissítsd a listát vagy adj meg másik sorszámot.", 409);
    }
    http_response_code(500);
    echo json_encode(["ok" => false, "error" => "Nem sikerült menteni a változtatást."], JSON_UNESCAPED_UNICODE);
    exit;
}

$eredmeny = ["ok" => true];
$eredmeny = array_merge($eredmeny, email_kuldes_valasz($adat["email"], $kuldes));
echo json_encode($eredmeny, JSON_UNESCAPED_UNICODE);
