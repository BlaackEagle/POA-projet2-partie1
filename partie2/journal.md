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

## Samedi 28/11

### Question 4 : le moins cher à chaque fois, est-ce le meilleur au total ?

Je pense que non. Le manager prend le moins cher pour la livraison en cours,
sans regarder les suivantes. Mais gagner une livraison déplace le robot, et ça
change ses coûts pour toutes les livraisons d'après. Je construis un petit
exemple à la main pour le montrer.

Grille 10×10, 2 robots : R1 en (0,0), R2 en (9,0). Deux livraisons, dans cet
ordre :
- t=1, (4,0)->(9,9) : R1 = 4+14 = 18, R2 = 5+14 = 19. R1 gagne, d'une seule case.
- t=2, (0,0)->(0,1) : R1 est maintenant en (9,9), donc 18+1 = 19. R2 = 9+1 = 10.
  R2 gagne.

Total avec le manager : 18 + 10 = 28.

Avec 2 robots et 2 livraisons il n'y a que 4 répartitions possibles, je les
calcule toutes (chaque robot fait ses livraisons dans l'ordre de la liste) :

| t=1 | t=2 | coût |
|-----|-----|------|
| R1  | R1  | 18 + 19 = 37 |
| R1  | R2  | 18 + 10 = 28 (celle du manager) |
| R2  | R1  | 19 + 1 = 20 |
| R2  | R2  | 19 + 19 = 38 |

La meilleure répartition c'est R2 pour t=1 et R1 pour t=2 : 20 cases. Le
manager en fait 8 de plus (28 au lieu de 20) pour avoir gagné une seule case à
t=1. R1 est le plus proche pour t=1, mais c'est aussi le seul robot bien placé
pour t=2, et en gagnant t=1 il quitte son coin.

Donc non, attribuer au moins cher une tâche après l'autre n'est pas forcément
la meilleure répartition. Pour faire mieux, le manager devrait connaître toutes
les livraisons à l'avance. Ce n'est pas le cas dans le Contract Net : il
traite les tâches une par une, au moment où elles arrivent.

Commande : **python main.py question4**. Le programme rejoue l'exemple avec le
vrai manager de l'étape 1 (même code, la trace des messages s'affiche), puis il
essaie les 4 répartitions et donne la meilleure. Pas de graine ici, l'exemple
est fixé à la main.

![question 4](captures/question4.png)

### Question 4 sur le vrai monde (graine 2026)

Je regarde si ça arrive aussi sur le monde de l'étape 1. Tout essayer est
impossible (4^20 répartitions), alors j'utilise la programmation dynamique :
après chaque livraison, seule la position des robots compte pour la suite,
donc pour chaque combinaison de positions je garde seulement le chemin le
moins cher. Je l'ai vérifiée contre la force brute sur des petits cas, elle
trouve toujours le même coût.

Résultat : **190** pour le manager, **177** au mieux, soit 7 % de plus. Toute
la perte vient des trajets à vide. La meilleure répartition ne refuse le moins
cher que 3 fois sur 20, en acceptant de payer un peu plus tôt pour gagner
plus tard. R4 ne fait toujours que 2 livraisons : l'inégalité vient surtout de
sa position de départ.

Donc ça arrive aussi sur un vrai monde, mais l'écart est petit, et le
manager ne peut pas l'éviter sans connaître les livraisons suivantes. Je garde
177 comme référence pour les étapes 2 et 3.

Commande : **python main.py optimum** (graine 2026, grille 10×10, 4 robots,
20 livraisons).

![question 4 monde 2026](captures/question4_monde2026.png)

## Étape 2 : des robots stratégiques

### Mes deux stratégies

Rappel : la plus petite offre gagne et le gagnant est payé ce qu'il a offert,
donc un honnête gagne toujours 0. Pour gagner quelque chose il faut offrir
plus que son coût, sans perdre la livraison.

**Adaptatif** : offre = vrai coût + une marge. La marge part de 0, monte de 1
après une victoire (accept-proposal) et baisse de 1 après une défaite
(reject-proposal), jamais sous 0. L'idée vient de l'essai-erreur : il
cherche ce que le marché accepte sans rien savoir des autres. Ça devrait
rapporter quand il est souvent le mieux placé, et coûter dans les enchères
serrées, où sa marge lui fait perdre une livraison qu'il aurait gagnée
honnêtement.

**Espion** : il regarde où sont les autres robots, calcule le coût du moins
cher d'entre eux (en le supposant honnête) et offre ce coût − 1. S'il n'est
pas le moins cher, il offre son vrai coût. Ça vient des enchères au premier
prix : si on connaît les autres offres, la meilleure offre est juste sous la
deuxième. Il devrait gagner exactement les mêmes livraisons qu'un honnête,
mais être payé plus. Face à un adaptatif il laisse de l'argent, puisqu'il le
croit honnête, mais il ne perd jamais une livraison à cause de ça.

Ce que j'attends : l'espion ne change pas qui livre, donc le coût réel reste
190 et c'est le manager qui paye plus. L'adaptatif, lui, peut changer qui
livre, donc le coût réel peut monter.

Côté code, la fonction honnete(cout, robot) ne suffisait plus : l'adaptatif
doit se souvenir de sa marge et savoir s'il a gagné, l'espion doit voir la
position des autres. Les stratégies sont devenues des petites classes, avec
offre() et resultat(). L'étape 1 donne toujours 190.

### Vérification sur 3 enchères

R1 en espion, R2 en adaptatif, mêmes positions qu'à l'étape 1 :
- t=1 : R1 coûte 16, le moins cher des autres 20, il offre 19 et gagne 3.
- t=2 : R1 coûte 7 mais R4 coûte 6, il ne peut pas passer dessous : il offre
  7 et perd.
- t=3 : R1 coûte 8 et R4 9, il offre 8 (son coût), gain 0.

L'adaptatif n'a rien gagné, sa marge reste à 0. Je vois déjà un défaut dans
sa règle : quand il perd à cause de sa position et pas de son prix, il baisse
quand même sa marge. Je pense que ça va le limiter.

Commande : **python strategies.py** (graine 2026, 3 premières livraisons).

![verif étape 2](captures/verif_etape2.png)

### Populations mélangées

Je fais jouer deux populations sur le monde de l'étape 1. Le stratège change
de place à chaque lancement (R1 à R4), parce que la question 4 a montré que la
position compte beaucoup.

**1 espion + 3 honnêtes.** Le coût réel reste 190 à chaque fois : l'espion
gagne exactement les mêmes livraisons qu'un honnête, comme prévu. Il gagne 7
en R1, 4 en R2 et R3, 0 en R4, et c'est le manager qui paye ce surplus. C'est
beaucoup moins que ce que je pensais. L'espion ne prend que l'écart avec le
2e moins 1, et sur ce monde cet écart est presque toujours petit : 13
enchères sur 20 à 0 ou 1 case. En tout il y a 15 à prendre, et ses 4
lancements font justement 7+4+4+0 = 15 : chaque place récupère la part des
enchères qu'elle gagne.

**Espion + adaptatif + 2 honnêtes.** L'espion gagne toujours plus que
l'adaptatif (4 à 7 contre 0 à 2). La marge de l'adaptatif ne dépasse jamais
2 : avec 4 robots il perd la plupart des enchères à cause de sa position, et
chaque défaite baisse sa marge. C'est le défaut que j'avais vu dans sa règle.
Il change quand même un peu qui livre : le coût réel bouge entre 189 et 191.
Une fois c'est même mieux que 190, par hasard, comme à la question 4 : une
livraison qui va à un autre robot change les positions pour toute la suite.
Ça se voit aussi sur l'espion en R4, qui passe de 2 livraisons à 5.

Ce que le système y perd : presque rien en cases (189 à 191 contre 190), mais
le manager paye 4 à 8 de plus (2 à 4 %). Avec ces deux stratégies, la triche
coûte surtout de l'argent au manager, pas des déplacements.

Commande : **python main.py etape2** (graine 2026, 20 livraisons). Les traces
de chaque lancement sont dans traces_etape2/ : espion_R1.txt à espion_R4.txt
(la place de l'espion), et melange_1.txt à melange_4.txt (espion en R1 et
adaptatif en R2, puis tout décalé d'une place à chaque fois).

![étape 2](captures/etape2.png)

## Dimanche 29/11

## Étape 3 : modifier le protocole

### Mes deux modifications

Je suis seul, donc j'en applique deux : la règle de paiement de Vickrey et
les pannes.

- **Vickrey** : c'est toujours l'offre la plus basse qui gagne, mais le
  gagnant est payé la deuxième offre la plus basse au lieu de la sienne. Je
  la choisis parce qu'elle répond à l'étape 2 : l'espion gagnait en offrant
  juste sous le 2e. Avec Vickrey son offre ne décide plus de son paiement,
  donc mentir ne devrait plus rien rapporter.
- **Pannes** : un robot retenu peut échouer, le manager doit s'en rendre
  compte et relancer l'enchère. Je la choisis parce qu'elle touche au
  protocole lui-même (le message inform qui n'arrive pas), pas seulement aux
  prix.

Je laisse de côté la sous-traitance et les plusieurs managers : il faudrait
changer beaucoup plus de code, et je préfère bien mesurer deux modifications.

### Vickrey : ma prédiction (avant de lancer)

Je rejoue les mêmes populations : 4 honnêtes, 1 espion + 3 honnêtes, et
espion + adaptatif + 2 honnêtes, avec les places qui tournent.

- **4 honnêtes** : c'est toujours le moins cher qui gagne, donc les mêmes
  livraisons qu'à l'étape 1 et un coût réel de 190. Mais le gagnant touche le
  prix du 2e, donc le manager paye en plus l'écart entre le 1er et le 2e. À
  l'étape 2 j'ai mesuré ces écarts : 31 en tout. Je prévois donc que le
  manager paye 190 + 31 = 221, et que les honnêtes gagnent enfin quelque
  chose.
- **1 espion + 3 honnêtes** : quand il est le moins cher, l'espion offre
  juste sous le 2e, mais il touche le prix du 2e quoi qu'il offre. Sinon il
  offre son vrai coût, comme un honnête. Je prévois exactement les mêmes
  résultats qu'avec 4 honnêtes (190 et 221) : mentir ne rapporte plus rien.
- **Avec l'adaptatif** : avec Vickrey il est payé le prix du 2e quoi qu'il
  offre, donc gonfler sa marge ne lui coûte plus rien sur le paiement. Je
  pense qu'il va gagner plus souvent, que sa marge va monter beaucoup plus haut
  qu'à l'étape 2 (où elle ne dépassait pas 2), et qu'il va finir par gagner
  plus que les honnêtes. Quand il perd, son offre gonflée peut aussi devenir
  le prix du 2e et faire payer le manager un peu plus.

Au final, je pense que Vickrey rend le mensonge de l'espion inutile, que
l'adaptatif en profite, et que le manager paye plus cher : environ 221, au lieu
de 190 à 198 à l'étape 2. Il paye pour que l'espion n'ait plus de raison de
mentir.

### Vickrey : résultats et comparaison

Je vérifie la première enchère dans la trace : R1 offre 16, R2 et R3 20,
R4 21. R1 gagne et touche 20, la 2e offre (la trace affiche « offre 16,
paye 20 »).

- **4 honnêtes** : coût réel 190 et manager qui paye 221, exactement ma
  prédiction. Les honnêtes gagnent enfin quelque chose : 13, 8, 8 et 2.
- **1 espion + 3 honnêtes** : 190 et 221 à chaque place, et l'espion gagne
  exactement comme un honnête à sa place (13, 8, 8, 2). Prédiction juste :
  son mensonge ne change ni qui gagne ni ce qu'il touche.
- **Espion + adaptatif** : là je me suis trompé. Sa marge ne dépasse pas 2,
  comme à l'étape 2, et il gagne **moins** qu'un honnête à sa place (7 contre
  8, 7 contre 8, 2 contre 2, 8 contre 13). En R1 il fait 6 livraisons au lieu
  de 8.

Pourquoi je me suis trompé : Vickrey ne change pas qui gagne, donc
l'adaptatif gagne les mêmes enchères qu'à l'étape 2 et sa marge suit le même
chemin. Sa règle regarde s'il gagne, pas combien il touche. Sa marge ne lui
rapporte donc plus rien et lui fait seulement perdre des livraisons. Seule
partie juste : son offre gonflée devient parfois le prix du 2e (222 à 226
payés au lieu de 221).

Conclusion : avec Vickrey, dire la vérité devient la meilleure stratégie, mais
le manager paye 16 % de plus (221 au lieu de 190), plus encore qu'avec
l'espion de l'étape 2 (190 à 198).

Commande : **python main.py vickrey** (graine 2026, 20 livraisons). Les traces
sont dans traces_etape3/ : vickrey_honnetes.txt, vickrey_espion_R1.txt à R4,
et vickrey_melange_1.txt à 4 (mêmes places qu'à l'étape 2).

![vickrey](captures/vickrey.png)

### Pannes : comment je les modélise

- Quand un robot gagne une livraison, il tombe en panne avec une probabilité
  p. Les pannes ont leur propre tirage aléatoire, à graine fixée, pour que les
  robots et les livraisons restent exactement ceux de l'étape 1.
- Le robot en panne est allé jusqu'au colis mais ne le livre pas : les cases
  faites pour y aller sont perdues, il reste sur la case de départ, il n'est
  pas payé et il n'envoie pas d'inform.
- Le manager voit la panne parce que l'inform n'arrive pas (pas de message
  spécial). Il relance alors l'appel d'offres pour la même livraison, sans le
  robot en panne. Si tous tombent en panne, la livraison n'est pas faite. Le
  robot est réparé pour la livraison suivante.
- Tous les robots sont honnêtes et payés leur offre, comme à l'étape 1, pour
  ne voir que l'effet des pannes.
- Je teste p = 0 (ça doit redonner l'étape 1), 0,1, 0,2 et 0,3. Une seule
  graine peut tomber sur un cas rare, donc je fais aussi la moyenne sur 20
  graines de pannes.

### Pannes : ma prédiction (avant de lancer)

Avec p = 0,2, je pense qu'il y aura 4 ou 5 pannes sur 20 livraisons, en
comptant les relances qui peuvent elles aussi tomber en panne. Toutes les
livraisons devraient être faites : que les 4 robots tombent en panne sur la
même, c'est très rare.

Chaque panne coûte deux fois : le trajet à vide du robot en panne (environ 3
cases, la moyenne à vide de l'étape 1), puis la livraison refaite par le 2e
moins cher (environ 1,5 case de plus, d'après les écarts de l'étape 2). Ça
fait à peu près 5 cases par panne, donc un coût réel autour de 210 au lieu de
190.

Le manager, lui, ne paye que les livraisons réussies, juste un peu plus cher
qu'à l'étape 1. Je pense donc que les pannes coûtent surtout aux robots :
celui qui tombe en panne a fait le trajet sans être payé, son gain devient
négatif.

Chaque relance refait un tour d'enchère, donc il y aura plus de messages. Et
plus p est grand, plus tous ces écarts grandissent.

### Pannes : résultats et comparaison

Dans la trace (p = 0,2), dès t=1 : R1 gagne avec 16, n'envoie pas d'inform,
et le manager relance sans lui (« livraison 1 (relance 1) »). R2 gagne la
relance à 20, et R1 a perdu les 2 cases faites jusqu'au colis. Avec p = 0, je
retrouve exactement la trace de l'étape 1.

Sur la moyenne des 20 graines, ma prédiction pour p = 0,2 est juste : 5
pannes, un coût réel de 211 et toutes les livraisons faites. Le manager paye
195 au lieu de 190, alors que les robots perdent 16,5 en tout : ce sont bien
eux qui payent les pannes. Il y a aussi plus de messages (303 au lieu de 260).

Ce que je n'avais pas prévu :
- **p = 0,3 coûte beaucoup plus** : presque 10 pannes et 249 cases, l'écart
  est presque trois fois celui de p = 0,2. Les relances aussi tombent en
  panne, donc les pannes montent plus vite que p, et le remplaçant est de
  plus en plus loin. Sur les 20 graines, 4 livraisons ne sont pas faites du
  tout.
- **Une seule graine peut tout changer** : avec la graine 2026, p = 0,1 ne
  fait aucune panne, et p = 0,2 fait même payer le manager moins qu'à l'étape
  1 (187). La première panne donne t=1 à R2, exactement le choix de la
  meilleure répartition de la question 4. Une panne change toute la suite :
  R4 passe de 2 livraisons à 9, R1 de 8 à 3. C'est pour ça que la moyenne sur
  20 graines est nécessaire.

Conclusion : le Contract Net encaisse bien les pannes. Le manager les voit
juste parce que l'inform manque, il relance, et presque tout est livré. Le
prix est payé surtout par les robots en panne, et il monte vite avec p.

Commande : **python main.py pannes** (graine du monde 2026, graines des
pannes 2026 puis 1 à 20). Les traces sont dans traces_etape3/ :
pannes_p0.txt à pannes_p0.3.txt (graine des pannes 2026).

![pannes](captures/pannes.png)
