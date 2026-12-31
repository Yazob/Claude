#!/bin/bash
# rendu final en arriere-plan, reprend tout seul la ou il s'est arrete
S=/tmp/claude-0/s/056476967043/scratchpad; mkdir -p $S/fin; N=${N:-4}
for i in $(seq 0 $((N-1))); do ( for e in 1 2 3; do RES=576x1024 SPP=${SPP:-7} nice -n 5 $S/bl/bin/python rendu.py video $S/fin $i $N >> $S/fin/r$i.log 2>&1 && break; sleep 3; done ) & done; wait
