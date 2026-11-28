"""
Question 4 de l'etape 1
"""
import itertools
import random

from environnement import Grille
from messages import Trace
from agents import Livreur, Manager
from strategies import Honnete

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

def meilleure_repartition(grille, positions, livraisons):
    """Programmation dynamique: Pour chaque position possible des robots on
    garde le plus petit cout pour y arriver, et d'ou on vient."""
    etats = {tuple(positions): (0, [])}       # (cout, repartition)
    for depart, arrivee in livraisons:
        suivants = {}
        for pos, (cout, repartition) in etats.items():
            for r in range(len(pos)):
                c = cout + grille.distance(pos[r], depart) + grille.distance(depart, arrivee)
                nouv = pos[:r] + (arrivee,) + pos[r + 1:]
                if nouv not in suivants or c < suivants[nouv][0]:
                    suivants[nouv] = (c, repartition + [r])
        etats = suivants
    cout, repartition = min(etats.values())
    return cout, repartition, len(etats)

def choix_du_manager(grille, positions, livraisons):
    """Rejoue le Contract Net honnete et renvoie le robot gagnant de chaque livraison."""
    robots = [Livreur("R{}".format(i + 1), p, Honnete()) for i, p in enumerate(positions)]
    manager = Manager("Manager", robots, grille, Trace(afficher=False))
    return [robots.index(manager.attribuer(t, l)) for t, l in enumerate(livraisons, 1)]

def comparer(grille, positions, livraisons):
    """Le manager contre la meilleure repartition, sur le meme monde."""
    manager = choix_du_manager(grille, positions, livraisons)
    cout_manager = cout_repartition(grille, positions, livraisons, manager)
    cout, meilleure, nb_etats = meilleure_repartition(grille, positions, livraisons)

    print("cout total avec le manager :", cout_manager)
    print("meilleure repartition      :", cout,
          "({} positions des robots gardees a la fin)".format(nb_etats))
    print("difference                 :", cout_manager - cout)
    print()
    print("  t  livraison          manager  meilleure")
    for t, ((dep, arr), m, b) in enumerate(zip(livraisons, manager, meilleure), 1):
        print("{:>3}  {}->{}  {:>7}  {:>9}{}".format(
            t, dep, arr, "R{}".format(m + 1), "R{}".format(b + 1),
            "" if m == b else "   <-"))
    print()
    print("robot  manager  meilleure   (nombre de livraisons)")
    for r in range(len(positions)):
        print("R{:<5} {:>7}  {:>9}".format(r + 1, manager.count(r), meilleure.count(r)))
    print()

    #ou la meilleure repartition ne prend pas le moins cher du moment
    pos = list(positions)
    for t, ((depart, arrivee), r) in enumerate(zip(livraisons, meilleure), 1):
        couts = [grille.distance(p, depart) + grille.distance(depart, arrivee) for p in pos]
        if couts[r] > min(couts):
            print("t={} : la meilleure prend R{} a {} alors que le moins cher est a {}".format(
                t, r + 1, couts[r], min(couts)))
        pos[r] = arrivee

def verifier(grille, positions, livraisons):
    """La programmation dynamique doit trouver le meme cout que la force brute."""
    for n in [1, 3, 5, 8]:
        force_brute = min(toutes_les_repartitions(grille, positions, livraisons[:n]))[0]
        prog_dyn = meilleure_repartition(grille, positions, livraisons[:n])[0]
        print("{} premieres livraisons : force brute {}, prog. dynamique {}".format(
            n, force_brute, prog_dyn))
    ok = 0
    for graine in range(200):
        rng = random.Random(graine)
        p = grille.tirer_robots(3, rng)
        l = grille.tirer_livraisons(6, rng)
        if min(toutes_les_repartitions(grille, p, l))[0] == meilleure_repartition(grille, p, l)[0]:
            ok += 1
    print("200 petits mondes (3 robots, 6 livraisons, graines 0 a 199) :", ok, "/ 200 identiques")

def contre_exemple():
    grille = Grille(10)
    positions = [(0, 0), (9, 0)]
    livraisons = [((4, 0), (9, 9)), ((0, 0), (0, 1))]

    print("Contre-exemple : R1 en (0,0), R2 en (9,0)")
    print("livraison 1 : (4,0)->(9,9), livraison 2 : (0,0)->(0,1)")
    print()

    #1) robots honnetes
    robots = [Livreur("R{}".format(i + 1), p, Honnete()) for i, p in enumerate(positions)]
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
