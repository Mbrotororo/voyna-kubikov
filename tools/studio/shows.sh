#!/bin/bash
# shows.sh T90M M1A2 ...: снять несколько машин подряд, листы в shots/m_ИМЯ.jpg
cd "$(dirname "$0")"; for n in "$@"; do echo "$n: $(./show.sh $n ../../shots/m_$n.jpg | tail -1)"; done
