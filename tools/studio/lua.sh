#!/bin/bash
# lua.sh file.luau [Edit|Server|Client] — выполнить Luau в Studio (можно несколько сразу)
cd "$(dirname "$0")"
A=args_$$.json
python -I -c "import json,sys;json.dump({'code':open(sys.argv[1],encoding='utf-8').read(),'datamodel_type':sys.argv[2]},open(sys.argv[3],'w',encoding='utf-8'),ensure_ascii=False)" "$1" "${2:-Edit}" $A
./st.sh execute_luau @$A; rm -f $A
