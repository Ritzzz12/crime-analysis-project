import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import mysql.connector


# ============================================================
# 1. CONNECT TO MYSQL
# ============================================================

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Ritesh@1234",
    database="crime_db"
)

query = """
SELECT *
FROM chicago_crime_1
"""

df = pd.read_sql(query, connection)

print(df.head())
print(df.shape)
print(df.columns.tolist())


# ============================================================
# 2. TOTAL NUMBER OF CRIMES PER YEAR
# ============================================================

crime_per_year = df.groupby('year').size()

print("\nCrime per year:")
print(crime_per_year)

plt.figure(figsize=(10, 5))

ax = crime_per_year.plot(
    kind='line',
    marker='o'
)

# Add number above every point
for x, y in zip(crime_per_year.index, crime_per_year.values):
    ax.annotate(
        f'{y}',
        (x, y),
        textcoords="offset points",
        xytext=(0, 8),
        ha='center'
    )

plt.title('Total Number of Crimes per Year')
plt.xlabel('Year')
plt.ylabel('Number of Crimes')
plt.grid(True)

plt.tight_layout()
plt.show()


# ============================================================
# 3. TOP 10 CRIME CATEGORIES
# ============================================================

crime_categories = df['primary_type'].value_counts()

top_10_categories = crime_categories.head(10)

category_percentage = (top_10_categories / len(df)) * 100

category_summary = pd.DataFrame({
    'Count': top_10_categories,
    'Percentage': category_percentage
})

print("\nTop 10 Crime Categories:")
print(category_summary)

plt.figure(figsize=(12, 6))

ax = top_10_categories.plot(kind='bar')

# Add number above every bar
ax.bar_label(
    ax.containers[0],
    fmt='%.0f',
    padding=3
)

plt.title('Top 10 Crime Categories')
plt.xlabel('Crime Category')
plt.ylabel('Number of Crimes')
plt.xticks(rotation=45)

plt.tight_layout()
plt.show()


# ============================================================
# 4. OVERALL ARREST RATE
# ============================================================

arrest_rate = df['arrest'].mean() * 100

print("\nOverall Arrest Rate:", arrest_rate, "%")


# ============================================================
# 5. ARREST RATE BY YEAR
# ============================================================

arrest_rate_by_year = df.groupby('year')['arrest'].mean() * 100

print("\nArrest Rate by Year:")
print(arrest_rate_by_year)

plt.figure(figsize=(10, 5))

ax = arrest_rate_by_year.plot(
    kind='line',
    marker='o'
)

# Add percentage above every point
for x, y in zip(
    arrest_rate_by_year.index,
    arrest_rate_by_year.values
):
    ax.annotate(
        f'{y:.1f}%',
        (x, y),
        textcoords="offset points",
        xytext=(0, 8),
        ha='center'
    )

plt.title('Arrest Rate by Year')
plt.xlabel('Year')
plt.ylabel('Arrest Rate (%)')
plt.grid(True)

plt.tight_layout()
plt.show()


# ============================================================
# 6. CRIME HEATMAP BY MONTH AND DAY OF WEEK
# ============================================================

crime_heatmap = pd.pivot_table(
    df,
    index='Month',
    columns='DayOfWeek',
    values='primary_type',
    aggfunc='count',
    fill_value=0
)

print("\nCrime Heatmap Data:")
print(crime_heatmap)

plt.figure(figsize=(12, 8))

sns.heatmap(
    crime_heatmap,
    annot=True,
    fmt='g',
    cmap='YlOrRd'
)

plt.title('Crime Frequency by Month and Day of Week')
plt.xlabel('Day of Week')
plt.ylabel('Month')

plt.tight_layout()
plt.show()


# ============================================================
# 7. TOP 10 COMMUNITY AREAS
# ============================================================

top_community_areas = df['community_code'].value_counts().head(10)

print("\nTop 10 Community Areas:")
print(top_community_areas)

plt.figure(figsize=(10, 6))

ax = top_community_areas.plot(kind='bar')

# Add number above every bar
ax.bar_label(
    ax.containers[0],
    fmt='%.0f',
    padding=3
)

plt.xlabel("Community Code")
plt.ylabel("Number of Crimes")
plt.title("Top 10 Community Areas by Crime Count")
plt.xticks(rotation=45)

plt.tight_layout()
plt.show()


# ============================================================
# 8. FINAL ANSWERS
# ============================================================

most_frequent_crime = df['primary_type'].value_counts().idxmax()

crime_by_month = df['Month'].value_counts()

highest_crime_month = crime_by_month.idxmax()
highest_crime_count = crime_by_month.max()

print("\n========== ANSWERS ==========")

print("Most frequent crime:", most_frequent_crime)

print("\nArrest rate by year:")
print(arrest_rate_by_year)

print("\nMonth with highest crime:", highest_crime_month)
print("Crime count in that month:", highest_crime_count)