<?php

function email_ellenorzes($ertek, $kotelezo = false) {
    $ertek = szoveg_ellenorzes($ertek, "E-mail", 254, $kotelezo);
    if ($ertek !== "" && !filter_var($ertek, FILTER_VALIDATE_EMAIL)) {
        adat_hiba("Érvényes e-mail-címet adj meg.");
    }
    return $ertek;
}

function utasitas_kuldes_ellenorzes($ertek) {
    if (!is_bool($ertek)) {
        adat_hiba("A használati utasítás küldését jelölő érték hibás.");
    }
    return $ertek;
}

function hasznalati_utasitas_kuldes($email) {
    try {
        if (!is_file(__DIR__ . "/email_config.php")) {
            return ["email_allapot" => "hiba", "email_uzenet" => "Hiányzik az e-mail-küldés beállítása."];
        }
        require __DIR__ . "/email_config.php";

        $GARANCIA_LINK = "";
        if (is_file(__DIR__ . "/garancia_config.php")) {
            require __DIR__ . "/garancia_config.php";
        }
        if (!is_string($GARANCIA_LINK)) {
            return ["email_allapot" => "hiba", "email_uzenet" => "Hibás a garanciapapír linkje a garancia_config.php fájlban."];
        }
        $GARANCIA_LINK = trim($GARANCIA_LINK);
        if ($GARANCIA_LINK !== "" && (!filter_var($GARANCIA_LINK, FILTER_VALIDATE_URL)
            || !in_array(strtolower((string)parse_url($GARANCIA_LINK, PHP_URL_SCHEME)), ["http", "https"], true)
            || preg_match('/[\r\n]/', $GARANCIA_LINK))) {
            return ["email_allapot" => "hiba", "email_uzenet" => "Érvényes http:// vagy https:// garancialinket adj meg a garancia_config.php fájlban."];
        }

        if (!is_string($EMAIL_FELADO) || !filter_var($EMAIL_FELADO, FILTER_VALIDATE_EMAIL)) {
            return ["email_allapot" => "hiba", "email_uzenet" => "Az email_config.php fájlban állítsd be a feladó e-mail-címét."];
        }
        if (!function_exists("mail")) {
            return ["email_allapot" => "hiba", "email_uzenet" => "A tárhelyen nem érhető el a PHP levélküldése."];
        }
        if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
            return ["email_allapot" => "hiba", "email_uzenet" => "A címzett e-mail-címe hibás."];
        }

        $targy = "Használati utasítás";
        $szoveg = "Köszönjük, hogy minket választott!\r\n\r\n"
                . "Kávégépe online használati utasítását az alábbi weboldalon találja:\r\n"
                . $UTASITAS_LINK . "\r\n\r\n";
        if ($GARANCIA_LINK !== "") {
            $targy = "Használati utasítás és garanciális dokumentum";
            $szoveg .= "Garanciális dokumentumát az alábbi linken találja:\r\n"
                     . $GARANCIA_LINK . "\r\n\r\n";
        }
        $szoveg .= "Üdvözlettel:\r\n"
                 . $EMAIL_FELADO_NEV . "\r\n";

        $fejlecek = "MIME-Version: 1.0\r\n"
                  . "Content-Type: text/plain; charset=UTF-8\r\n"
                  . "Content-Transfer-Encoding: quoted-printable\r\n"
                  . "From: =?UTF-8?B?" . base64_encode($EMAIL_FELADO_NEV) . "?= <" . $EMAIL_FELADO . ">\r\n"
                  . "Reply-To: " . $EMAIL_FELADO;

        $atadva = @mail(
            $email,
            "=?UTF-8?B?" . base64_encode($targy) . "?=",
            quoted_printable_encode($szoveg),
            $fejlecek
        );
        if ($atadva) {
            return ["email_allapot" => "atadva", "email_uzenet" => "A levelezőrendszer átvette a levelet küldésre."];
        }
        return ["email_allapot" => "hiba", "email_uzenet" => "A tárhely nem fogadta el a levelet. Ellenőrizd a feladót és a tárhely levélküldési beállítását."];
    } catch (Throwable $e) {
        return ["email_allapot" => "hiba", "email_uzenet" => "Nem sikerült átadni a levelet a levelezőrendszernek."];
    }
}

function email_kuldes_valasz($email, $kuldes) {
    if (!$kuldes) {
        return ["email_allapot" => "nem_kert", "email_uzenet" => ""];
    }
    return hasznalati_utasitas_kuldes($email);
}
