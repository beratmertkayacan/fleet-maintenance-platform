import pandas as pd

df = pd.read_csv("data/SDR-2025.csv", dtype=str)

print(df.shape)  # satır x sütun
print("Tekrar: ", df["OperatorControlNumber"].duplicated().sum())
print(
    df[["AircraftSerialNumber", "JASCCode", "Discrepancy"]].isna().mean() * 100
)  # Boş oranı

print("Kısa metin:", (df["Discrepancy"].str.len() < 10).sum())

print(
    "En sık gruplar", df["JASCCode"].str[:2].value_counts(normalize=True).head(10) * 100
)
