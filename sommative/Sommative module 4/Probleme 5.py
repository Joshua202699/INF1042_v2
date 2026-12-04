eleves = [
    {
        "nom": "Ava",
        "niveau": 12,
        "activites": ["programmation", "robotique", "mathématiques"]
    },
    {
        "nom": "Liam",
        "niveau": 11,
        "activites": ["robotique", "sport"]
    },
    {
        "nom": "Emma",
        "niveau": 12,
        "activites": ["programmation", "musique"]
    },
    {
        "nom": "Noah",
        "niveau": 10,
        "activites": ["robotique", "mathématiques", "sport", "musique"]
    }
]

print("Noms des élèves :")

for eleve in eleves:
    print(eleve["nom"])

print("\nÉlèves de 12e année :")

for eleve in eleves:
    if eleve["niveau"] == 12:
        print(eleve["nom"])

activites = set()

for eleve in eleves:
    for activite in eleve["activites"]:
        activites.add(activite)

print("\nActivités uniques :", activites)

meilleur_eleve = max(eleves, key=lambda e: len(e["activites"]))

print("\nÉlève avec le plus d'activités :", meilleur_eleve["nom"])
print("Nombre d'activités :", len(meilleur_eleve["activites"]))

compteur = 0

for eleve in eleves:
    if "robotique" in eleve["activites"]:
        compteur += 1

print("Nombre d'élèves en robotique :", compteur)
