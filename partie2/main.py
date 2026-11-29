"""
python main.py etape1
python main.py question4
python main.py optimum
python main.py etape2
python main.py vickrey
python main.py pannes
"""
import os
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

def jouer(strategies, fichier_trace, paiement="offre", proba_panne=0.0,
          graine_pannes=GRAINE):
    """Une simulation complete : meme monde (graine), une strategie par robot."""
    grille, positions, livraisons = creer_monde(len(strategies))
    #chaque robot a sa propre strategie (l'adaptatif garde sa marge a lui)
    robots = [Livreur("R{}".format(i + 1), positions[i], strategies[i]())
              for i in range(len(strategies))]
    trace = Trace(afficher=False)
    manager = Manager("Manager", robots, grille, trace, paiement,
                      proba_panne, random.Random(graine_pannes))
    manager.lancer(livraisons)
    if fichier_trace:
        trace.ecrire(fichier_trace)
    return manager, robots, len(trace.messages)

def simuler(titre, strategies, fichier_trace):
    print(titre)
    manager, robots, _ = jouer(strategies, fichier_trace)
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

def tourner(population, k):
    """Decale la population de k places : le robot en R1 passe en R(1+k)."""
    return population[-k:] + population[:-k] if k else list(population)

def cout_reel(robots):
    return sum(r.cout_total for r in robots)

def ecarts_etape1():
    """Pour chaque enchere de l'etape 1 : ecart entre le moins cher et le 2e."""
    grille, positions, livraisons = creer_monde(4)
    pos = list(positions)
    ecarts = []
    for depart, arrivee in livraisons:
        couts = sorted((grille.distance(p, depart) + grille.distance(depart, arrivee), i)
                       for i, p in enumerate(pos))
        ecarts.append(couts[1][0] - couts[0][0])
        pos[couts[0][1]] = arrivee
    return ecarts

def etape2():
    os.makedirs("traces_etape2", exist_ok=True)
    print("Etape 2 : graine 2026, 20 livraisons")
    print("reference etape 1 (4 honnetes) : cout reel 190, paye 190, meilleur possible 177")
    ecarts = ecarts_etape1()
    print("ecart entre le 1er et le 2e a l'etape 1 :", ecarts)
    print("  {} encheres sur 20 a 0 ou 1, au plus {} a prendre en offrant juste sous le 2e".format(
        sum(e <= 1 for e in ecarts), sum(max(0, e - 1) for e in ecarts)))
    print()

    print("A) 1 espion + 3 honnetes, l'espion change de place")
    print("espion  cout reel  paye  surplus paye | livraisons  gain")
    for k in range(4):
        manager, robots, _ = jouer(tourner([Espion, Honnete, Honnete, Honnete], k),
                                "traces_etape2/espion_R{}.txt".format(k + 1))
        espion = robots[k]
        print("{:<7} {:>9} {:>5} {:>13} | {:>10} {:>5}".format(
            espion.nom, cout_reel(robots), manager.total_paye,
            manager.total_paye - cout_reel(robots), espion.nb_livraisons, espion.gain))
    print()

    print("B) 1 espion + 1 adaptatif + 2 honnetes, les places tournent")
    print("espion adapt.  cout reel  paye  surplus paye | espion liv gain | adapt. liv gain marge max")
    for k in range(4):
        manager, robots, _ = jouer(tourner([Espion, Adaptatif, Honnete, Honnete], k),
                                "traces_etape2/melange_{}.txt".format(k + 1))
        espion, adaptatif = robots[k], robots[(k + 1) % 4]
        print("{:<6} {:<6} {:>10} {:>5} {:>13} | {:>10} {:>4} | {:>10} {:>4} {:>9}".format(
            espion.nom, adaptatif.nom, cout_reel(robots), manager.total_paye,
            manager.total_paye - cout_reel(robots),
            espion.nb_livraisons, espion.gain,
            adaptatif.nb_livraisons, adaptatif.gain, adaptatif.strategie.marge_max))
    print()
    print("traces completes dans traces_etape2/")

def vickrey():
    os.makedirs("traces_etape3", exist_ok=True)
    print("Etape 3, Vickrey : le gagnant touche la 2e offre. Graine 2026, 20 livraisons")
    print("etape 2 (paye son offre) : cout reel 189 a 191, paye 190 a 198")
    print()

    print("A) 4 honnetes")
    manager, honnetes, _ = jouer(ETAPE1, "traces_etape3/vickrey_honnetes.txt", "vickrey")
    print("cout reel", cout_reel(honnetes), "  paye", manager.total_paye)
    print("gain de chaque robot :",
          ", ".join("{} {}".format(r.nom, r.gain) for r in honnetes))
    print()

    print("B) 1 espion + 3 honnetes, l'espion change de place")
    print("espion  cout reel  paye | livraisons  gain | gain d'un honnete a sa place")
    for k in range(4):
        manager, robots, _ = jouer(tourner([Espion, Honnete, Honnete, Honnete], k),
                                "traces_etape3/vickrey_espion_R{}.txt".format(k + 1), "vickrey")
        espion = robots[k]
        print("{:<7} {:>9} {:>5} | {:>10} {:>5} | {:>6}".format(
            espion.nom, cout_reel(robots), manager.total_paye,
            espion.nb_livraisons, espion.gain, honnetes[k].gain))
    print()

    print("C) 1 espion + 1 adaptatif + 2 honnetes, les places tournent")
    print("espion adapt.  cout reel  paye | espion liv gain | adapt. liv gain marge max"
          " | gain d'un honnete a la place de l'adapt.")
    for k in range(4):
        manager, robots, _ = jouer(tourner([Espion, Adaptatif, Honnete, Honnete], k),
                                "traces_etape3/vickrey_melange_{}.txt".format(k + 1), "vickrey")
        espion, adaptatif = robots[k], robots[(k + 1) % 4]
        print("{:<6} {:<6} {:>10} {:>5} | {:>10} {:>4} | {:>10} {:>4} {:>9} | {:>6}".format(
            espion.nom, adaptatif.nom, cout_reel(robots), manager.total_paye,
            espion.nb_livraisons, espion.gain,
            adaptatif.nb_livraisons, adaptatif.gain, adaptatif.strategie.marge_max,
            honnetes[(k + 1) % 4].gain))
    print()
    print("traces completes dans traces_etape3/")

def mesures_pannes(manager, robots, nb_messages):
    faites = sum(r.nb_livraisons for r in robots)
    return [faites, manager.pannes, cout_reel(robots), manager.total_paye,
            sum(r.gain for r in robots), nb_messages]

def pannes():
    os.makedirs("traces_etape3", exist_ok=True)
    print("Etape 3, pannes : 4 honnetes payes leur offre, graine du monde 2026")
    print("etape 1 : 20 livraisons, cout reel 190, paye 190, 260 messages")
    print()
    entete = "   p   livraisons  pannes  cout reel  paye  gain robots  messages"
    ligne = "{:>4}  {:>11}  {:>6}  {:>9}  {:>4}  {:>11}  {:>8}"

    print("A) graine des pannes 2026")
    print(entete)
    for p in [0, 0.1, 0.2, 0.3]:
        manager, robots, nb = jouer(ETAPE1, "traces_etape3/pannes_p{}.txt".format(p),
                                    proba_panne=p, graine_pannes=GRAINE)
        print(ligne.format(p, *mesures_pannes(manager, robots, nb)))
    print()

    print("B) moyenne sur 20 graines de pannes (1 a 20)")
    print(entete)
    for p in [0, 0.1, 0.2, 0.3]:
        total = [0] * 6
        for graine in range(1, 21):
            manager, robots, nb = jouer(ETAPE1, None, proba_panne=p, graine_pannes=graine)
            total = [a + b for a, b in zip(total, mesures_pannes(manager, robots, nb))]
        print(ligne.format(p, *["{:.1f}".format(x / 20) for x in total]))
    print()

    print("C) detail par robot, p = 0.2, graine des pannes 2026")
    manager, robots, nb = jouer(ETAPE1, None, proba_panne=0.2, graine_pannes=GRAINE)
    print("robot  livraisons  pannes  cout  gain")
    for r in robots:
        print("{:<6} {:>10} {:>7} {:>5} {:>5}".format(
            r.nom, r.nb_livraisons, r.nb_pannes, r.cout_total, r.gain))
    print()
    print("traces completes dans traces_etape3/ (pannes_p0.txt a pannes_p0.3.txt)")

COMMANDES = {"etape1": etape1, "question4": contre_exemple, "optimum": optimum,
             "etape2": etape2, "vickrey": vickrey,
             "pannes": pannes}

if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] in COMMANDES:
        COMMANDES[sys.argv[1]]()
    else:
        print(__doc__.strip())
