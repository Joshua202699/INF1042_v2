montant = float(input("Entrez le montant de votre achat : "))
if montant < 50:
    rabais = 0
elif montant <= 100:
    rabais = 0.10
else:
    rabais = 0.15
montant_rabais = montant * rabais
sous_total = montant - montant_rabais
taxes = sous_total * 0.13
total = sous_total + taxes
print("Montant initial :", montant, "$")
print("Rabais :", montant_rabais, "$")
print("Taxes :", taxes, "$")
print("Total à payer :", total, "$")