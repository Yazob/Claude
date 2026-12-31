#!/bin/bash
# st.sh DIR res spp t...   images fixes en 3 processus + planche
S=/tmp/claude-0/s/056476967043/scratchpad; D=$S/$1; R=$2; P=$3; shift 3; rm -rf $D; mkdir -p $D; T=("$@"); for i in 0 1 2; do L=(); for((j=i;j<${#T[@]};j+=3)); do L+=(${T[$j]}); done; [ ${#L[@]} -gt 0 ] && RES=$R SPP=$P $S/bl/bin/python rendu.py still $D ${L[@]} > $D/r$i.log 2>&1 & done; wait; grep -h -A12 "Traceback\|Error" $D/r?.log | grep -v use_nodes | head -30; $S/bl/bin/python post.py still $D $D/sheet.jpg ${K:-6} ${Z:-.3}
