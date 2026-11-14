with open("valeurs.txt", "r") as fichier:
    with open("bas.txt", "w") as fichier_bas:
        with open("haut.txt", "w") as fichier_haut:
            for ligne in fichier:
                nombre = int(ligne)
                if nombre < 50000
                    fichier_bas.write(str(nombre) + "\n")
                else:
                    fichier_haut.write(str(nombre) + "\n")
                    print("Les fichiers bas.txt et haut.txt ont ete crees !")
                    