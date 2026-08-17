from flask import Flask, render_template, request, jsonify
import mysql.connector
import pandas as pd
import numpy as np
from datetime import datetime
from sqlalchemy import create_engine, text
DB_USER = "root"
DB_PASSWORD = "Ritesh@1234"
DB_HOST = "localhost"
DB_PORT = 3306
DB_NAME = "crime_db"

engine = create_engine(
    f"mysql+pymysql://{DB_USER}:Ritesh%401234@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

app = Flask(__name__)

# =========================================================
# MYSQL CONFIGURATION
# =========================================================

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Ritesh@1234",
    "database": "crime_db"
}

TABLE_NAME = "chicago_crime_1"


# =========================================================
# DATABASE CONNECTION
# =========================================================

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


# =========================================================
# GET COMPLETE DATAFRAME
# =========================================================

def get_dataframe():

    conn = get_connection()

    df = pd.read_sql(
        f"SELECT * FROM `{TABLE_NAME}`",
        conn
    )

    conn.close()

    return df


# =========================================================
# GET TABLE COLUMNS
# =========================================================

def get_columns():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        f"DESCRIBE `{TABLE_NAME}`"
    )

    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return [
        {
            "name": row[0],
            "type": row[1],
            "nullable": row[2],
            "key": row[3],
            "default": row[4],
            "extra": row[5]
        }
        for row in rows
    ]


# =========================================================
# CASE 4 - CREATE SUMMARY TABLES AND VIEWS
# =========================================================

def setup_case4():

    conn = get_connection()
    cursor = conn.cursor()

    # -----------------------------------------------------
    # SUMMARY TABLE 1 - CRIME YEARLY
    # -----------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS crime_yearly_summary (
            year INT PRIMARY KEY,
            crime_count INT
        )
    """)

    cursor.execute("DELETE FROM crime_yearly_summary")

    cursor.execute(f"""
        INSERT INTO crime_yearly_summary (year, crime_count)
        SELECT
            year,
            COUNT(*)
        FROM `{TABLE_NAME}`
        GROUP BY year
        ORDER BY year
    """)

    # -----------------------------------------------------
    # SUMMARY TABLE 2 - CRIME CATEGORY
    # -----------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS crime_category_summary (
            primary_type VARCHAR(255) PRIMARY KEY,
            crime_count INT,
            percentage DECIMAL(10,2)
        )
    """)

    cursor.execute("DELETE FROM crime_category_summary")

    cursor.execute(f"""
        INSERT INTO crime_category_summary
            (primary_type, crime_count, percentage)
        SELECT
            primary_type,
            COUNT(*) AS crime_count,
            ROUND(
                COUNT(*) * 100.0 /
                (SELECT COUNT(*) FROM `{TABLE_NAME}`),
                2
            ) AS percentage
        FROM `{TABLE_NAME}`
        GROUP BY primary_type
        ORDER BY crime_count DESC
    """)

    # -----------------------------------------------------
    # SUMMARY TABLE 3 - ARREST YEARLY
    # -----------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS arrest_yearly_summary (
            year INT PRIMARY KEY,
            arrest_count INT
        )
    """)

    cursor.execute("DELETE FROM arrest_yearly_summary")

    cursor.execute(f"""
        INSERT INTO arrest_yearly_summary (year, arrest_count)
        SELECT
            year,
            SUM(
                CASE
                    WHEN arrest = 1
                    OR LOWER(CAST(arrest AS CHAR)) = 'true'
                    THEN 1
                    ELSE 0
                END
            )
        FROM `{TABLE_NAME}`
        GROUP BY year
        ORDER BY year
    """)

    # -----------------------------------------------------
    # VIEW 1
    # -----------------------------------------------------

    cursor.execute("DROP VIEW IF EXISTS vw_crime_yearly")

    cursor.execute("""
        CREATE VIEW vw_crime_yearly AS
        SELECT
            year,
            crime_count
        FROM crime_yearly_summary
    """)

    # -----------------------------------------------------
    # VIEW 2
    # -----------------------------------------------------

    cursor.execute("DROP VIEW IF EXISTS vw_crime_by_category")

    cursor.execute("""
        CREATE VIEW vw_crime_by_category AS
        SELECT
            primary_type,
            crime_count,
            percentage
        FROM crime_category_summary
    """)

    conn.commit()

    cursor.close()
    conn.close()


# =========================================================
# DASHBOARD
# =========================================================

@app.route("/")
def index():
    return render_template("index.html")


# =========================================================
# DASHBOARD DATA
# =========================================================

@app.route("/api/dashboard")
def dashboard():

    df = get_dataframe()

    # -----------------------------------------------------
    # DATE CONVERSION
    # -----------------------------------------------------

    date_column = None

    for column in df.columns:

        if column.lower() == "date":
            date_column = column
            break

    if date_column:

        df[date_column] = pd.to_datetime(
            df[date_column],
            errors="coerce"
        )

    # -----------------------------------------------------
    # TOTAL CRIMES
    # -----------------------------------------------------

    total_crimes = len(df)

    # -----------------------------------------------------
    # MOST FREQUENT CRIME
    # -----------------------------------------------------

    if "primary_type" in df.columns:

        most_frequent_crime = (
            df["primary_type"]
            .dropna()
            .astype(str)
            .str.strip()
            .value_counts()
            .idxmax()
        )

    else:

        most_frequent_crime = "N/A"

    # -----------------------------------------------------
    # ARREST RATE
    # -----------------------------------------------------

    arrest_rate = 0

    if "arrest" in df.columns:

        arrest_values = (
            df["arrest"]
            .astype(str)
            .str.lower()
            .str.strip()
        )

        arrest_bool = arrest_values.isin(
            ["1", "true", "yes"]
        )

        arrest_rate = round(
            arrest_bool.mean() * 100,
            2
        )

    # -----------------------------------------------------
    # YEAR DATA
    # -----------------------------------------------------

    crime_per_year = {}

    if "year" in df.columns:

        temp = pd.to_numeric(
            df["year"],
            errors="coerce"
        )

        crime_per_year = (
            temp.dropna()
            .astype(int)
            .value_counts()
            .sort_index()
            .to_dict()
        )

    # -----------------------------------------------------
    # TOP 10 CRIME CATEGORIES
    # -----------------------------------------------------

    top_categories = {}

    if "primary_type" in df.columns:

        top_categories = (
            df["primary_type"]
            .dropna()
            .astype(str)
            .str.strip()
            .value_counts()
            .head(10)
            .to_dict()
        )

    # -----------------------------------------------------
    # ARREST RATE BY YEAR
    # -----------------------------------------------------

    arrest_by_year = {}

    if "year" in df.columns and "arrest" in df.columns:

        temp = df.copy()

        temp["_year"] = pd.to_numeric(
            temp["year"],
            errors="coerce"
        )

        arrest_values = (
            temp["arrest"]
            .astype(str)
            .str.lower()
            .str.strip()
        )

        temp["_arrest"] = arrest_values.isin(
            ["1", "true", "yes"]
        )

        arrest_by_year = (
            temp.dropna(subset=["_year"])
            .groupby("_year")["_arrest"]
            .mean()
            .mul(100)
            .round(2)
            .to_dict()
        )

        arrest_by_year = {
            int(k): float(v)
            for k, v in arrest_by_year.items()
        }

    # -----------------------------------------------------
    # TOP 10 COMMUNITY AREAS
    # -----------------------------------------------------

    community_areas = {}

    if "community_code" in df.columns:

        community_areas = (
            df["community_code"]
            .dropna()
            .astype(str)
            .value_counts()
            .head(10)
            .to_dict()
        )

    # -----------------------------------------------------
    # MONTH × DAY OF WEEK HEATMAP
    # -----------------------------------------------------

    heatmap = {}

    if "Month" in df.columns and "DayOfWeek" in df.columns:

        temp = df.copy()

        pivot = pd.pivot_table(
            temp,
            index="Month",
            columns="DayOfWeek",
            values="primary_type"
            if "primary_type" in temp.columns
            else temp.columns[0],
            aggfunc="count",
            fill_value=0
        )

        heatmap = {
            str(index): {
                str(column): int(value)
                for column, value in row.items()
            }
            for index, row in pivot.to_dict("index").items()
        }

    # -----------------------------------------------------
    # CASE 3 - CRIMES BY HOUR
    # -----------------------------------------------------

    crimes_by_hour = {}

    if date_column:

        temp = df.copy()

        temp["_hour"] = temp[date_column].dt.hour

        crimes_by_hour = (
            temp["_hour"]
            .dropna()
            .value_counts()
            .sort_index()
            .to_dict()
        )

        crimes_by_hour = {
            int(k): int(v)
            for k, v in crimes_by_hour.items()
        }

    # -----------------------------------------------------
    # CASE 3 - COMMUNITY STATISTICS
    # -----------------------------------------------------

    statistics = {}

    outliers = {}

    if "community_code" in df.columns:

        crime_by_area = (
            df.groupby("community_code")
            .size()
        )

        values = crime_by_area.values

        if len(values) > 0:

            mean_value = np.mean(values)
            median_value = np.median(values)
            std_value = np.std(values)

            q1 = np.percentile(values, 25)
            q3 = np.percentile(values, 75)

            iqr = q3 - q1

            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr

            statistics = {
                "mean": round(float(mean_value), 2),
                "median": round(float(median_value), 2),
                "std": round(float(std_value), 2),
                "q1": round(float(q1), 2),
                "q3": round(float(q3), 2),
                "iqr": round(float(iqr), 2),
                "lower_bound": round(float(lower_bound), 2),
                "upper_bound": round(float(upper_bound), 2)
            }

            found_outliers = crime_by_area[
                (crime_by_area < lower_bound) |
                (crime_by_area > upper_bound)
            ]

            outliers = {
                str(index): int(value)
                for index, value in found_outliers.items()
            }

    # -----------------------------------------------------
    # CORRELATION MATRIX
    # -----------------------------------------------------

    correlation = {}

    numeric_df = df.select_dtypes(
        include=np.number
    ).copy()

    numeric_df = numeric_df.drop(
        columns=["id"],
        errors="ignore"
    )

    if not numeric_df.empty:

        matrix = numeric_df.corr()

        correlation = {
            str(index): {
                str(column):
                    None if pd.isna(value)
                    else round(float(value), 3)
                for column, value in row.items()
            }
            for index, row in matrix.to_dict("index").items()
        }

    # -----------------------------------------------------
    # HIGHEST CRIME MONTH
    # -----------------------------------------------------

    highest_crime_month = "N/A"

    if "Month" in df.columns:

        month_counts = (
            df["Month"]
            .dropna()
            .value_counts()
        )

        if not month_counts.empty:

            highest_crime_month = int(
                month_counts.idxmax()
            )

    # -----------------------------------------------------
    # CASE 1 - MISSING VALUES
    # -----------------------------------------------------

    missing_values = {}

    for column in df.columns:

        count = int(
            df[column].isna().sum()
        )

        percentage = round(
            (count / len(df)) * 100,
            2
        ) if len(df) else 0

        missing_values[column] = {
            "count": count,
            "percentage": percentage
        }

    columns_above_50 = [
        column
        for column, data in missing_values.items()
        if data["percentage"] > 50
    ]

    # -----------------------------------------------------
    # CASE 1 - UNIQUE CRIME TYPES
    # -----------------------------------------------------

    unique_crime_types = 0

    if "primary_type" in df.columns:

        unique_crime_types = int(
            df["primary_type"]
            .dropna()
            .astype(str)
            .str.strip()
            .nunique()
        )

    # -----------------------------------------------------
    # CASE 1 - DATE ANOMALIES
    # -----------------------------------------------------

    date_anomalies = 0

    if date_column:

        date_anomalies = int(
            df[date_column].isna().sum()
        )

    # -----------------------------------------------------
    # RETURN EVERYTHING
    # -----------------------------------------------------

    return jsonify({

        "totalCrimes": total_crimes,

        "mostFrequentCrime":
            most_frequent_crime,

        "arrestRate":
            arrest_rate,

        "highestCrimeMonth":
            highest_crime_month,

        "crimePerYear":
            crime_per_year,

        "topCategories":
            top_categories,

        "arrestByYear":
            arrest_by_year,

        "communityAreas":
            community_areas,

        "heatmap":
            heatmap,

        "crimesByHour":
            crimes_by_hour,

        "statistics":
            statistics,

        "outliers":
            outliers,

        "correlation":
            correlation,

        "missingValues":
            missing_values,

        "columnsAbove50":
            columns_above_50,

        "uniqueCrimeTypes":
            unique_crime_types,

        "dateAnomalies":
            date_anomalies,

        "columns":
            get_columns()
    })


@app.route("/api/case4")
def case4():

    with engine.connect() as connection:

        # ==========================================
        # 1. Crime Count Per Year
        # ==========================================

        yearly_result = connection.execute(text("""
            SELECT
                year,
                COUNT(*) AS crime_count
            FROM chicago_crime_1
            GROUP BY year
            ORDER BY year
        """))

        yearly = [
            {
                "year": row.year,
                "count": row.crime_count
            }
            for row in yearly_result
        ]


        # ==========================================
        # 2. Top 5 Crime Types + Percentage
        # ==========================================

        category_result = connection.execute(text("""
            SELECT
                primary_type,
                COUNT(*) AS crime_count,
                ROUND(
                    COUNT(*) * 100.0 /
                    (SELECT COUNT(*) FROM chicago_crime_1),
                    2
                ) AS percentage
            FROM chicago_crime_1
            GROUP BY primary_type
            ORDER BY crime_count DESC
            LIMIT 5
        """))

        top5 = [
            {
                "primary_type": row.primary_type,
                "count": row.crime_count,
                "percentage": float(row.percentage)
            }
            for row in category_result
        ]


        # ==========================================
        # 3. Arrest Count Per Year
        # ==========================================

        arrest_result = connection.execute(text("""
            SELECT
                year,
                SUM(
                    CASE
                        WHEN arrest = 1 THEN 1
                        ELSE 0
                    END
                ) AS arrest_count
            FROM chicago_crime_1
            GROUP BY year
            ORDER BY year
        """))

        arrest = [
            {
                "year": row.year,
                "count": row.arrest_count
            }
            for row in arrest_result
        ]


    return jsonify({
        "yearly": yearly,
        "top5": top5,
        "arrest": arrest
    })

# =========================================================
# CRUD - GET RECORDS
# =========================================================

@app.route("/api/crimes")
def get_crimes():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        f"SELECT * FROM `{TABLE_NAME}` LIMIT 500"
    )

    records = cursor.fetchall()

    cursor.close()
    conn.close()

    for record in records:

        for key, value in record.items():

            if isinstance(value, (datetime, pd.Timestamp)):

                record[key] = value.strftime(
                    "%Y-%m-%d %H:%M:%S"
                )

    return jsonify(records)


# =========================================================
# CRUD - ADD
# =========================================================

@app.route("/api/crimes", methods=["POST"])
def add_crime():

    data = request.json

    columns = get_columns()

    allowed_columns = [
        column["name"]
        for column in columns
    ]

    insert_columns = []
    values = []

    for column in allowed_columns:

        if column in data:

            if data[column] != "":

                insert_columns.append(column)
                values.append(data[column])

    if not insert_columns:

        return jsonify({
            "error": "No data provided"
        }), 400

    placeholders = ", ".join(
        ["%s"] * len(values)
    )

    column_sql = ", ".join(
        f"`{column}`"
        for column in insert_columns
    )

    query = f"""
        INSERT INTO `{TABLE_NAME}`
        ({column_sql})
        VALUES ({placeholders})
    """

    conn = get_connection()
    cursor = conn.cursor()

    try:

        cursor.execute(
            query,
            values
        )

        conn.commit()

        new_id = cursor.lastrowid

    except Exception as e:

        conn.rollback()

        cursor.close()
        conn.close()

        return jsonify({
            "error": str(e)
        }), 400

    cursor.close()
    conn.close()

    return jsonify({
        "message": "Crime added successfully",
        "id": new_id
    })


# =========================================================
# CRUD - EDIT
# =========================================================

@app.route("/api/crimes/<int:record_id>", methods=["PUT"])
def update_crime(record_id):

    data = request.json

    columns = get_columns()

    allowed_columns = [
        column["name"]
        for column in columns
        if column["name"].lower() != "id"
    ]

    update_columns = []
    values = []

    for column in allowed_columns:

        if column in data:

            update_columns.append(
                f"`{column}` = %s"
            )

            values.append(
                data[column]
            )

    if not update_columns:

        return jsonify({
            "error": "No fields to update"
        }), 400

    values.append(record_id)

    query = f"""
        UPDATE `{TABLE_NAME}`
        SET {", ".join(update_columns)}
        WHERE id = %s
    """

    conn = get_connection()
    cursor = conn.cursor()

    try:

        cursor.execute(
            query,
            values
        )

        conn.commit()

    except Exception as e:

        conn.rollback()

        cursor.close()
        conn.close()

        return jsonify({
            "error": str(e)
        }), 400

    cursor.close()
    conn.close()

    return jsonify({
        "message": "Crime updated successfully"
    })


# =========================================================
# CRUD - DELETE
# =========================================================

@app.route("/api/crimes/<int:record_id>", methods=["DELETE"])
def delete_crime(record_id):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        cursor.execute(
            f"""
            DELETE FROM `{TABLE_NAME}`
            WHERE id = %s
            """,
            (record_id,)
        )

        conn.commit()

    except Exception as e:

        conn.rollback()

        cursor.close()
        conn.close()

        return jsonify({
            "error": str(e)
        }), 400

    cursor.close()
    conn.close()

    return jsonify({
        "message": "Crime deleted successfully"
    })


# =========================================================
# START APPLICATION
# =========================================================

if __name__ == "__main__":

    try:

        setup_case4()

        print(
            "Case 4 summary tables and views created successfully."
        )

    except Exception as e:

        print(
            "Case 4 setup error:",
            e
        )

    app.run(
        debug=True,
        port=5004
    )