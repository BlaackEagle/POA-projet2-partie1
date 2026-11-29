# Tournoi du dilemme du prisonnier itéré

KABOURI OUZENNOU Jaouad — HAI716, projet 2 partie 1

Python 3, sans bibliothèque à installer. Tout se lance depuis la racine du dépôt.

Les commandes pour relancer chaque tournoi:

 Commande | Ce que ça lance |
|---|---|
| `python verif_cours.py` | vérification du moteur avec les diapos 67, 68 et 69 |
| `python main.py etape1` | étape 1 : les 5 stratégies du cours, format d'Axelrod |
| `python main.py etape2` | étape 2 : les 5 du cours + VENGEUR et TF2T |
| `python main.py gains` | étape 3 : autres gains, D/D vaut 1 au lieu de 2 |
| `python main.py bruit` | étape 3 : bruit, chaque coup inversé avec 5 % de chances |

Chaque tournoi affiche le classement et les points moyens par tour de chaque duel. La graine aléatoire est fixée, donc les résultats sont les mêmes à chaque lancement.

## Partie 2: Sujet A, Contract Net

Le code, le journal (`partie2/journal.md`) et les captures sont dans `partie2/`.
Python 3, sans bibliothèque à installer. Tout se lance depuis `partie2/` :

```
cd partie2
```

Le monde est tiré avec la graine 2026 (grille 10×10, 4 robots, 20 livraisons), donc les résultats sont les mêmes à chaque lancement.

| Commande | Ce que ça lance |
|---|---|
| `python agents.py` | vérification : les 3 premières enchères avec 4 robots honnêtes |
| `python main.py etape1` | étape 1 : Contract Net avec 4 robots honnêtes, trace dans `trace_etape1.txt` |
| `python main.py question4` | question 4 : le petit contre-exemple où le manager ne trouve pas le meilleur coût |
| `python main.py optimum` | question 4 : le manager contre la meilleure répartition sur le monde de l'étape 1 |
| `python strategies.py` | vérification : 3 enchères avec un espion et un adaptatif |
| `python main.py etape2` | étape 2 : populations avec l'espion et l'adaptatif, traces dans `traces_etape2/` |
| `python main.py vickrey` | étape 3 : paiement de Vickrey (le gagnant touche la 2e offre), traces dans `traces_etape3/` |
| `python main.py pannes` | étape 3 : pannes avec relance de l'appel d'offres, traces dans `traces_etape3/` |

Chaque trace contient tous les messages (cfp, propose, refuse, accept-proposal, reject-proposal, inform), une ligne par message.

