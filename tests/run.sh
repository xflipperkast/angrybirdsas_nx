#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cc -std=gnu11 -Wall -Wextra -Werror -fsanitize=undefined selection.c -o "$tmp/test"
(cd "$tmp" && ./test)
