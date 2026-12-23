<?php
// лабораторная 4: арифметика над целыми числами в двоичной системе.
// Всё считается через сложение; вычитание и деление идут через
// обратный и дополнительный коды.

const DIGITS = '0123456789ABCDEF';

function norm(string $m): string {
    $m = ltrim($m, '0');
    return $m === '' ? '0' : $m;
}

function cmpMag(string $a, string $b): int {
    $a = norm($a);
    $b = norm($b);
    if (strlen($a) !== strlen($b)) {
        return strlen($a) < strlen($b) ? -1 : 1;
    }
    $c = strcmp($a, $b);
    if ($c < 0) return -1;
    if ($c > 0) return 1;
    return 0;
}

function addMag(string $a, string $b): string {
    $i = strlen($a) - 1;
    $j = strlen($b) - 1;
    $carry = 0;
    $res = '';
    while ($i >= 0 || $j >= 0 || $carry > 0) {
        $s = $carry;
        if ($i >= 0) $s += (int)$a[$i];
        if ($j >= 0) $s += (int)$b[$j];
        $res = ($s % 2) . $res;
        $carry = intdiv($s, 2);
        $i--;
        $j--;
    }
    return norm($res);
}

function invert(string $s): string {
    return strtr($s, '01', '10');
}

function addFixed(string $a, string $b, int $w): string {
    $a = str_pad($a, $w, '0', STR_PAD_LEFT);
    $b = str_pad($b, $w, '0', STR_PAD_LEFT);
    $carry = 0;
    $res = '';
    for ($i = $w - 1; $i >= 0; $i--) {
        $s = $carry + (int)$a[$i] + (int)$b[$i];
        $res = ($s % 2) . $res;
        $carry = intdiv($s, 2);
    }
    return $res;
}

function toComplement(bool $neg, string $mag, int $w): string {
    $bits = str_pad($mag, $w, '0', STR_PAD_LEFT);
    if (!$neg) {
        return $bits;
    }
    return addFixed(invert($bits), '1', $w);
}

function fromComplement(string $bits): array {
    if ($bits[0] === '0') {
        return array(false, norm($bits));
    }
    $w = strlen($bits);
    return array(true, norm(addFixed(invert($bits), '1', $w)));
}

function subMag(string $a, string $b): string {
    $w = strlen($a) + 1;
    $A = toComplement(false, $a, $w);
    $B = toComplement(true, $b, $w);
    return norm(addFixed($A, $B, $w));
}

function signedAdd(bool $n1, string $m1, bool $n2, string $m2): array {
    $w = max(strlen($m1), strlen($m2)) + 2;
    $A = toComplement($n1, $m1, $w);
    $B = toComplement($n2, $m2, $w);
    $S = addFixed($A, $B, $w);
    list($neg, $mag) = fromComplement($S);
    if ($mag === '0') {
        $neg = false;
    }
    return array($neg, $mag);
}

function mulMag(string $a, string $b): string {
    $res = '0';
    $n = strlen($b);
    for ($i = $n - 1; $i >= 0; $i--) {
        if ($b[$i] === '1') {
            $shift = $n - 1 - $i;
            $res = addMag($res, $a . str_repeat('0', $shift));
        }
    }
    return norm($res);
}

function divMag(string $a, string $b): array {
    $q = '';
    $r = '0';
    for ($i = 0; $i < strlen($a); $i++) {
        $r = norm($r . $a[$i]);
        if (cmpMag($r, $b) >= 0) {
            $r = subMag($r, $b);
            $q .= '1';
        } else {
            $q .= '0';
        }
    }
    return array(norm($q), $r);
}

// системы счисления

function parseNumber(string $s, int $base): ?array {
    $s = strtoupper(trim($s));
    $neg = false;
    if ($s !== '' && ($s[0] === '-' || $s[0] === '+')) {
        $neg = ($s[0] === '-');
        $s = substr($s, 1);
    }
    if ($s === '' || strlen($s) > 100) {
        return null;
    }
    $acc = '0';
    $baseBin = decbin($base);
    for ($i = 0; $i < strlen($s); $i++) {
        $d = strpos(DIGITS, $s[$i]);
        if ($d === false || $d >= $base) {
            return null;
        }
        // acc = acc * base + цифра
        $acc = addMag(mulMag($acc, $baseBin), decbin($d));
    }
    if ($acc === '0') {
        $neg = false;
    }
    return array($neg, $acc);
}

function toBase(string $mag, int $base): string {
    if ($mag === '0') {
        return '0';
    }
    $baseBin = decbin($base);
    $out = '';
    while ($mag !== '0') {
        list($mag, $rem) = divMag($mag, $baseBin);
        $out = DIGITS[bindec($rem)] . $out;
    }
    return $out;
}

function directCode(bool $neg, string $mag): string {
    $total = (int)(ceil((strlen($mag) + 1) / 4) * 4);
    $s = ($neg ? '1' : '0') . str_pad($mag, $total - 1, '0', STR_PAD_LEFT);
    return trim(chunk_split($s, 4, ' '));
}

// ввод с проверкой

function readLineSafe(string $prompt): string {
    echo $prompt;
    $line = fgets(STDIN);
    if ($line === false) {            // конец ввода (Ctrl+Z / Ctrl+D)
        echo "\nВвод завершён.\n";
        exit(1);
    }
    return trim($line);
}

function askBase(): int {
    while (true) {
        $s = readLineSafe("Исходная система счисления (2-16): ");
        if (preg_match('/^\d{1,2}$/', $s)) {
            $b = (int)$s;
            if ($b >= 2 && $b <= 16) {
                return $b;
            }
        }
        echo "Ошибка: нужно целое число от 2 до 16.\n";
    }
}

function askNumber(string $name, int $base): array {
    while (true) {
        $r = parseNumber(readLineSafe($name . " число: "), $base);
        if ($r !== null) {
            return $r;
        }
        echo "Ошибка: допустимы только цифры системы с основанием $base и необязательный знак.\n";
    }
}

function askOp(): string {
    while (true) {
        $s = strtolower(readLineSafe("Операция (+, -, *, /): "));
        if ($s === '+') return '+';
        if ($s === '-') return '-';
        if ($s === '*' || $s === 'x') return '*';
        if ($s === '/' || $s === ':') return '/';
        echo "Ошибка: введите +, -, * или /.\n";
    }
}

// основная программа

$base = askBase();
list($n1, $m1) = askNumber("Первое", $base);
list($n2, $m2) = askNumber("Второе", $base);
$op = askOp();

if ($op === '+') {
    list($neg, $mag) = signedAdd($n1, $m1, $n2, $m2);
} elseif ($op === '-') {
    // a - b = a + (-b)
    list($neg, $mag) = signedAdd($n1, $m1, !$n2, $m2);
} elseif ($op === '*') {
    $mag = mulMag($m1, $m2);
    $neg = ($n1 !== $n2) && $mag !== '0';
} else {
    if ($m2 === '0') {
        echo "Ошибка: деление на ноль.\n";
        exit(1);
    }
    $res = divMag($m1, $m2);          // только целая часть
    $mag = $res[0];
    $neg = ($n1 !== $n2) && $mag !== '0';
}

echo "прямой код: " . directCode($neg, $mag) . "\n";
echo "результат в исходной системе счисления: " . ($neg ? '-' : '') . toBase($mag, $base) . "\n";