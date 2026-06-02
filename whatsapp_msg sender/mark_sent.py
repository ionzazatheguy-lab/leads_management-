import pandas as pd

CSV_FILE = "../leads.csv"

df = pd.read_csv(CSV_FILE, encoding="utf-8-sig")

total = len(df)
print(f"Total contacts: {total}")
print(df[["Business Name", "Status"]].to_string())

n = int(input("\nMark rows 1 to which number as 'Sent'? "))

df.loc[:n-1, "Status"] = "Sent"

df.to_csv(CSV_FILE, index=False, encoding="utf-8-sig")
print(f"✅ Rows 1 to {n} marked as Sent and saved.")