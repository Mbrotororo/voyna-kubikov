#!/bin/bash
# prof.sh [ждать секунд] [кадров] [код перед ожиданием] [порог, с]: самые долгие кадры у игрока и чем они заняты (prof.luau)
cd "$(dirname "$0")"; W=${1:-4} N=${2:-8} B=${3:-} L=${4:-0.08} python - <<'P'
import os
s=open('prof.luau',encoding='utf-8').read().replace('%WAIT%',os.environ['W']).replace('%TOP%',os.environ['N']).replace('%BEFORE%',os.environ['B']).replace('%LIMIT%',os.environ['L'])
open('_prof.luau','w',encoding='utf-8',newline='\n').write(s)
P
./lua.sh _prof.luau Client
