<?php

header("Content-Type: application/json; charset=utf-8");
header("Cache-Control: no-store");

$API_KULCS = "YOUR_API_KEY";
$kulcs = $_SERVER["HTTP_X_API_KEY"] ?? "";

if ($API_KULCS === "YOUR_API_KEY" || $kulcs === "" || !hash_equals($API_KULCS, $kulcs)) {
    http_response_code(401);
    echo json_encode(["ok" => false, "error" => "Érvénytelen API-kulcs."], JSON_UNESCAPED_UNICODE);
    exit;
}
