import pandas as pd

df = pd.read_parquet("brick/data.parquet")
print("Columns:", df.columns.tolist())

for col in df.columns:
    print(f"Column: {col}")
    val = str(df[col].iloc[0])
    if len(val) > 100:
        val = val[:100] + "..."
    print(f"  Sample: {val}")
