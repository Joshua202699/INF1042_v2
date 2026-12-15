import pandas as pd

df = pd.read_csv("basket.csv")

resultat = df.groupby(["Team", "Country"]).size()

print(resultat)