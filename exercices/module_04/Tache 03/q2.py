import math

def distance(point):
    x, y = point
    resultat = math.sqrt(x**2 + y**2)
    return resultat

point = (3, 4)
print("Distance :", distance(point))