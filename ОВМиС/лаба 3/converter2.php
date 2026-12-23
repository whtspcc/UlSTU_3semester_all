<?php

function readText(string $text): string
{
    echo $text;
    return trim(fgets(STDIN));
}

function readSystem(string $text): int
{
    while (true) {
       $system = readText($text);

        if (ctype_digit($system)) {
            $system = (int)$system;

            if ($system >= 2 && $system <= 16) {
                return $system;
            }
        }

        echo "Ошибка: введите целое число от 2 до 16.\n";
    }
}

function getNumber(string $text, int $system, int $maximum): ?int
{
    $negative = false;

    if ($text != '') {
        if ($text[0] == '-') {
            $negative = true;
            $text = substr($text, 1);
        } elseif ($text[0] == '+') {
            $text = substr($text, 1);
        }
    }

    if ($text == '') {
        return null;
    }

    $digits = '0123456789ABCDEF';
    $number = 0;
    $text = strtoupper($text);

    for ($i = 0; $i < strlen($text); $i++) {
        $digit = strpos($digits, $text[$i]);

        if ($digit === false || $digit >= $system) {
            return null;
        }

        if ($number > intdiv($maximum - $digit, $system)) {
            return null;
        }

        $number = $number * $system + $digit;
    }

    if ($negative) {
        return -$number;
    }

    return $number;
}

function showBinary(int $number): void
{
    $absolute = abs($number);
    $binary = decbin($absolute);

    if ($number < 0) {
        echo "Двоичная запись: -" . $binary . "\n";
    } else {
        echo "Двоичная запись: " . $binary . "\n";
    }

    $size = 32;
    $sizes = [4, 8, 16, 32];

    for ($i = 0; $i < count($sizes); $i++) {
        if (strlen($binary) < $sizes[$i]) {
            $size = $sizes[$i];
            break;
        }
    }

    $code = str_pad($binary, $size - 1, '0', STR_PAD_LEFT);

    if ($number < 0) {
        $code = '1' . $code;
    } else {
        $code = '0' . $code;
    }

    $result = '';

    for ($i = 0; $i < strlen($code); $i++) {
        if ($i > 0 && $i % 4 == 0) {
            $result .= ' ';
        }

        $result .= $code[$i];
    }

    echo "Прямой код (" . $size . " бит): ПК " . $result . "\n";
}

$fromSystem = readSystem("Введите исходную систему счисления (2-16): ");
$toSystem = readSystem("Введите конечную систему счисления (2-16): ");

if ($toSystem == 2) {
    $maximum = 2 ** 31 - 1;
} else {
    $maximum = PHP_INT_MAX;
}

while (true) {
    $text = readText("Введите число в исходной системе счисления: ");
    $number = getNumber($text, $fromSystem, $maximum);

    if ($number !== null) {
        break;
    }

    echo "Ошибка: число некорректно для системы счисления " . $fromSystem;
    echo " или выходит за допустимый диапазон. Попробуйте снова.\n";
}

echo "\n";

if ($toSystem == 2) {
    showBinary($number);
} else {
    $result = strtoupper(base_convert((string)abs($number), 10, $toSystem));

    if ($number < 0) {
        echo "Результат: -" . $result . "\n";
    } else {
        echo "Результат: " . $result . "\n";
    }
}