#!/bin/bash
# vue.sh "v tc h" : vues d'essai des decors
S=/tmp/claude-0/s/056476967043/scratchpad; cd /home/user/Claude/sans_cicatrice/film; rm -f $S/vue/*; for k in $1; do $S/bl/bin/python tvue.py $S/vue/$k $k 2>&1 | grep -A9 "^@\|^build\|^Traceback" | grep -v "use_nodes\|Saved\|CUEW\|^--\|Deprec" | cut -c1-300 & done; wait; cd $S/vue; $S/bl/bin/python ../pl.py '*.jpg' s.jpg 5
