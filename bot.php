<?php
// Telegram-бот StroyPrice: отвечает на частые вопросы, принимает заявки и пересылает их на почту.
// Работает через вебхук: Telegram сам вызывает этот файл. Токен и секрет лежат в config.php (в репозитории их нет).
// Настройка на сервере: bash tools/bot_setup.sh

header('Content-Type: application/json; charset=utf-8');

$cfg = __DIR__ . '/config.php';
if (!is_file($cfg)) { http_response_code(500); exit; }
require $cfg; // $TO, $FROM, $BOT_TOKEN, $BOT_SECRET, по желанию $BOT_API

if (empty($BOT_TOKEN) || empty($BOT_SECRET)) { http_response_code(503); exit; }
$got = $_SERVER['HTTP_X_TELEGRAM_BOT_API_SECRET_TOKEN'] ?? '';
if (!hash_equals($BOT_SECRET, $got)) { http_response_code(403); exit; }

$update = json_decode(file_get_contents('php://input', false, null, 0, 100000), true);
if (!is_array($update) || empty($update['message'])) { echo '{}'; exit; }
$m = $update['message'];
if (($m['chat']['type'] ?? '') !== 'private') { echo '{}'; exit; }
$chat = (int)$m['chat']['id'];
$text = trim((string)($m['text'] ?? ''));
$contactPhone = $m['contact']['phone_number'] ?? '';
$user = trim(($m['from']['first_name'] ?? '') . ' ' . ($m['from']['last_name'] ?? ''));
$uname = isset($m['from']['username']) ? '@' . $m['from']['username'] : '(без username)';

const SITE = 'https://stroyprice.kz';
const PHONE = '+7 771 721 00 90';
const WA = 'https://wa.me/77717210090';

// ---------- вспомогательные функции ----------
function tg($method, $params) {
    global $BOT_TOKEN, $BOT_API;
    $base = !empty($BOT_API) ? $BOT_API : 'https://api.telegram.org';
    $ctx = stream_context_create(['http' => [
        'method' => 'POST', 'timeout' => 8,
        'header' => "Content-Type: application/json\r\n",
        'content' => json_encode($params, JSON_UNESCAPED_UNICODE),
    ]]);
    return @file_get_contents("$base/bot$BOT_TOKEN/$method", false, $ctx);
}
function say($chat, $text, $markup = null) {
    $p = ['chat_id' => $chat, 'text' => $text, 'disable_web_page_preview' => true];
    if ($markup) $p['reply_markup'] = $markup;
    tg('sendMessage', $p);
}
function menu() {
    return ['keyboard' => [
        [['text' => 'Оставить заявку'], ['text' => 'Рассчитать расход']],
        [['text' => 'Оптовикам'], ['text' => 'Доставка и оплата']],
        [['text' => 'Контакты'], ['text' => 'Каталог на сайте']],
    ], 'resize_keyboard' => true];
}
function clean($s, $n = 500) {
    $s = preg_replace('/[\r\t]+/u', ' ', (string)$s);
    $s = function_exists('mb_substr') ? mb_substr(trim($s), 0, $n) : substr(trim($s), 0, $n);
    return $s;
}
function oneLine($s) { return preg_replace('/\s+/u', ' ', $s); }
function sendMail($subject, $body) {
    global $TO, $FROM;
    $headers = "From: StroyPrice Bot <$FROM>\r\nContent-Type: text/plain; charset=UTF-8\r\n";
    return mail($TO, '=?UTF-8?B?' . base64_encode(oneLine($subject)) . '?=', $body, $headers);
}

// ---------- расчёт расхода (те же значения, что в калькуляторе на сайте) ----------
// ключ => [название, расход на 1 м² на 1 мм слоя, нужна толщина, единица, типовая упаковка, толщина по умолчанию, подборка на сайте]
$MAT = [
    'Клей для плитки'        => [1.6, true,  'кг', 25, 3,  'kley-dlya-plitki'],
    'Шпатлёвка'              => [1.0, true,  'кг', 25, 2,  'shpatlevki'],
    'Гипсовая штукатурка'    => [0.9, true,  'кг', 30, 10, 'shtukaturki'],
    'Цементная штукатурка'   => [1.6, true,  'кг', 25, 15, 'shtukaturki'],
    'Наливной пол'           => [1.7, true,  'кг', 25, 5,  'nalivnye-poly'],
    'Затирка для швов'       => [0.4, false, 'кг', 2,  1,  'zatirki'],
    'Краска для стен'        => [0.25, false, 'кг', 14, 1, 'kraski-dlya-sten'],
    'Грунтовка'              => [0.15, false, 'л', 10, 1,  'gruntovki'],
];
function num($s) { return preg_match('/\d+(?:[.,]\d+)?/', (string)$s, $m) ? (float)str_replace(',', '.', $m[0]) : 0.0; }
function calcText($name, $mat, $area, $thick) {
    list($rate, $needT, $unit, $pack, $defT, $slug) = $mat;
    $t = $needT ? $thick : 1;
    $need = $area * $t * $rate;
    $withRes = $need * 1.1;
    $packs = (int)ceil($withRes / $pack);
    $fmt = function ($x) { return rtrim(rtrim(number_format($x, 1, ',', ' '), '0'), ','); };
    return "$name, площадь " . $fmt($area) . " м²" . ($needT ? ", слой " . $fmt($thick) . " мм" : '') . ":\n"
         . "Нужно по расчёту: " . $fmt($need) . " $unit\n"
         . "С запасом 10%: " . $fmt($withRes) . " $unit, это около $packs уп. по $pack $unit.\n\n"
         . "Товары: " . SITE . "/podbor/$slug/\nКалькулятор: " . SITE . "/calc.html\n"
         . "Расчёт ориентировочный, точный расход указан на упаковке. Нажмите «Оставить заявку», и менеджер подготовит цену.";
}
function guessMaterial($low) {
    if (preg_match('/штукатур/u', $low)) return preg_match('/цемент/u', $low) ? 'Цементная штукатурка' : 'Гипсовая штукатурка';
    if (preg_match('/шпатл|шпакл/u', $low)) return 'Шпатлёвка';
    if (preg_match('/плитк|кафел|керамогранит/u', $low) && preg_match('/клей|клеи|уклад|положить/u', $low)) return 'Клей для плитки';
    if (preg_match('/наливн|нивелир|стяжк/u', $low)) return 'Наливной пол';
    if (preg_match('/затирк/u', $low)) return 'Затирка для швов';
    if (preg_match('/краск|покрас/u', $low)) return 'Краска для стен';
    if (preg_match('/грунт/u', $low)) return 'Грунтовка';
    return '';
}

// ---------- состояние диалога ----------
$dir = is_dir('/var/lib/stroyprice-bot') ? '/var/lib/stroyprice-bot' : sys_get_temp_dir();
$file = "$dir/chat_$chat.json";
$st = is_file($file) ? (json_decode(file_get_contents($file), true) ?: []) : [];
$st += ['flow' => '', 'step' => 0, 'data' => [], 'sent' => []];
function saveState($file, $st) { file_put_contents($file, json_encode($st, JSON_UNESCAPED_UNICODE), LOCK_EX); }
function resetFlow(&$st) { $st['flow'] = ''; $st['step'] = 0; $st['data'] = []; }

// не больше 10 писем в час с одного чата
$now = time();
$st['sent'] = array_values(array_filter($st['sent'], function ($t) use ($now) { return $now - $t < 3600; }));
$limit = count($st['sent']) >= 10;

// сценарии: шаги и вопросы
$flows = [
    'request'   => ['name' => 'Как вас зовут?', 'phone' => 'Ваш телефон? Можно написать номер или нажать кнопку ниже.', 'text' => 'Что нужно? Напишите товар, объём или вопрос.'],
    'wholesale' => ['name' => 'Как вас зовут?', 'company' => 'Название организации?', 'phone' => 'Ваш телефон? Можно написать номер или нажать кнопку ниже.', 'text' => 'Что нужно и в каком объёме?'],
];
$phoneKb = ['keyboard' => [[['text' => 'Отправить мой номер', 'request_contact' => true]], [['text' => 'Отмена']]], 'resize_keyboard' => true];
$cancelKb = ['keyboard' => [[['text' => 'Отмена']]], 'resize_keyboard' => true];

function askStep($chat, $flows, $st, $phoneKb, $cancelKb) {
    $keys = array_keys($flows[$st['flow']]);
    $key = $keys[$st['step']];
    say($chat, $flows[$st['flow']][$key], $key === 'phone' ? $phoneKb : $cancelKb);
}

function startFlow($chat, $flow, &$st, $file, $flows, $phoneKb, $cancelKb) {
    $st['flow'] = $flow; $st['step'] = 0; $st['data'] = [];
    saveState($file, $st);
    askStep($chat, $flows, $st, $phoneKb, $cancelKb);
}

$low = function_exists('mb_strtolower') ? mb_strtolower($text) : strtolower($text);

// ---------- команды и кнопки меню ----------
if ($low === '/start' || $low === '/help' || $low === 'меню') {
    resetFlow($st); saveState($file, $st);
    say($chat, "Здравствуйте! Это бот магазина строительных материалов StroyPrice.\nЯ отвечу на частые вопросы и передам вашу заявку менеджеру. Выберите пункт меню или просто напишите вопрос.", menu());
    echo '{}'; exit;
}
if ($low === '/cancel' || $low === 'отмена') {
    resetFlow($st); saveState($file, $st);
    say($chat, 'Хорошо, отменил. Чем ещё помочь?', menu());
    echo '{}'; exit;
}
if ($low === 'рассчитать расход') {
    $st['flow'] = 'calc'; $st['step'] = 0; $st['data'] = []; saveState($file, $st);
    $rows = []; $names = array_keys($MAT);
    foreach (array_chunk($names, 2) as $pair) { $rows[] = array_map(function ($n) { return ['text' => $n]; }, $pair); }
    $rows[] = [['text' => 'Отмена']];
    say($chat, 'Что считаем? Выберите материал.', ['keyboard' => $rows, 'resize_keyboard' => true]);
    echo '{}'; exit;
}
if ($st['flow'] === 'calc') {
    if ($st['step'] === 0) {
        $key = '';
        foreach ($MAT as $n => $v) { if (mb_strtolower($n) === $low) $key = $n; }
        if ($key === '') { say($chat, 'Выберите материал кнопкой ниже.'); echo '{}'; exit; }
        $st['data']['mat'] = $key; $st['step'] = 1; saveState($file, $st);
        say($chat, 'Какая площадь, м²? Напишите число, например 40.', $cancelKb); echo '{}'; exit;
    }
    if ($st['step'] === 1) {
        $area = num($text);
        if ($area <= 0 || $area > 100000) { say($chat, 'Напишите площадь числом, например 40.', $cancelKb); echo '{}'; exit; }
        $st['data']['area'] = $area; $mat = $MAT[$st['data']['mat']];
        if ($mat[1]) {
            $st['step'] = 2; saveState($file, $st);
            say($chat, 'Какая толщина слоя, мм? Например ' . $mat[4] . '.', $cancelKb); echo '{}'; exit;
        }
        say($chat, calcText($st['data']['mat'], $mat, $area, 1), menu());
        resetFlow($st); saveState($file, $st); echo '{}'; exit;
    }
    if ($st['step'] === 2) {
        $t = num($text);
        if ($t <= 0 || $t > 500) { say($chat, 'Напишите толщину числом в мм, например 5.', $cancelKb); echo '{}'; exit; }
        say($chat, calcText($st['data']['mat'], $MAT[$st['data']['mat']], $st['data']['area'], $t), menu());
        resetFlow($st); saveState($file, $st); echo '{}'; exit;
    }
}
if ($low === 'оставить заявку') { startFlow($chat, 'request', $st, $file, $flows, $phoneKb, $cancelKb); echo '{}'; exit; }
if ($low === 'оптовикам') {
    say($chat, "Для оптовых заказов цена зависит от объёма. Оставьте запрос, и менеджер назовёт условия. Подробнее: " . SITE . "/wholesale.html");
    startFlow($chat, 'wholesale', $st, $file, $flows, $phoneKb, $cancelKb); echo '{}'; exit;
}
if ($low === 'контакты') {
    say($chat, "Телефон и WhatsApp: " . PHONE . "\nWhatsApp: " . WA . "\nСайт: " . SITE . "\nРежим работы: ежедневно 9:00–18:00", menu());
    echo '{}'; exit;
}
if ($low === 'доставка и оплата') {
    say($chat, "Доставка по Алматы и области. Стоимость зависит от веса заказа и адреса, менеджер назовёт её при подтверждении.\nОплата: наличными при самовывозе, банковской картой, для организаций по счёту (с договором, накладной и счёт-фактурой).", menu());
    echo '{}'; exit;
}
if ($low === 'каталог на сайте') {
    say($chat, 'Весь каталог на сайте:', ['inline_keyboard' => [[['text' => 'Открыть каталог', 'url' => SITE . '/catalog.html']]]]);
    echo '{}'; exit;
}

// ---------- шаги сценария ----------
if ($st['flow'] !== '' && isset($flows[$st['flow']])) {
    $keys = array_keys($flows[$st['flow']]);
    $key = $keys[$st['step']] ?? '';
    $val = $key === 'phone' ? ($contactPhone !== '' ? $contactPhone : $text) : $text;
    $val = clean($val, $key === 'text' ? 800 : 120);
    if ($val === '') { askStep($chat, $flows, $st, $phoneKb, $cancelKb); echo '{}'; exit; }
    if ($key === 'phone' && !preg_match('/^[0-9+()\s-]{6,30}$/', $val)) {
        say($chat, 'Не похоже на номер телефона. Напишите его в формате +7 700 000 00 00 или нажмите кнопку.', $phoneKb);
        echo '{}'; exit;
    }
    $st['data'][$key] = $val;
    $st['step']++;
    if ($st['step'] < count($keys)) { saveState($file, $st); askStep($chat, $flows, $st, $phoneKb, $cancelKb); echo '{}'; exit; }
    // сценарий закончен: отправляем письмо
    $d = $st['data'];
    $wholesale = $st['flow'] === 'wholesale';
    if ($limit) {
        say($chat, 'Вы отправили много заявок за час. Пожалуйста, позвоните нам: ' . PHONE, menu());
    } else {
        $body = ($wholesale ? "Запрос оптового предложения из Telegram-бота\n\n" : "Заявка из Telegram-бота\n\n")
              . "Имя: {$d['name']}\n" . ($wholesale ? "Организация: {$d['company']}\n" : '')
              . "Телефон: {$d['phone']}\n" . ($wholesale ? "Что нужно: " : "Сообщение: ") . "{$d['text']}\n\n"
              . "Telegram: $uname (id $chat)\n";
        $ok = sendMail(($wholesale ? 'Оптовый запрос (Telegram): ' : 'Заявка (Telegram): ') . $d['name'] . ', ' . $d['phone'], $body);
        $st['sent'][] = $now;
        say($chat, $ok ? "Спасибо, {$d['name']}! Заявка передана менеджеру, он свяжется с вами." : 'Не удалось передать заявку. Пожалуйста, позвоните: ' . PHONE, menu());
    }
    resetFlow($st); saveState($file, $st);
    echo '{}'; exit;
}

// ---------- свободный текст: ответ на частые вопросы и пересылка менеджеру ----------
if ($text === '' && $contactPhone === '') {
    say($chat, 'Я понимаю только текст. Выберите пункт меню или напишите вопрос.', menu());
    echo '{}'; exit;
}
$autoCalc = '';
if (preg_match('/(\d+(?:[.,]\d+)?)\s*(м2|м²|кв\.?\s*м|квадрат)/u', $low, $mm)) {
    $mk = guessMaterial($low);
    if ($mk !== '' && isset($MAT[$mk])) {
        $area = num($mm[1]);
        if ($area > 0 && $area <= 100000) {
            $autoCalc = calcText($mk, $MAT[$mk], $area, $MAT[$mk][4]);
            if ($MAT[$mk][1]) $autoCalc .= "\n(Толщину слоя взял стандартную: " . $MAT[$mk][4] . " мм. Для другой толщины нажмите «Рассчитать расход».)";
        }
    }
}
$faq = [
    '/доставк|привез|привоз/u' => 'Доставка по Алматы и области. Стоимость зависит от веса и адреса, менеджер назовёт её при подтверждении заказа.',
    '/оплат|карт|наличн|счёт|счет/u' => 'Оплата наличными при самовывозе, банковской картой, организациям по счёту (договор, накладная, счёт-фактура).',
    '/график|время работы|работаете|часы работы|до скольки/u' => 'Работаем ежедневно с 9:00 до 18:00.',
    '/телефон|номер|позвонить|связаться/u' => 'Звоните или пишите в WhatsApp: ' . PHONE,
    '/опт|оптов/u' => 'Для оптовых заказов цена зависит от объёма. Нажмите «Оптовикам» в меню, и менеджер назовёт условия.',
    '/цена|стоит|сколько|прайс|стоимость/u' => 'Цены указаны в каталоге на сайте: ' . SITE . '/catalog.html . Точную цену и наличие подтвердит менеджер.',
];
$answer = '';
foreach ($faq as $re => $a) { if (preg_match($re, $low)) { $answer = $a; break; } }

if (!$limit) {
    $body = "Сообщение из Telegram-бота\n\nОт: " . ($user !== '' ? $user : '(имя не указано)') . " $uname (id $chat)\n"
          . ($contactPhone !== '' ? "Телефон: $contactPhone\n" : '')
          . "\nТекст:\n" . clean($text, 1500) . "\n";
    sendMail('Вопрос (Telegram): ' . clean($user ?: $uname, 60), $body);
    $st['sent'][] = $now;
}
saveState($file, $st);
say($chat, ($autoCalc !== '' ? $autoCalc . "\n\n" : ($answer !== '' ? $answer . "\n\n" : '')) . 'Я передал ваше сообщение менеджеру. Чтобы он мог перезвонить, нажмите «Оставить заявку» и оставьте номер.', menu());
echo '{}';
