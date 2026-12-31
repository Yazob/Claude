# LA TREIZIÈME HEURE — mini-série verticale, 7 épisodes

**Règle du village de Valombre** : si l'horloge sonne treize fois, ne regarde jamais ton ombre.

## Personnages
- **Élio** : 15 ans, cheveux argent, yeux ambre, écharpe rouge, allume les lanternes. Il n'a **jamais d'ombre à l'écran**, dès la première image (indice caché).
- **Iris** : sa petite sœur, 8 ans, rousse, nœuds rouges, robe bleue.
- **Le Veilleur** : géant d'ombre derrière la tour, un œil en cadran d'horloge, l'autre balafré. Même silhouette et même écharpe qu'Élio.
- **La conteuse** : vieille femme qui raconte.

## Le secret (ne pas publier)
Élio est l'ombre qui s'est enfuie il y a cent ans. Le Veilleur est le vrai Élio, qui attend qu'elle revienne : « Tu es en retard » prend son vrai sens à l'épisode 6. La conteuse est Iris, devenue vieille (épisode 7).

## Épisodes
1. **Le treizième coup** — le temps s'arrête, les ombres se lèvent, Élio découvre qu'il n'en a pas.
2. **La fille qui bouge encore** — une seule habitante n'est pas figée. Elle non plus n'a pas d'ombre.
3. **Le marché des ombres** — on y vend des souvenirs. Quelqu'un y a vendu celui d'Élio.
4. **L'horloger** — il a construit la treizième heure, et pour qui.
5. **Dans la tour** — cent ans de marches, une par personne oubliée.
6. **L'ombre d'Élio** — le Veilleur retire son écharpe.
7. **Le dernier coup** — rendre l'heure, ou garder Iris.

## Fabriquer un épisode
`montage.py` (voix, sous-titres, bruitages : une seule table) → `film/rendu.py` (images) → `film/post.py` (couleurs, halo, textes) → son et assemblage avec le moteur du skill aura-reel dans `reel/engine` (non versionné : le recréer avec le skill, copier `modeles/parts_serie.mjs` dedans, lancer `node bake.mjs`). La chanson n'est pas dans le dépôt.
