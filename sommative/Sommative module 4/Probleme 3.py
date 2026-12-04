liste_a = ["Batterie", "Basse", "Piano", "Basse", "Guitare", "Batterie"]
liste_b = ["Piano", "Voix", "Guitare", "Synthé", "Piano"]

ensemble_a = set(liste_a)
ensemble_b = set(liste_b)

print("Instruments de la liste A :", ensemble_a)
print("Instruments de la liste B :", ensemble_b)

communs = ensemble_a.intersection(ensemble_b)
print("Instruments communs :", communs)

uniques = ensemble_a.symmetric_difference(ensemble_b)
print("Instruments dans une seule liste :", uniques)

combines = ensemble_a.union(ensemble_b)
print("Tous les instruments uniques :", combines)
