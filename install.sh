#!/bin/bash
set -e

TMP_DIR=$(mktemp -d)
trap 'rm -rf "$TMP_DIR"' EXIT

git clone --depth 1 https://github.com "$TMP_DIR"

# Установка для GigaCode (если установлен)
if command -v gigacode &> /dev/null; then
    gigacode extensions uninstall specflow < /dev/null &> /dev/null || true
    echo "y" | gigacode extensions install "$TMP_DIR/.gigacode/extensions/specflow"
fi

# Установка для Qwen Code (если установлен)
if command -v qwen &> /dev/null; then
    qwen extensions uninstall specflow < /dev/null &> /dev/null || true
    echo "y" | qwen extensions install "$TMP_DIR/.qwen/extensions/specflow"
fi

echo "Установка SpecFlow завершена!"
