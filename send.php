<?php
// Приём заявок с сайта: письмо на почту менеджера.
// Адрес получателя хранится в config.php рядом (его нет в репозитории): см. config.sample.php
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');

function out($ok, $code = 200) { http_response_code($code); echo json_encode(['ok' => $ok]); exit; }

if ($_SERVER['REQUEST_METHOD'] !== 'POST') out(false, 405);
$cfg = __DIR__ . '/config.php';
if (!is_file($cfg)) out(false, 500);
require $cfg; // задаёт $TO и $FROM, по желанию $TG_TOKEN и $TG_CHAT

$raw = file_get_contents('php://input', false, null, 0, 20000);
$d = json_decode($raw, true);
if (!is_array($d)) out(false, 400);
if (!empty($d['website'])) out(true); // ловушка для ботов: делаем вид, что всё хорошо

// не чаще одной заявки в 20 секунд с одного адреса
$ip = $_SERVER['REMOTE_ADDR'] ?? '0';
$lock = sys_get_temp_dir() . '/sp_' . md5($ip);
if (is_file($lock) && time() - filemtime($lock) < 20) out(false, 429);
@touch($lock);

$clean = function ($s, $n) {
    $s = is_string($s) ? $s : '';
    $s = preg_replace('/[\r\n\t]+/u', ' ', $s);
    return function_exists('mb_substr') ? mb_substr(trim($s), 0, $n) : substr(trim($s), 0, $n);
};
$name = $clean($d['name'] ?? '', 80);
$phone = $clean($d['phone'] ?? '', 30);
$comment = $clean($d['comment'] ?? '', 600);
if (($d['type'] ?? '') === 'wholesale') { $raw = (string)($d['comment'] ?? ''); $comment = trim(function_exists('mb_substr') ? mb_substr($raw, 0, 3000) : substr($raw, 0, 3000)); }
if ($name === '' || !preg_match('/^[0-9+()\s-]{6,30}$/', $phone)) out(false, 400);
$type = $d['type'] ?? '';
$wholesale = ($type === 'wholesale');
$request = ($type === 'request');
$company = $clean($d['company'] ?? '', 120);

$lines = [];
$sum = 0;
foreach (array_slice((array)($d['items'] ?? []), 0, 100) as $it) {
    $n = $clean($it['n'] ?? '', 200);
    $q = max(1, (int)($it['q'] ?? 1));
    $p = max(0, (int)($it['p'] ?? 0));
    if ($n === '') continue;
    $sum += $p * $q;
    $lines[] = "• $n — $q шт." . ($p ? " × " . number_format($p, 0, '', ' ') . " ₸" : '');
}
if (!$lines && !$wholesale && !$request) out(false, 400);

if ($request) {
    $body = "Заявка с сайта StroyPrice (вопрос или обратный звонок)\n\nИмя: $name\nТелефон: $phone\n"
          . ($comment !== '' ? "Вопрос: $comment\n" : '');
} elseif ($wholesale) {
    $kind = $clean($d['kind'] ?? '', 60);
    $email = $clean($d['email'] ?? '', 120);
    $address = $clean($d['address'] ?? '', 200);
    $body = "Запрос коммерческого предложения (StroyPrice)\n\nИмя: $name\nОрганизация: $company" . ($kind !== '' ? " ($kind)" : '') . "\nТелефон: $phone\n"
          . ($email !== '' ? "Почта: $email\n" : '')
          . ($address !== '' ? "Адрес доставки: $address\n" : '')
          . ($comment !== '' ? "\nСписок материалов:\n$comment\n" : '');
} else {
    $body = "Новая заявка с сайта StroyPrice\n\nИмя: $name\nТелефон: $phone\n"
          . ($comment !== '' ? "Комментарий: $comment\n" : '')
          . "\nТовары:\n" . implode("\n", $lines)
          . "\n\nИтого: " . number_format($sum, 0, '', ' ') . " ₸\n";
}

$headers = "From: StroyPrice <$FROM>\r\nContent-Type: text/plain; charset=UTF-8\r\n";
$ok = mail($TO, '=?UTF-8?B?' . base64_encode(($wholesale ? "Запрос КП: " : ($request ? "Обратный звонок: " : "Заявка с сайта: ")) . "$name, $phone") . '?=', $body, $headers);
// по желанию: дублируем заявку в Telegram (бот создаётся в @BotFather)
$tg = false;
if (!empty($TG_TOKEN) && !empty($TG_CHAT)) {
    $ctx = stream_context_create(['http' => [
        'method' => 'POST', 'timeout' => 6,
        'header' => "Content-Type: application/x-www-form-urlencoded\r\n",
        'content' => http_build_query(['chat_id' => $TG_CHAT, 'text' => $body]),
    ]]);
    $tg = @file_get_contents("https://api.telegram.org/bot{$TG_TOKEN}/sendMessage", false, $ctx) !== false;
}
out((bool)($ok || $tg), ($ok || $tg) ? 200 : 500);
