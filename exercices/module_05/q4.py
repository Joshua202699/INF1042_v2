formes = [
    Cercle(5),
    Triangle(5),
    Rectangle(5),
    Pentagone(5),
    Hexagone(5),
    Heptagone(5),
    Octogone(5)
]

for forme in formes:
    print("Forme :", forme.__class__.__name__)
    print("Périmètre :", forme.perimetre())
    print("Aire :", forme.aire())
    print("-------------------")