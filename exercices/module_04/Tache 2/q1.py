import random
with open("valeur.txt") as fichier:
    for i in range (1000):
        nombre = random.randint(0, 100000)
        fichier.write(str(nombre)) + "\n"
        print("Le fichier valeurs.txt a ete cree avec succes !")
