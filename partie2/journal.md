# Journal de bord, partie 2 (Sujet A : qui livre le colis ?) - KABOURI OUZENNOU Jaouad

## Vendredi 27/11

### Je pose le protocole avant de coder

Je fais le monde le plus simple possible, pour pouvoir vérifier chaque
résultat à la main : une grille 10×10 sans obstacles, 4 robots livreurs et
un manager avec 20 livraisons (une case de départ, une case d'arrivée).
Le sujet dit que le coût c'est le nombre de cases parcourues. Les robots
bougent seulement en haut/bas/gauche/droite, sans diagonale, comme le robot
du projet 1. Le plus court chemin fait donc l'écart en x + l'écart en y :
c'est la distance de Manhattan (|x1 − x2| + |y1 − y2|), comme un taxi qui
suit les rues. Pas besoin de chercher un chemin, je peux recalculer
n'importe quel coût de tête.

Le coût réel d'une livraison = robot → case départ + case départ → case arrivée.

Les positions des robots et les livraisons sont tirées au hasard, donc je
fixe la graine à 2026. Sans graine le monde changerait à chaque lancement
et je ne pourrais rien comparer entre les étapes.

Pour le Contract Net je suis l'ordre du cours (CM5) :
le manager envoie un **cfp** à tous les robots pour une livraison. Chacun
répond **propose** avec son prix, ou **refuse**. Le moins cher reçoit
**accept-proposal**, les autres **reject-proposal**. Le gagnant livre, puis
envoie **inform** au manager.

Quelques choix que je fixe maintenant :
- Une enchère par livraison, dans l'ordre de la liste. Le gagnant livre
  avant l'enchère suivante, donc pas de file d'attente : chaque robot connaît
  sa vraie position quand il fait son offre.
- Après une livraison, le robot reste sur la case d'arrivée. Sa position
  change donc ses coûts pour la suite. Je pense que c'est là que
  « le moins cher à chaque fois » peut ne pas être le meilleur au total
  (la question de l'étape 1).
- En cas d'égalité, c'est le premier par ordre de nom qui gagne (R1 avant R2).
  Comme ça il n'y a pas de hasard caché dans le choix.
- Le gagnant est payé le montant de son offre. Son gain = paiement − coût réel.

Tous les messages vont dans une trace, une ligne par message, affichée et
écrite dans un fichier. Par exemple :

`[t=3] cfp Manager -> R1 {livraison 3 : (2,5)->(7,1)}`

(t = numéro de la livraison en cours).

Ce que je mesure : le coût total réel, le nombre de livraisons faites, et
combien de livraisons et de gain pour chaque robot.

1ère étape : coder les messages et la trace, puis la grille.

### Les agents : je vérifie 3 enchères à la main

J'ai codé le livreur et le manager avec une seule stratégie pour l'instant,
honnête : le robot annonce son vrai coût.
Avant de lancer les 20 livraisons, je fais tourner seulement les 3 premières
(graine 2026, robots en (1,5), (4,0), (6,4), (6,5)) et je recalcule chaque
offre de tête.

- t=1, (1,3)->(9,9) : R1 = 2+14 = 16, R2 = 20, R3 = 20, R4 = 21. R1 gagne.
- t=2, (8,6)->(9,8) : R4 = 3+3 = 6, le moins cher. R4 gagne.
- t=3, (7,9)->(7,3) : R1 = 2+6 = 8. R1 gagne, mais seulement parce que la
  livraison 1 l'a laissé en (9,9), juste à côté.

Tout colle, et les gains sont à 0 : normal, un honnête est payé exactement
son coût. Le t=3 montre déjà que la position après une livraison change
qui gagne les suivantes.

![verif 3 livraisons](captures/verif_3_livraisons.png)

## Étape 1 : le Contract Net honnête

### Résultat avec 4 robots honnêtes

Commande : **python main.py etape1** (graine 2026, grille 10×10, 4 robots,
20 livraisons). La trace complète des messages est dans trace_etape1.txt.

![étape 1](captures/etape1.png)

Les 20 livraisons sont faites, pour un coût total de 190 cases.
Les trajets départ → arrivée font 125 à eux seuls, donc 65 cases sont
faites à vide pour aller chercher les colis.
Le manager paye 190 et tous les gains sont à 0 : normal, tout le monde
annonce son vrai coût.

La répartition est très inégale : R1 fait 8 livraisons, R4 seulement 2,
alors qu'il part du centre. Je pense que c'est l'effet de position vu à t=3 :
quand un robot gagne, il se retrouve souvent bien placé pour la suivante.
