import random

nombres = []

for i in range(100):
    nombres.append(random.randint(1, 20))

ensemble = set(nombres)

liste_triee = sorted(list(ensemble))

print("Liste originale :", nombres)
print("Liste sans doublons et triée :", liste_triee)