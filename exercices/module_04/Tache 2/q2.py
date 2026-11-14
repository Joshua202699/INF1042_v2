with open("valeurs.txt", "r") as fichier:
    valeurs = []
    for line in fichier:
        nombre = int(ligne)
        valeurs.append(nombre)
        maximum = max(valeurs)
        minimum = min(valeurs)
        moyenne = sum(valeurs) / len(valeurs)
        print("Valeur maximale :" maximum)
        print("Valeur minimale :" minimum)
        print("Moyenne :", moyenne)
