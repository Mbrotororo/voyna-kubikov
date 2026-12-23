#!/bin/bash
# полный прогон полёта: код, зал, сторона, помощник полёта. Дальше запускаются свои сценарии
cd "$(dirname "$0")"; ./go.sh | head -2; ./lua.sh t_noround.luau Server >/dev/null; ./lua.sh t_hall.luau Client >/dev/null; ./lua.sh t_red.luau Client; ./lua.sh t_fly.luau Client
