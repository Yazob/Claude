#!/bin/bash
# final.sh DOSSIER_IMAGES PYTHON_BLENDER PYTHON_SON : etalonnage + son + deux fichiers finis
set -e; D=$1; B=$2; P=$3; cd "$(dirname "$0")"; mkdir -p episodes; T=$(mktemp -d)
$P montage.py; $P son/musique.py; $P son/morceau.py; (cd ../reel/engine && node sound.mjs ../../sans_cicatrice/sound.json $T/son.wav | tail -4)
(cd film && $B post.py video $D $T/film.mp4)
for v in "" "_no-song"; do n=$([ -z "$v" ] && echo avec_chanson || echo sans_chanson); ffmpeg -v error -y -i $T/film.mp4 -i $T/son$v.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart episodes/sans_cicatrice_ep1_$n.mp4; done
ls -la episodes; rm -rf $T
