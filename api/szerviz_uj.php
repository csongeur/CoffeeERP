<?php

require "auth.php";
require "db.php";

$adat = json_decode(
    file_get_contents("php://input"),
    true
);

if (!$adat) {
    http_response_code(400);

    echo json_encode([
        "ok" => false,
        "error" => "Invalid JSON"
    ]);

    exit;
}

$adat["ar"] = $adat["ar"] === "" ? null : $adat["ar"];

try {

    $stmt = $pdo->prepare("
        INSERT INTO szerviz
        (
            datum,
            azonosito,
            tipus,
            nev,
            telefon,
            ar,
            polchely,
            statusz,
            megjegyzes,
            megjegyzes2,
            email
        )
        VALUES
        (
            :datum,
            :azonosito,
            :tipus,
            :nev,
            :telefon,
            :ar,
            :polchely,
            :statusz,
            :megjegyzes,
            :megjegyzes2,
            :email
        )
    ");

    $stmt->execute([
        ":datum" => $adat["datum"],
        ":azonosito" => $adat["azonosito"],
        ":tipus" => $adat["tipus"],
        ":nev" => $adat["nev"],
        ":telefon" => $adat["telefon"],
        ":ar" => $adat["ar"],
        ":polchely" => $adat["polchely"],
        ":statusz" => $adat["statusz"],
        ":megjegyzes" => $adat["megjegyzes"],
        ":megjegyzes2" => $adat["megjegyzes2"],
        ":email" => $adat["email"]
    ]);

    echo json_encode([
        "ok" => true,
        "id" => $pdo->lastInsertId()
    ]);

} catch (PDOException $e) {

    http_response_code(500);

    echo json_encode([
        "ok" => false,
        "error" => "Database error"
    ]);
}
