import pandas as pd

df = pd.read_csv("basket.csv")

nombre_joueurs = df["Pos"].value_counts()

print(nombre_joueurs)