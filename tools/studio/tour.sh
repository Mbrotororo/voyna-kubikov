#!/bin/bash
# tour.sh карта имя1 "ox up oz tx up tz" имя2 "..." : снимки карты без интерфейса в shots/_t_<карта>_<имя>.jpg. Игра уже запущена
cd "$(dirname "$0")"; k=$1; shift
while [ $# -gt 1 ]; do ./mapcam.sh $2 >/dev/null; sleep 4.5; ./cap.sh ../../shots/_t_${k}_$1.jpg >/dev/null; shift 2; done
