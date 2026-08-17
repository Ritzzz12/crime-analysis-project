# ==========================================
# USE CASE 3 - STATISTICAL INSIGHTS
# ==========================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine


# ==========================================
# LOAD DATA FROM MYSQL
# ==========================================

engine = create_engine(
    "mysql+pymysql://root:Ritesh%401234@localhost/crime_db"
)

df = pd.read_sql(
    "SELECT * FROM chicago_crime_1",
    engine
)


# ==========================================
# CONVERT DATE COLUMN TO DATETIME
# ==========================================

df['Date'] = pd.to_datetime(
    df['date'],
    errors='coerce'
)


# ==========================================
# TASK 1 - CRIME INTENSITY BY TIME
# ==========================================

# IMPORTANT:
# Use Date instead of date because Date is
# the converted datetime column.

df['Hour'] = df['Date'].dt.hour

crimes_by_hour = df.groupby('Hour').size()

print("\nCrimes by Hour:")
print(crimes_by_hour)


# ==========================================
# LINE GRAPH - CRIMES BY HOUR
# ==========================================

plt.figure(figsize=(12, 6))

plt.plot(
    crimes_by_hour.index,
    crimes_by_hour.values,
    marker='o'
)

# Add values above every point
for x, y in zip(
    crimes_by_hour.index,
    crimes_by_hour.values
):
    plt.annotate(
        f'{y}',
        (x, y),
        textcoords="offset points",
        xytext=(0, 8),
        ha='center'
    )

plt.xlabel('Hour of Day')
plt.ylabel('Number of Crimes')
plt.title('Crime Intensity by Hour of Day')

plt.xticks(range(24))

plt.grid(True)

plt.tight_layout()
plt.show()


# ==========================================
# TASK 2 - COMMUNITY AREA CLUSTERS
# ==========================================

crime_by_area = df.groupby(
    'community_code'
).size()


# ==========================================
# NUMPY STATISTICS
# ==========================================

mean_crimes = np.mean(
    crime_by_area.values
)

median_crimes = np.median(
    crime_by_area.values
)

std_crimes = np.std(
    crime_by_area.values
)


print("\nCommunity Area Statistics")

print("Mean:", mean_crimes)
print("Median:", median_crimes)
print("Standard Deviation:", std_crimes)


# ==========================================
# BOX PLOT
# ==========================================

plt.figure(figsize=(8, 5))

box = plt.boxplot(
    crime_by_area.values,
    patch_artist=True
)

plt.ylabel('Number of Crimes')
plt.title('Crime Counts by Community Area')


# ==========================================
# ADD VALUES TO BOX PLOT
# ==========================================

# Extract box plot statistics

q1 = np.percentile(
    crime_by_area.values,
    25
)

median = np.median(
    crime_by_area.values
)

q3 = np.percentile(
    crime_by_area.values,
    75
)

minimum = np.min(
    crime_by_area.values
)

maximum = np.max(
    crime_by_area.values
)


# Display Q1
plt.annotate(
    f'Q1 = {q1:.0f}',
    xy=(1, q1),
    xytext=(1.1, q1),
    va='center'
)


# Display Median
plt.annotate(
    f'Median = {median:.0f}',
    xy=(1, median),
    xytext=(1.1, median),
    va='center'
)


# Display Q3
plt.annotate(
    f'Q3 = {q3:.0f}',
    xy=(1, q3),
    xytext=(1.1, q3),
    va='center'
)


# Display minimum
plt.annotate(
    f'Min = {minimum:.0f}',
    xy=(1, minimum),
    xytext=(0.85, minimum),
    ha='right',
    va='center'
)


# Display maximum
plt.annotate(
    f'Max = {maximum:.0f}',
    xy=(1, maximum),
    xytext=(0.85, maximum),
    ha='right',
    va='center'
)


plt.tight_layout()
plt.show()


# ==========================================
# IQR ANALYSIS
# ==========================================

Q1 = np.percentile(
    crime_by_area.values,
    25
)

Q3 = np.percentile(
    crime_by_area.values,
    75
)

IQR = Q3 - Q1

lower_bound = Q1 - 1.5 * IQR

upper_bound = Q3 + 1.5 * IQR


print("\nIQR Analysis")

print("Q1:", Q1)
print("Q3:", Q3)
print("IQR:", IQR)

print("Lower Bound:", lower_bound)
print("Upper Bound:", upper_bound)


# ==========================================
# FIND OUTLIERS
# ==========================================

outliers = crime_by_area[
    (crime_by_area < lower_bound) |
    (crime_by_area > upper_bound)
]


print("\nOutlier Community Areas:")
print(outliers)


# ==========================================
# TASK 3 - CRIME CROSS-CORRELATION
# ==========================================

numeric_df = df.select_dtypes(
    include=np.number
)


# Remove ID because it is only an identifier

numeric_df = numeric_df.drop(
    columns=['id'],
    errors='ignore'
)


correlation_matrix = numeric_df.corr()


print("\nCorrelation Matrix:")
print(correlation_matrix)


# ==========================================
# CORRELATION HEATMAP
# ==========================================

plt.figure(figsize=(12, 8))

sns.heatmap(
    correlation_matrix,
    annot=True,
    cmap='coolwarm',
    fmt='.2f'
)

plt.title(
    'Crime Feature Correlation Matrix'
)

plt.tight_layout()
plt.show()