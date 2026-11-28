"""
Question 4 de l'etape 1
"""
import itertools

from environnement import Grille
from messages import Trace
from agents import Livreur, Manager
from strategies import honnete

def cout_repartition(grille, positions, livraisons, repartition):
    """Cout total si la livraison i est faite par le robot repartition[i].
    Chaque robot fait ses livraisons dans l'ordre de la liste."""
    pos = list(positions)
    total = 0
    for (depart, arrivee), r in zip(livraisons, repartition):
        total += grille.distance(pos[r], depart) + grille.distance(depart, arrivee)
        pos[r] = arrivee
    return total

def toutes_les_repartitions(grille, positions, livraisons):
    """Essaie toutes les repartitions (nb_robots ^ nb_livraisons, petit exemple seulement)."""
    resultats = []
    for repartition in itertools.product(range(len(positions)), repeat=len(livraisons)):
        resultats.append((cout_repartition(grille, positions, livraisons, repartition),
                          repartition))
    return resultats

def contre_exemple():
    grille = Grille(10)
    positions = [(0, 0), (9, 0)]
    livraisons = [((4, 0), (9, 9)), ((0, 0), (0, 1))]

    print("Contre-exemple : R1 en (0,0), R2 en (9,0)")
    print("livraison 1 : (4,0)->(9,9), livraison 2 : (0,0)->(0,1)")
    print()

    #1) robots honnetes
    robots = [Livreur("R{}".format(i + 1), p, honnete) for i, p in enumerate(positions)]
    manager = Manager("Manager", robots, grille, Trace())
    manager.lancer(livraisons)
    print("cout total avec le manager :", sum(r.cout_total for r in robots))
    print()

    #2)repartitions possibles
    resultats = toutes_les_repartitions(grille, positions, livraisons)
    print("t=1  t=2  cout")
    for cout, repartition in resultats:
        print("  ".join("R{} ".format(r + 1) for r in repartition), cout)
    cout, repartition = min(resultats)
    print("meilleure repartition :",
          ", ".join("t={} -> R{}".format(t, r + 1) for t, r in enumerate(repartition, 1)),
          "pour un cout de", cout)

if __name__ == "__main__":
    contre_exemple()
