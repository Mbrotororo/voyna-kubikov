#!/bin/bash
# ошибки из игры без шума про картинки
cd "$(dirname "$0")"; echo 'local r=game.ReplicatedStorage:FindFirstChild("Журнал") return r and r.Value or "нет журнала"' > _e.luau; ./lua.sh _e.luau Client | tail -40 | cut -c1-400
