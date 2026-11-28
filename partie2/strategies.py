class Honnete:
    """Annonce son vrai cout."""
    nom = "honnete"

    def offre(self, cout, grille, livraison, autres):
        return cout

    def resultat(self, gagne):
        pass

class Adaptatif(Honnete):
    """Vrai cout + une marge qu'il ajuste (+1 apres victoire, -1 apres defaite)."""
    nom = "adaptatif"

    def __init__(self):
        self.marge = 0
        self.marge_max = 0

    def offre(self, cout, grille, livraison, autres):
        return cout + self.marge

    def resultat(self, gagne):
        if gagne:
            self.marge += 1
            self.marge_max = max(self.marge_max, self.marge)
        else:
            self.marge = max(0, self.marge - 1)

class Espion(Honnete):
    """calcule le cout du moins cher des autres robots (en supposant qu'il est honnete) et offre juste en dessous."""
    nom = "espion"

    def offre(self, cout, grille, livraison, autres):
        if not autres:
            return cout
        depart, arrivee = livraison
        trajet = grille.distance(depart, arrivee)
        concurrent = min(grille.distance(p, depart) for p in autres) + trajet
        if concurrent - 1 > cout:
            return concurrent - 1
        return cout

if __name__ == "__main__":
    import random
    from environnement import Grille
    from messages import Trace
    from agents import Livreur, Manager

    #essai sur les 3 premieres livraisons: R1 espion, R2 adaptatif
    grille = Grille(10)
    rng = random.Random(2026)
    positions = grille.tirer_robots(4, rng)
    livraisons = grille.tirer_livraisons(20, rng)
    strategies = [Espion(), Adaptatif(), Honnete(), Honnete()]
    robots = [Livreur("R{}".format(i + 1), p, s)
              for i, (p, s) in enumerate(zip(positions, strategies))]
    manager = Manager("Manager", robots, grille, Trace())
    manager.lancer(livraisons[:3])
    for r in robots:
        print(r.nom, r.strategie.nom, "livraisons", r.nb_livraisons, "gain", r.gain)
    print("marge de l'adaptatif :", strategies[1].marge)
