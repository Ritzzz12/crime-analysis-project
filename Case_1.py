import pandas as pd
import numpy as np
from sqlalchemy import create_engine
df=pd.read_csv("chicago_crime_dataset.csv")
print(df.head(10))
print(df.info())
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])
df['date']=pd.to_datetime(df['date'],errors='coerce')
print(df['date'].isnull().sum())
df=df.dropna(subset=['date'])
print(df.isnull().sum())
missing_percent=(
    df.isnull().sum()/len(df)*100
)
print('missing')
print(missing_percent)
num_cols=df.select_dtypes(include=np.number).columns
for col in num_cols:
    df[col]=df[col].fillna(df[col].median())
cat_cols=df.select_dtypes(include="object").columns
for col in cat_cols:
    df[col]=df[col].fillna(df[col].mode()[0])
for col in cat_cols:
    df[col]=(df[col].astype(str).str.strip().str.upper())
df['year']=df['date'].dt.year
df['Month']=df['date'].dt.month
df['DayOfWeek']=df['date'].dt.day_name()
print(df[['date','year','Month','DayOfWeek']].head())
print(df['primary_type'].nunique())
print(df['primary_type'].unique())
invalid_dates=df['date'].isna().sum()
print("Invalid dates:", invalid_dates)
numeric_cols = df.select_dtypes(
    include=np.number
).columns

for col in numeric_cols:

    q1 = np.percentile(
        df[col],
        25
    )

    q3 = np.percentile(
        df[col],
        75
    )

    iqr = q3 - q1

    lower = q1 - 1.5*iqr
    upper = q3 + 1.5*iqr

    outliers = df[
        (df[col] < lower) |
        (df[col] > upper)
    ]

    print(
        col,
        len(outliers)
    )
engine=create_engine("mysql+pymysql://root:Ritesh%401234@localhost:3306/crime_db")
connection = engine.connect()
df.to_sql("chicago_crime_1",con=engine,if_exists="replace",index=False)

