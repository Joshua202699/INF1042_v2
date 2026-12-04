achats = [
    ("Liam", "Galaxy Battle", "PC", 59.99),
    ("Emma", "Speed Zone", "PlayStation", 49.99),
    ("Liam", "Pixel Quest", "Switch", 39.99),
    ("Noah", "Galaxy Battle", "PC", 59.99),
    ("Emma", "Sky Builder", "PC", 29.99),
    ("Olivia", "Speed Zone", "Xbox", 54.99),
    ("Liam", "Sky Builder", "PC", 29.99),
    ("Noah", "Pixel Quest", "Switch", 39.99)
]

print("LISTE DES ACHATS")

for achat in achats:
    nom, jeu, plateforme, prix = achat
    print(f"{nom} a acheté {jeu} sur {plateforme} pour {prix} $")

jeux = set()
plateformes = set()

for achat in achats:
    nom, jeu, plateforme, prix = achat
    jeux.add(jeu)
    plateformes.add(plateforme)

print("\nJeux uniques :", jeux)
print("Plateformes uniques :", plateformes)

depenses = {}

for achat in achats:
    nom, jeu, plateforme, prix = achat

    if nom in depenses:
        depenses[nom] += prix
    else:
        depenses[nom] = prix

total = sum(depenses.values())

print("\nDépenses par client :", depenses)
print("Total dépensé :", round(total, 2), "$")

meilleur_client = max(depenses, key=depenses.get)

print("Client ayant dépensé le plus :", meilleur_client)
print("Montant dépensé :", round(depenses[meilleur_client], 2), "$")

nombre_achats = {}

for achat in achats:
    jeu = achat[1]

    if jeu in nombre_achats:
        nombre_achats[jeu] += 1
    else:
        nombre_achats[jeu] = 1

print("\nNombre d'achats par jeu :", nombre_achats)

print("\nACHATS SUR PC")

for achat in achats:
    if achat[2] == "PC":
        print(achat)

jeu_populaire = max(nombre_achats, key=nombre_achats.get)

print("\n===== RÉSUMÉ FINAL =====")
print("Nombre total d'achats :", len(achats))
print("Jeux uniques :", jeux)
print("Plateformes uniques :", plateformes)
print("Client ayant dépensé le plus :", meilleur_client)
print("Jeu le plus acheté :", jeu_populaire)
