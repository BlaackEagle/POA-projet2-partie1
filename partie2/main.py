"""
python main.py etape1
python main.py question4
python main.py optimum
"""
import random
import sys

from environnement import Grille
from messages import Trace
from agents import Livreur, Manager
from strategies import Honnete, Adaptatif, Espion
from optimum import contre_exemple, comparer, verifier

GRAINE = 2026
TAILLE = 10
NB_LIVRAISONS = 20

ETAPE1 = [Honnete, Honnete, Honnete, Honnete]

def creer_monde(nb_robots):
    """Le monde tire avec la graine: grille, positions de depart, livraisons."""
    grille = Grille(TAILLE)
    rng = random.Random(GRAINE)
    positions = grille.tirer_robots(nb_robots, rng)
    livraisons = grille.tirer_livraisons(NB_LIVRAISONS, rng)
    return grille, positions, livraisons

def simuler(titre, strategies, fichier_trace):
    """Une simulation complete : meme monde (graine), une strategie par robot."""
    print(titre)
    grille, positions, livraisons = creer_monde(len(strategies))
    #chaque robot a sa propre strategie (l'adaptatif garde sa marge a lui)
    robots = [Livreur("R{}".format(i + 1), positions[i], strategies[i]())
              for i in range(len(strategies))]
    trace = Trace(afficher=False)
    manager = Manager("Manager", robots, grille, trace)
    manager.lancer(livraisons)
    trace.ecrire(fichier_trace)
    afficher_mesures(manager, robots)
    print("trace complete dans", fichier_trace)

def afficher_mesures(manager, robots):
    faites = sum(r.nb_livraisons for r in robots)
    print("livraisons faites :", faites, "/", faites + manager.non_faites)
    print("cout total reel   :", sum(r.cout_total for r in robots))
    print("total paye        :", manager.total_paye)
    print()
    print("robot  strategie   livraisons  cout  gain")
    for r in robots:
        print("{:<6} {:<11} {:>10} {:>5} {:>5}".format(
            r.nom, r.strategie.nom, r.nb_livraisons, r.cout_total, r.gain))

def etape1():
    simuler("Etape 1 : 4 robots honnetes, 20 livraisons, graine 2026",
            ETAPE1, "trace_etape1.txt")

def optimum():
    print("Question 4 sur le monde de l'etape 1 : 4 robots, 20 livraisons, graine 2026")
    monde = creer_monde(4)
    verifier(*monde)
    print()
    comparer(*monde)

COMMANDES = {"etape1": etape1, "question4": contre_exemple, "optimum": optimum}

if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] in COMMANDES:
        COMMANDES[sys.argv[1]]()
    else:
        print(__doc__.strip())
