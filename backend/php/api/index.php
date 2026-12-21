<?php
declare(strict_types=1);
require __DIR__ . '/../config.php';

/**
 * PHP ağ geçidi: tarayıcı -> PHP -> FastAPI
 * Kullanım:  /php/api/index.php/bootstrap
 *            /php/api/index.php/sikayetler/12/durum
 */
header('Content-Type: application/json; charset=utf-8');

function fail(int $code, string $msg): never {
    http_response_code($code);
    echo json_encode(['detail' => $msg], JSON_UNESCAPED_UNICODE);
    exit;
}

$path = $_SERVER['PATH_INFO'] ?? '';
$allowed = false;
foreach (ALLOWED_PREFIXES as $p) {
    if ($path === $p || str_starts_with($path, $p . '/')) { $allowed = true; break; }
}
if (!$allowed || str_contains($path, '..')) fail(404, 'Geçersiz yol.');

$method = $_SERVER['REQUEST_METHOD'];
if (!in_array($method, ['GET', 'POST', 'PATCH'], true)) fail(405, 'Method desteklenmiyor.');

$url = FASTAPI_URL . $path;
if (!empty($_SERVER['QUERY_STRING'])) $url .= '?' . $_SERVER['QUERY_STRING'];

$headers = ['Content-Type: application/json', 'Accept: application/json'];
if (isset($_SERVER['HTTP_X_USER_ID'])) {
    $headers[] = 'X-User-Id: ' . (int)$_SERVER['HTTP_X_USER_ID'];
}

$ch = curl_init($url);
curl_setopt_array($ch, [
    CURLOPT_CUSTOMREQUEST  => $method,
    CURLOPT_HTTPHEADER     => $headers,
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT        => 15,
]);
if ($method !== 'GET') {
    curl_setopt($ch, CURLOPT_POSTFIELDS, file_get_contents('php://input'));
}

$body = curl_exec($ch);
if ($body === false) fail(502, 'API sunucusuna ulaşılamadı.');
$status = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
curl_close($ch);

http_response_code($status);
echo $body;
