notes = [12, 15, 9, 18, 15, 12]
moyenne = sum(notes) / len(notes)
print("La moyenne est :", moyenne)
frequence_max = 0
valeur_frequence = 0
for note in notes:
    frequence = notes.count(note)
    if frequence > frequence_max:
        frequence_max = frequence
        valeur_frequente = note
        print("La valeur la plus frequente est :", valeur_frequente)
