from messages import Message

class Livreur:
    def __init__(self, nom, position, strategie):
        self.nom = nom
        self.position = position
        self.strategie = strategie
        self.gain = 0
        self.nb_livraisons = 0
        self.cout_total = 0

    def cout(self, grille, livraison):
        """Cases a parcourir : aller au depart puis jusqu'a l'arrivee."""
        depart, arrivee = livraison
        return grille.distance(self.position, depart) + grille.distance(depart, arrivee)

    def repondre(self, grille, livraison, autres):
        """autres : positions des autres robots (seul l'espion s'en sert)."""
        return self.strategie.offre(self.cout(grille, livraison), grille, livraison, autres)

    def recevoir_reponse(self, gagne):
        """accept-proposal (True) ou reject-proposal (False)."""
        self.strategie.resultat(gagne)

    def livrer(self, grille, livraison, paiement):
        cout = self.cout(grille, livraison)
        self.position = livraison[1]
        self.gain += paiement - cout
        self.nb_livraisons += 1
        self.cout_total += cout
        return cout

class Manager:
    def __init__(self, nom, robots, grille, trace, paiement="offre"):
        self.nom = nom
        self.robots = robots
        self.grille = grille
        self.trace = trace
        self.paiement = paiement          #"offre" ou "vickrey"
        self.total_paye = 0
        self.non_faites = 0

    def envoyer(self, t, performative, emetteur, destinataire, contenu=""):
        self.trace.ajouter(Message(t, performative, emetteur, destinataire, contenu))

    def attribuer(self, t, livraison):
        """Un tour de Contract Net pour une livraison. Renvoie le gagnant ou None."""
        depart, arrivee = livraison
        tache = "livraison {} : {}->{}".format(t, depart, arrivee)
        for r in self.robots:
            self.envoyer(t, "cfp", self.nom, r.nom, tache)

        offres = []
        for r in self.robots:
            autres = [o.position for o in self.robots if o is not r]
            offre = r.repondre(self.grille, livraison, autres)
            if offre is None:
                self.envoyer(t, "refuse", r.nom, self.nom)
            else:
                self.envoyer(t, "propose", r.nom, self.nom, "offre {}".format(offre))
                offres.append((offre, r.nom, r))

        if not offres:
            self.non_faites += 1
            return None

        #la plus basse gagne, en cas d'egalite le premier nom
        triees = sorted(offres, key=lambda o: (o[0], o[1]))
        offre, _, gagnant = triees[0]
        prix = offre
        if self.paiement == "vickrey" and len(triees) > 1:
            prix = triees[1][0]           #le gagnant touche la 2e offre
        for o, _, r in offres:
            if r is gagnant and prix != o:
                self.envoyer(t, "accept-proposal", self.nom, r.nom,
                             "offre {}, paye {}".format(o, prix))
            elif r is gagnant:
                self.envoyer(t, "accept-proposal", self.nom, r.nom, "offre {}".format(o))
            else:
                self.envoyer(t, "reject-proposal", self.nom, r.nom, "offre {}".format(o))
            r.recevoir_reponse(r is gagnant)

        cout = gagnant.livrer(self.grille, livraison, prix)
        self.total_paye += prix
        self.envoyer(t, "inform", gagnant.nom, self.nom, "livree, cout reel {}".format(cout))
        return gagnant

    def lancer(self, livraisons):
        for t, livraison in enumerate(livraisons, 1):
            self.attribuer(t, livraison)

if __name__ == "__main__":
    import random
    from environnement import Grille
    from messages import Trace
    from strategies import Honnete

    #essai sur les 3 premieres livraisons 
    grille = Grille(10)
    rng = random.Random(2026)
    positions = grille.tirer_robots(4, rng)
    livraisons = grille.tirer_livraisons(20, rng)
    robots = [Livreur("R{}".format(i + 1), p, Honnete()) for i, p in enumerate(positions)]
    manager = Manager("Manager", robots, grille, Trace())
    manager.lancer(livraisons[:3])
    for r in robots:
        print(r.nom, "position", r.position, "livraisons", r.nb_livraisons,
              "cout", r.cout_total, "gain", r.gain)
