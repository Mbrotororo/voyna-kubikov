#!/bin/bash
# полный прогон полёта: код, зал, сторона, помощник полёта. Дальше запускаются свои сценарии
cd "$(dirname "$0")"; ./go.sh | head -2; ./lua.sh _nr.luau Server >/dev/null; ./lua.sh _w.luau Client >/dev/null; ./lua.sh _red.luau Client; ./lua.sh _fl.luau Client
