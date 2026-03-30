import pandas as pd
df_pie = pd.read_csv("above_threshold_counts.csv")
# print(df_pie[(df_pie["City"] == "Zurich") & (df_pie["Year"]== 2026)])
print(df_pie[df_pie["City"]=="Zurich"])