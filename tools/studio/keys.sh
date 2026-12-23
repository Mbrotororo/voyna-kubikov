#!/bin/bash
# настоящие нажатия в игре: keys.sh E          нажать и отпустить клавишу
#                           keys.sh +right | -right   зажать, отпустить кнопку мыши (left, right)
cd "$(dirname "$0")"
case "$1" in
	+*) a='[{"action":"moveTo","x":600,"y":250},{"action":"mouseButtonDown","mouse_button":"'${1:1}'"}]'; t=user_mouse_input;;
	-*) a='[{"action":"moveTo","x":600,"y":250},{"action":"mouseButtonUp","mouse_button":"'${1:1}'"}]'; t=user_mouse_input;;
	*) a='[{"action":"keyPress","key_code":"'$1'"}]'; t=user_keyboard_input;;
esac
./st.sh $t '{"datamodel_type":"Client","actions":'"$a"'}' | tail -2 | cut -c1-240
