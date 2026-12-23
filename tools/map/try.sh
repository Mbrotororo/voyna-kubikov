#!/bin/bash
# try.sh имя.jpg модель:вариант ... [snow] [low]: картинка в shots
cd "$(dirname "$0")"; n=$1; shift
"${BLENDER:-../../../blender/blender-5.2.6-windows-x64/blender.exe}" -b --factory-startup -P try.py -- "$(cygpath -m "$PWD/../../shots")/$n" "$@" 2>&1 | grep -iE "error|Traceback|File |треуг" | tail -12
