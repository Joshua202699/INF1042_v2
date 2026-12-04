inventaire = {
    "stylos": 24,
    "cahiers": 15,
    "gommes": 10
}

print("Quantité de cahiers :", inventaire["cahiers"])

inventaire["marqueurs"] = 18

inventaire["stylos"] = 30

del inventaire["gommes"]

print("\nInventaire mis à jour :")

for produit, quantite in inventaire.items():
    print(produit, ":", quantite)

total = sum(inventaire.values())

print("Nombre total d'articles :", total)
