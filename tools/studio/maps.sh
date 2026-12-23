#!/bin/bash
# maps.sh карта: одинаковые снимки карты для сравнения (земля, база, город, сверху, даль) в shots/_t_<карта>_*.jpg
cd "$(dirname "$0")"; k=$1
./st.sh start_stop_play '{"is_start":false}' >/dev/null
echo "workspace:SetAttribute('map','$k') return 1" > _mm.luau; ./lua.sh _mm.luau Edit >/dev/null
./go.sh | tail -1; ./lua.sh t_noround.luau Server >/dev/null; ./lua.sh t_hall.luau Client >/dev/null; ./lua.sh t_red.luau Client >/dev/null
[ -n "$2" ] && only=" $2 " || only=""
shoot() { [ -z "$only" ] || [[ "$only" == *" $1 "* ]] && ./tour.sh $k $1 "$2"; }
shoot base "-7250 14 120 -7560 8 -80"
shoot land "-5200 7 300 -4600 4 0"
shoot rock "-4200 6 -1200 -4150 3 -1240"
shoot point "-3420 26 -2560 -3300 6 -2500"
shoot top "-3000 420 1500 -2400 0 1100"
shoot far "-3000 90 -900 2000 30 -400"
./cam.sh off >/dev/null
