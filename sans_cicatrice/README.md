# SANS CICATRICE — mini-série verticale en 7 épisodes

Animation 3D (Blender), 9:16, 1080x1920, 24 images/s, épisodes de 1 min 30 à 2 min.

## Le monde
**Valcendre.** Depuis que la **Fracture** a déchiré le ciel, des bêtes en sortent. Tout le monde naît avec un pouvoir, et le pouvoir donne le rang. Rang S : les chasseurs, presque des dieux. Rang F : ceux qu'on oublie.

## Les personnages
- **Elias Varen**, 17 ans. Régénération : il guérit de tout, mais il sent toute la douleur. Pour lui, c'est un pouvoir nul. Sweat sombre, col rouge, pansement sur la joue.
- **Elena Varen**, sa mère. Elle travaille trop, elle sourit quand même. Médaillon doré, bandage à l'avant-bras.
- **Dorian Kessler**, le chef. Gravité. Famille influente, jamais un mot plus haut que l'autre.
- **Marcus Veyne**, la violence. **Silas Crow**, la manipulation. **Noah Draven**, celui qui filme et qui regrette. **Victor Hale**, le plus dangereux physiquement.

## Les 7 épisodes
1. **L'enfant faible** — La ville, le pouvoir nul, les cinq, la promesse à sa mère. Sous la pluie, Dorian s'en prend à elle. Elias se transforme une première fois, puis tout retombe en poussière. L'hôpital. « J'ai juste compté. »
2. **La chute** — L'affaire est étouffée. Première vengeance, seul, sans plan : il échoue. Il a frappé la mauvaise personne, et ça lui coûte. Les cinq le jettent dans la Fracture.
3. **La Fracture** — Il meurt, il guérit, il remeurt. Chaque os qui repousse n'est plus tout à fait humain. Dehors, la ville l'a déjà oublié.
4. **Naissance du monstre** — Il cesse de résister. Il découvre que les bêtes ont été des gens. Il ressort, des mois plus tard.
5. **Le retour** — Il observe, il dresse la liste. Noah veut avouer. Première victoire, premier souvenir perdu : il ne sait plus à quoi ressemble la voix de sa mère.
6. **La chasse** — Marcus, Silas, Victor. Les chasseurs de rang S le traquent. Silas retourne la ville contre lui. Elias gagne, et ne reconnaît plus son visage.
7. **Ce qu'il reste d'humain** — Dorian, puis la vérité, puis le choix.

## Le secret (ne pas révéler avant l'épisode 7)
**Elena a un pouvoir, et elle l'a caché : elle prend sur elle les blessures d'Elias.** Il n'a jamais « guéri tout seul ». Si elle ne se réveille pas, c'est que, dans la Fracture, elle l'a maintenu en vie des centaines de fois. Pour la sauver, il doit arrêter de guérir : accepter, enfin, une cicatrice.

### Indices déjà posés dans l'épisode 1
- Elena porte un bandage au même avant-bras que celui qu'on vient de casser à Elias.
- « Reste en vie, Elias. C'est tout ce que je te demande. »
- La bête du début a le même masque d'os et les mêmes côtes que la future forme d'Elias (épisode 4 : les bêtes ont été des gens).
- Le titre : une cicatrice s'ouvre, puis se recoud.

## Règles d'écriture
Descente progressive, jamais invincible, chaque victoire a un prix, une fin d'épisode qui donne envie du suivant. La violence reste stylisée : lumière, poussière, silence, jamais de gore.

## Refaire un épisode
1. `voix/gen.py` (prises) puis `voix/unif.py` (un seul timbre par personnage) : voix 100 % locales.
2. `montage.py` : la table unique des voix, sous-titres et bruitages.
3. `son/sons.py` : bruitages fabriqués pour la série.
4. `film/lance.py DOSSIER 3` : rendu avec reprise automatique ; `film/post.py video` : étalonnage, sous-titres, titre.
5. `final.sh` : assemble les deux versions, avec et sans la chanson (la chanson n'est pas fournie : il faut le droit de l'utiliser).

## Voix et musique de l'épisode 1 (version 3)
- Elias : voix 2 du casting (`voix/casting/voix_2.wav`), jouée avec VoxCPM2 (`voix/gen4.py`), prises retenues dans `voix/choix3/`.
- Dorian : timbre tiré d'une voix de CML-TTS (kyutai/tts-voices, licence CC-BY 4.0, à créditer).
- `son/musique.py` : musique composée (tension, piano). `son/morceau.py` : cale le morceau du skill sur les grands coups (fichier jamais publié dans le dépôt).
