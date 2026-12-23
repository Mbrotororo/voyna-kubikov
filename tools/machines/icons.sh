#!/bin/bash
# иконки наземной техники одним запуском на машину: v_ общий вид, h_ корпус и t_ башня для схемы, s_ сбоку для ленты. icons.sh файл[:вид] …
cd "$(dirname "$0")/../.."
for q in "$@"; do f=${q%%:*}; k=${q##*:}; bash tools/machines/bl.sh build.py $f icon $k plan $k side | grep -i "иконки\|схема\|error\|Traceback" ; done
