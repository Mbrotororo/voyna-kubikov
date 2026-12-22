#!/bin/bash
# blender.sh скрипт.py аргументы: Blender без окна
exec "/c/Program Files/Blender Foundation/Blender 4.5/blender.exe" -b --factory-startup -P "$1" -- "${@:2}"
