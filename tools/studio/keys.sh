#!/bin/bash
# настоящие нажатия в игре: keys.sh E          нажать и отпустить клавишу
#                           keys.sh =W 1.5     зажать клавишу на полторы секунды
#                           keys.sh @600,250   щёлкнуть мышью в точке снимка cap.sh (полоска Roblox сверху 57 точек)
#                           keys.sh +right | -right   зажать, отпустить кнопку мыши (left, right)
cd "$(dirname "$0")"
case "$1" in
	+*) a='[{"action":"moveTo","x":600,"y":250},{"action":"mouseButtonDown","mouse_button":"'${1:1}'"}]'; t=user_mouse_input;;
	-*) a='[{"action":"moveTo","x":600,"y":250},{"action":"mouseButtonUp","mouse_button":"'${1:1}'"}]'; t=user_mouse_input;;
	=*) a='[{"action":"keyDown","key_code":"'${1:1}'"},{"action":"wait","wait_time_ms":'$(python -c "print(int(float('${2:-1}')*1000))")'},{"action":"keyUp","key_code":"'${1:1}'"}]'; t=user_keyboard_input;;
	@*) p=${1:1}; a='[{"action":"moveTo","x":'${p%,*}',"y":'$((${p#*,}-57))'},{"action":"mouseButtonClick","mouse_button":"left"}]'; t=user_mouse_input;;
	*) a='[{"action":"keyPress","key_code":"'$1'"}]'; t=user_keyboard_input;;
esac
./st.sh $t '{"datamodel_type":"Client","actions":'"$a"'}' | tail -2 | cut -c1-240
