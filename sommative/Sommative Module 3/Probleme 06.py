heures = float(input("Combien d'heures avez-vous stationné ? "))
electrique = input("Votre voiture est-elle électrique (oui/non) ? ").lower()

if heures <= 0:
    print("Durée invalide.")

else:
    if heures <= 2:
        prix = 5
    elif heures <= 5:
        prix = 10
    elif heures <= 10:
        prix = 15
    else:
        prix = 20

    if electrique == "oui":
        rabais = prix * 0.20
    else:
        rabais = 0

    total = prix - rabais

    print("Prix initial :", prix, "$")
    print("Rabais :", rabais, "$")
    print("Total à payer :", round(total, 2), "$")
