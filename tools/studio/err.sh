#!/bin/bash
cd "$(dirname "$0")"; ./st.sh get_console_output '{}' | sed 's/\\n/\n/g' | grep -iE "attempt|error|Script '|not a valid|Line|warn|nil|Infinite" | grep -v ContentId | tail -10 | cut -c1-240
