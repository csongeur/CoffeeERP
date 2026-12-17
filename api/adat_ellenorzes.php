<?php

function adat_hiba($uzenet, $kod = 400) {
    http_response_code($kod);
    echo json_encode(["ok" => false, "error" => $uzenet], JSON_UNESCAPED_UNICODE);
    exit;
}

function adat_beolvasas() {
    if (($_SERVER["REQUEST_METHOD"] ?? "") !== "POST") {
        adat_hiba("Ehhez a művelethez POST-kérés szükséges.", 405);
    }
    $adat = json_decode(file_get_contents("php://input"), true);
    if (!is_array($adat)) {
        adat_hiba("Érvénytelen adatok.");
    }
    return $adat;
}

function szoveg_ellenorzes($ertek, $nev, $max_hossz, $kotelezo = true) {
    if (!is_string($ertek) && !is_numeric($ertek)) {
        adat_hiba("Hiányzó vagy hibás mező: " . $nev);
    }
    $ertek = trim((string)$ertek);
    if ($kotelezo && $ertek === "") {
        adat_hiba("Hiányzó mező: " . $nev);
    }
    $hossz = preg_match_all('/./us', $ertek, $talalatok);
    if ($hossz === false || $hossz > $max_hossz) {
        adat_hiba("Túl hosszú vagy hibás mező: " . $nev);
    }
    return $ertek;
}

function datum_ellenorzes($ertek) {
    $ertek = szoveg_ellenorzes($ertek, "Dátum", 10);
    $datum = DateTime::createFromFormat("!Y-m-d", $ertek);
    if (!$datum || $datum->format("Y-m-d") !== $ertek || substr($ertek, 0, 4) < "1000") {
        adat_hiba("A dátum formátuma ÉÉÉÉ-HH-NN legyen, például: 2026-09-16.");
    }
    return $ertek;
}

function szam_ellenorzes($ertek, $nev, $tizedesek = 2, $egesz_jegyek = 10) {
    $ertek = szoveg_ellenorzes($ertek, $nev, 100);
    $ertek = preg_replace('/ft$/i', '', $ertek);
    $ertek = preg_replace('/[\s\p{Z}]+/u', '', $ertek);
    $ertek = str_replace(",", ".", $ertek);
    if (!preg_match('/^\d+(?:\.\d+)?$/D', $ertek)) {
        adat_hiba("Nulla vagy pozitív számot adj meg: " . $nev);
    }
    $reszek = explode(".", $ertek);
    $egesz = ltrim($reszek[0], "0");
    $tort = rtrim($reszek[1] ?? "", "0");
    if (strlen($egesz) > $egesz_jegyek || strlen($tort) > $tizedesek) {
        adat_hiba("Túl nagy vagy túl sok tizedesjegyet tartalmazó szám: " . $nev);
    }
    return ($egesz === "" ? "0" : $egesz) . ($tort === "" ? "" : "." . $tort);
}

function id_ellenorzes($ertek) {
    $id = filter_var($ertek, FILTER_VALIDATE_INT, ["options" => ["min_range" => 1]]);
    if ($id === false) {
        adat_hiba("Hiányzó vagy hibás rekordazonosító.");
    }
    return $id;
}
