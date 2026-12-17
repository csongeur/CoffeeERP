<?php
require "auth.php";
require "db.php";
header("Content-Type: application/json; charset=utf-8");

function hitel_hiba($uzenet, $kod = 400) {
    http_response_code($kod);
    echo json_encode(["ok" => false, "error" => $uzenet], JSON_UNESCAPED_UNICODE);
    exit;
}

function hitel_azonosito($ertek) {
    if (!is_int($ertek) && !is_string($ertek)) {
        hitel_hiba("Hibás azonosító vagy verzió.");
    }
    $szam = filter_var($ertek, FILTER_VALIDATE_INT, ["options" => ["min_range" => 1]]);
    if ($szam === false) {
        hitel_hiba("Hibás azonosító vagy verzió.");
    }
    return $szam;
}

try {
    if ($_SERVER["REQUEST_METHOD"] === "GET") {
        $stmt = $pdo->query("SELECT id, partner, aru, osszeg, email, adoszam, arak,
            hitelezett_termekek, verzio FROM hitelek ORDER BY id DESC");
        echo json_encode($stmt->fetchAll(PDO::FETCH_ASSOC), JSON_UNESCAPED_UNICODE);
        exit;
    }
    if ($_SERVER["REQUEST_METHOD"] !== "POST") {
        header("Allow: GET, POST");
        hitel_hiba("Ez a kérési mód nem támogatott.", 405);
    }

    $adat = json_decode(file_get_contents("php://input"), true);
    if (!is_array($adat)) {
        hitel_hiba("Hibás adatok.");
    }
    $id = array_key_exists("id", $adat) ? hitel_azonosito($adat["id"]) : null;
    $regi = null;
    if ($id !== null) {
        $stmt = $pdo->prepare("SELECT * FROM hitelek WHERE id = :id");
        $stmt->execute([":id" => $id]);
        $regi = $stmt->fetch(PDO::FETCH_ASSOC);
        if (!$regi) {
            hitel_hiba("Ez a bejegyzés már nem található. Frissítsd a listát.", 404);
        }
    }

    $mezok = $regi ?: ["partner" => "", "email" => "", "adoszam" => "",
        "arak" => null, "hitelezett_termekek" => null];
    $mezok["email"] = (string)($mezok["email"] ?? "");
    $mezok["adoszam"] = (string)($mezok["adoszam"] ?? "");
    foreach (["partner" => 255, "email" => 255, "adoszam" => 50,
        "arak" => 65535, "hitelezett_termekek" => 65535] as $nev => $hossz) {
        if (!array_key_exists($nev, $adat)) {
            continue;
        }
        if (!is_string($adat[$nev])) {
            hitel_hiba("A mezőkbe szöveget írj.");
        }
        $ertek = in_array($nev, ["partner", "email", "adoszam"], true) ? trim($adat[$nev]) : $adat[$nev];
        $meret = in_array($nev, ["arak", "hitelezett_termekek"], true) || !function_exists("mb_strlen")
            ? strlen($ertek) : mb_strlen($ertek, "UTF-8");
        if ($meret > $hossz) {
            hitel_hiba("Túl hosszú mező: " . $nev);
        }
        $mezok[$nev] = $ertek;
    }
    if ($mezok["partner"] === "") {
        hitel_hiba("Add meg a partner nevét.");
    }
    if ($mezok["email"] !== "" && !filter_var($mezok["email"], FILTER_VALIDATE_EMAIL)) {
        hitel_hiba("Érvényes e-mail-címet adj meg.");
    }

    $parameterek = [":partner" => $mezok["partner"], ":email" => $mezok["email"],
        ":adoszam" => $mezok["adoszam"], ":arak" => $mezok["arak"],
        ":hitelezett_termekek" => $mezok["hitelezett_termekek"]];
    if ($id === null) {
        $stmt = $pdo->prepare("INSERT INTO hitelek
            (partner, aru, osszeg, email, adoszam, arak, hitelezett_termekek, verzio)
            VALUES (:partner, '', 0, :email, :adoszam, :arak, :hitelezett_termekek, 1)");
        $stmt->execute($parameterek);
        $id = $pdo->lastInsertId();
        $verzio = 1;
    } else {
        $verzio = hitel_azonosito($adat["eredeti_verzio"] ?? null);
        $parameterek[":id"] = $id;
        $parameterek[":eredeti_verzio"] = $verzio;
        $stmt = $pdo->prepare("UPDATE hitelek SET partner = :partner, email = :email,
            adoszam = :adoszam, arak = :arak, hitelezett_termekek = :hitelezett_termekek,
            verzio = verzio + 1 WHERE id = :id AND verzio = :eredeti_verzio");
        $stmt->execute($parameterek);
        if ($stmt->rowCount() !== 1) {
            hitel_hiba("A bejegyzés közben megváltozott. Másold ki a beírt szöveget, majd frissítsd a listát.", 409);
        }
        $verzio += 1;
    }
    echo json_encode(["ok" => true, "id" => $id, "verzio" => $verzio], JSON_UNESCAPED_UNICODE);
} catch (PDOException $e) {
    hitel_hiba("Nem sikerült kezelni a hiteleket. Ellenőrizd, hogy lefutott-e a hitel_frissites.sql.", 500);
}
