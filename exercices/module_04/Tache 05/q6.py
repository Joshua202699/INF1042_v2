matchs = (
("Tigres", "Lynx", 25, 18),
("Aigles", "Pantheres", 22, 25)
("Tigres", "Panthères", 25, 23),
("Lynx", "Aigles", 19, 25),
("Tigres", "Aigles", 21, 25),
("Lynx", "Pantheres", 25, 20)
)
victoires = {
    "Tigres": 1,
    "Lynx": 1,
    "Aigles": 2,
    "Pantheres": 1
}

defaites = {
    "Tigres": 1,
    "Lynx": 1,
    "Aigles": 0,
    "Pantheres": 1
}

points = {
    "Tigres": 71,
    "Lynx": 62,
    "Aigles": 72,
    "Pantheres": 68
}

for equipe1, equipe2, score1, score2 in matchs:

    points[equipe1] += score1
    points[equipe2] += score2

    if score1 > score2:
        gagnant = equipe1
        perdant = equipe2
        victoires[equipe1] += 1
        defaites[equipe2] += 1
    else:
        gagnant = equipe2
        perdant = equipe1
        victoires[equipe2] += 1
        defaites[equipe1] += 1

    print(f"Les {gagnant} ont battu les {perdant} par {max(score1, score2)} à {min(score1, score2)}.")

print("\n--- Bilan des équipes ---")

for equipe in victoires:
    print(equipe, ":", victoires[equipe], "victoires et", defaites[equipe], "défaites")

maximum_victoires = max(victoires.values())

print("\nÉquipe(s) avec le plus de victoires :")

for equipe in victoires:
    if victoires[equipe] == maximum_victoires:
        print(equipe)

print("\n--- Points marqués ---")

for equipe in points:
    print(equipe, ":", points[equipe], "points")

maximum_points = max(points.values())

print("\nÉquipe(s) avec le plus de points :")

for equipe in points:
    if points[equipe] == maximum_points:
        print(equipe)

print("\n--- Résultat final du tournoi ---")

for equipe in victoires:
    if victoires[equipe] > defaites[equipe]:
        print(equipe, "a terminé avec plus de victoires que de défaites.")

    elif victoires[equipe] == defaites[equipe]:
        print(equipe, "a terminé avec autant de victoires que de défaites.")

    else:
        print(equipe, "a terminé avec plus de défaites que de victoires.")
