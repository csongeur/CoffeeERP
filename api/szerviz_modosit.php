<?php

require "auth.php";
require "db.php";

$adat = json_decode(
    file_get_contents("php://input"),
    true
);

if (!$adat || !isset($adat["id"])) {
    http_response_code(400);

    echo json_encode([
        "ok" => false,
        "error" => "Invalid data"
    ]);

    exit;
}

$adat["ar"] = $adat["ar"] === "" ? null : $adat["ar"];

try {

    $stmt = $pdo->prepare("
        UPDATE szerviz SET
            tipus = :tipus,
            nev = :nev,
            telefon = :telefon,
            ar = :ar,
            polchely = :polchely,
            statusz = :statusz,
            megjegyzes = :megjegyzes,
            megjegyzes2 = :megjegyzes2,
            email = :email
        WHERE id = :id
    ");

    $stmt->execute([
        ":tipus" => $adat["tipus"],
        ":nev" => $adat["nev"],
        ":telefon" => $adat["telefon"],
        ":ar" => $adat["ar"],
        ":polchely" => $adat["polchely"],
        ":statusz" => $adat["statusz"],
        ":megjegyzes" => $adat["megjegyzes"],
        ":megjegyzes2" => $adat["megjegyzes2"],
        ":email" => $adat["email"],
        ":id" => $adat["id"]
    ]);

    echo json_encode([
        "ok" => true
    ]);

} catch (PDOException $e) {

    http_response_code(500);

    echo json_encode([
        "ok" => false,
        "error" => "Database error"
    ]);
}
