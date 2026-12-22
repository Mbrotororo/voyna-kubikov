#!/bin/bash
# стоп, залить код, старт, дождаться готовности, показать ошибки
cd "$(dirname "$0")"; ./st.sh start_stop_play '{"is_start":false}' >/dev/null; sleep 0.7; python sync.py | tail -1; ./st.sh start_stop_play '{"is_start":true}' >/dev/null
echo 'local t=os.clock() repeat task.wait(0.1) until workspace:GetAttribute("loaded") and game.Players.LocalPlayer.Character or os.clock()-t>30 return "готово "..tostring(workspace:GetAttribute("ready")).." за "..math.floor((os.clock()-t)*10)/10' > _q.luau; ./lua.sh _q.luau Client | tail -1
./err.sh
