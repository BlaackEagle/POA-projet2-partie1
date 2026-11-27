import random

class Grille:
    def __init__(self, taille=10):
        self.taille = taille

    def distance(self, a, b):
        """Distance de Manhattan entre deux cases (x, y)."""
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def case_au_hasard(self, rng):
        return (rng.randrange(self.taille), rng.randrange(self.taille))

    def tirer_robots(self, nb, rng):
        """nb positions de depart, toutes differentes."""
        cases = [(x, y) for x in range(self.taille) for y in range(self.taille)]
        return rng.sample(cases, nb)

    def tirer_livraisons(self, nb, rng):
        """Liste de (depart, arrivee), avec depart different de arrivee."""
        livraisons = []
        while len(livraisons) < nb:
            depart = self.case_au_hasard(rng)
            arrivee = self.case_au_hasard(rng)
            if depart != arrivee:
                livraisons.append((depart, arrivee))
        return livraisons

if __name__ == "__main__":
    grille = Grille(10)
    print("distance (0,0)-(9,9) :", grille.distance((0, 0), (9, 9)))
    print("distance (2,5)-(7,1) :", grille.distance((2, 5), (7, 1)))

    #deux tirages avec la meme graine doivent donner le meme monde
    rng = random.Random(2026)
    robots = grille.tirer_robots(4, rng)
    livraisons = grille.tirer_livraisons(20, rng)
    rng2 = random.Random(2026)
    print("meme monde :", robots == grille.tirer_robots(4, rng2)
          and livraisons == grille.tirer_livraisons(20, rng2))

    print("robots :", robots)
    for i, (dep, arr) in enumerate(livraisons, 1):
        print("livraison", i, ":", dep, "->", arr, "trajet", grille.distance(dep, arr))
