import random

victoires = 0
defaites = 0
egalites = 0

while True:
    joueur = input("Choisissez pierre, papier ou ciseaux (ou quitter) : ").lower()

    if joueur == "quitter":
        break

    if joueur not in ["pierre", "papier", "ciseaux"]:
        print("Choix invalide !")
        continue

    ordinateur = random.choice(["pierre", "papier", "ciseaux"])

    print("L'ordinateur a choisi :", ordinateur)

    if joueur == ordinateur:
        print("Égalité !")
        egalites += 1

    elif (joueur == "pierre" and ordinateur == "ciseaux") or \
         (joueur == "papier" and ordinateur == "pierre") or \
         (joueur == "ciseaux" and ordinateur == "papier"):
        print("Tu as gagné !")
        victoires += 1

    else:
        print("Tu as perdu !")
        defaites += 1

print("\nRésultats finaux :")
print("Victoires :", victoires)
print("Défaites :", defaites)
print("Égalités :", egalites)
