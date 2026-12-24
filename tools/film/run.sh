#!/bin/bash
# run.sh [сцена секунд ожидание ...]: свежая игра и пробы сцен подряд одним листом promo/work/_l.jpg
cd "$(dirname "$0")"; export PYTHONUTF8=1; if [ "$1" = new ]; then shift; ../studio/_solo.sh 2>&1 | grep -v 'Player:Move\|^$' | sed 's/Players\.[A-Za-z0-9_]*/Игрок/' | tail -2; fi
L=""; while [ $# -gt 0 ]; do timeout 45 python shoot.py $1 look $2 P $3 2>&1 | tail -2 | tr '\n' ' '; L="$L $1"; shift 3; done; python sheet.py $L; date +%H:%M:%S
