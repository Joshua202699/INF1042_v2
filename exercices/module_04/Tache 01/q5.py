phrase = input("Entrez une phrase :")
voyelles = "aeiouy"
compteur = 0
for letter in phrase.lower():
    if letter in voyelles:
        compteur += 1
        print("Nombre total de voyelles :", compteur)