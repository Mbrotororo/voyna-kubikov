#!/bin/bash
# city.sh [имена]: одинаковые снимки мегаполиса в shots/_t_city_*.jpg, потом: cd shots; python _six.py city _q_city.jpg
cd "$(dirname "$0")"; ./st.sh start_stop_play '{"is_start":false}' >/dev/null
echo "workspace:SetAttribute('map','city') return 1" > _mm.luau; ./lua.sh _mm.luau Edit >/dev/null
./go.sh | tail -1; ./lua.sh t_noround.luau Server >/dev/null; ./lua.sh t_hall.luau Client >/dev/null; ./lua.sh t_red.luau Client >/dev/null
[ -n "$1" ] && only=" $1 " || only=""
shoot() { [ -z "$only" ] || [[ "$only" == *" $1 "* ]] && ./tour.sh city $1 "$2"; }
shoot base "0 6 30 0 20 -200"
shoot land "300 220 700 0 60 -200"
shoot rock "2300 5 40 2100 14 -60"
shoot point "-3700 60 40 -3300 20 300"
shoot top "2600 420 2600 1500 0 1500"
shoot far "-1400 14 -900 -1100 24 -700"
./cam.sh off >/dev/null
