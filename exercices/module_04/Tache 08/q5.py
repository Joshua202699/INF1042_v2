import pandas as pd

df = pd.read_csv("basket.csv")

resultat = df.groupby("Pos")["salary"].agg(["mean", "max", "min"])

print(resultat)