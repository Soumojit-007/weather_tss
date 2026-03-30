import pandas as pd

# ------------------ LOAD DATA ------------------
df = pd.read_csv("disaster_events_2026_2030-2.csv")

# ------------------ FIX COLUMN NAMES ------------------
df.columns = df.columns.str.strip()
# print("🔍 Columns found:", df.columns)

# Ensure 'Disaster' column exists
if 'Disaster' not in df.columns:
    for col in df.columns:
        if 'disaster' in col.lower():
            df.rename(columns={col: 'Disaster'}, inplace=True)

if 'Disaster' not in df.columns:
    raise ValueError("❌ 'Disaster' column not found")

# ------------------ STEP 1: BASIC CLEAN ------------------
df['Value'] = df['Value'].round(2)
df['Year'] = df['Month'].astype(str).str.split('-').str[0]

# ------------------ STEP 2: SCALE + SEVERITY (FIXED APPROACH) ------------------

# Instead of groupby.apply (which was breaking), we compute manually
df['Scale'] = 0.0

for disaster in df['Disaster'].unique():
    mask = df['Disaster'] == disaster
    min_val = df.loc[mask, 'Value'].min()
    max_val = df.loc[mask, 'Value'].max()

    if max_val == min_val:
        df.loc[mask, 'Scale'] = 0.0
    else:
        df.loc[mask, 'Scale'] = (
            (df.loc[mask, 'Value'] - min_val) / (max_val - min_val)
        ) * 100

# Severity mapping
def get_severity(scale):
    if scale <= 25:
        return "Low"
    elif scale <= 50:
        return "Medium"
    elif scale <= 75:
        return "High"
    else:
        return "Very High"

df['Scale'] = df['Scale'].round(0).astype(int)
df['Severity'] = df['Scale'].apply(get_severity)

# ------------------ STEP 3: REGION MAPPING ------------------
region_map = {
    "Mumbai": "Asia", "Delhi": "Asia",
    "London": "Europe", "Paris": "Europe",
    "New York City": "America", "Toronto": "America",
    "Vancouver": "America", "Houston": "America"
}

df['Region'] = df['City'].map(region_map).fillna("Other")

# ------------------ STEP 4: ABOVE/BELOW ------------------
# threshold = df['Value'].mean()
# df['Above/Below'] = df['Value'].apply(
#     lambda x: "Above" if x > threshold else "Below"
# )
# ------------------ STEP 4: ABOVE/BELOW (FIXED FINAL) ------------------

# Compute threshold per Disaster using transform (SAFE)
df['Threshold_Disaster'] = df.groupby('Disaster')['Value'].transform('mean')

df['Above/Below'] = df.apply(
    lambda row: "Above" if row['Value'] > row['Threshold_Disaster'] else "Below",
    axis=1
)

# Drop helper column (optional)
df.drop(columns=['Threshold_Disaster'], inplace=True)

# def mark_above_below(group):
#     threshold = group['Value'].mean()
#     if threshold == 0:
#         group['Above/Below']= "Below"
#     else:
#         group['Above/Below']= group['Value'].apply(
#         lambda x : "Above" if x > threshold else "Below"
#     )
#     return group
# df = df.groupby('Disaster' , as_index=False).apply(mark_above_below)
# df = df.reset_index(drop=True)
# ------------------ STEP 5: SAVE FINAL DATASET ------------------
df.to_csv("predicted_crime_corrected.csv", index=False)
print("✅ Main dataset ready!")

# ------------------ STEP 6: ABOVE THRESHOLD CSV ------------------
df_above = df[df['Above/Below'] == 'Above']

print("🔍 Columns before grouping:", df_above.columns)

df_counts = (
    df_above.groupby(['City', 'Disaster', 'Year'])
    .size()
    .reset_index(name='Count')
)
print("Columns after grouping:" , df.columns)
df_counts.to_csv("above_threshold_counts.csv", index=False)
print("✅ Above threshold CSV ready!")