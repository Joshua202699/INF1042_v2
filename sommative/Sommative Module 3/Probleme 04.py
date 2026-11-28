import random
tirages = 100
compteur_1 = 0
compteur_2 = 0
compteur_3 = 0
compteur_4 = 0
for i in range(tirages):
    nombre = random.randint(1, 4)
    if nombre == 1:
        compteur_1 += 1
    elif nombre == 2:
        compteur_2 += 1
    elif nombre == 3:
        compteur_3 += 1
    else:
        compteur_4 += 1
pourcentage_1 = compteur_1 / tirages * 100
pourcentage_2 = compteur_2 / tirages * 100
pourcentage_3 = compteur_3 / tirages * 100
pourcentage_4 = compteur_4 / tirages * 100
print("Résultats après", tirages, "tirages :")
print("Nombre 1 :", compteur_1, "-", pourcentage_1, "%")
print("Nombre 2 :", compteur_2, "-", pourcentage_2, "%")
print("Nombre 3 :", compteur_3, "-", pourcentage_3, "%")
print("Nombre 4 :", compteur_4, "-", pourcentage_4, "%")