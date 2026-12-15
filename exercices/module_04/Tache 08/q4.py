import pandas as pd

df = pd.read_csv("basket.csv")

top_salaires = df.nlargest(10, "salary")[["Team", "salary"]]

print(top_salaires)