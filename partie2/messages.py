#Les 6 performatives utilisées (CM5).
PERFORMATIVES = ["cfp", "propose", "refuse", "accept-proposal",
                 "reject-proposal", "inform"]

class Message:
    def __init__(self, t, performative, emetteur, destinataire, contenu):
        if performative not in PERFORMATIVES:
            raise ValueError("performative inconnue : " + performative)
        self.t = t                        #numéro de la livraison en cours
        self.performative = performative
        self.emetteur = emetteur
        self.destinataire = destinataire
        self.contenu = contenu            

    def __str__(self):
        return "[t={}] {} {} -> {} {{{}}}".format(
            self.t, self.performative, self.emetteur,
            self.destinataire, self.contenu)

class Trace:
    def __init__(self, afficher=True):
        self.messages = []
        self.afficher = afficher          #False pour ne pas tout imprimer

    def ajouter(self, message):
        self.messages.append(message)
        if self.afficher:
            print(message)

    def ecrire(self, chemin):
        with open(chemin, "w", encoding="utf-8") as f:
            for m in self.messages:
                f.write(str(m) + "\n")

if __name__ == "__main__":
    #Petit essai: un tour de Contract Net écrit à la main.
    trace = Trace()
    trace.ajouter(Message(1, "cfp", "Manager", "R1", "livraison 1 : (2,5)->(7,1)"))
    trace.ajouter(Message(1, "cfp", "Manager", "R2", "livraison 1 : (2,5)->(7,1)"))
    trace.ajouter(Message(1, "propose", "R1", "Manager", "offre 12"))
    trace.ajouter(Message(1, "refuse", "R2", "Manager", ""))
    trace.ajouter(Message(1, "accept-proposal", "Manager", "R1", "offre 12"))
    trace.ajouter(Message(1, "inform", "R1", "Manager", "livrée, coût réel 12"))
    trace.ecrire("trace_essai.txt")
    print(len(trace.messages), "messages écrits dans trace_essai.txt")
