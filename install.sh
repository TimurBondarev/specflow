#!/bin/bash
set -e

TMP_DIR=$(mktemp -d)
git clone --depth 1 https://github.com/TimurBondarev/specflow.git "$TMP_DIR"

# Установка для GigaCode (если установлен)
if command -v gigacode &> /dev/null; then
    gigacode extensions install "$TMP_DIR/.gigacode/extensions/specflow"
fi

# Установка для Qwen Code (если установлен)
if command -v qwen &> /dev/null; then
    qwen extensions install "$TMP_DIR/.qwen/extensions/specflow"
fi

rm -rf "$TMP_DIR"
echo "Установка specflow завершена!"
