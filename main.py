import requests
import sqlite3
import pandas as pd
import logging
import schedule
import time
from datetime import datetime
import matplotlib.pyplot as plt


# CONFIGURATION

API_KEY = "YOUR_OPENWEATHER_API_KEY"

CITIES = [
    "Delhi",
    "Mumbai",
    "Chennai",
    "Bangalore",
    "Kolkata"
]

DATABASE_NAME = "weather_data.db"


# LOGGING

logging.basicConfig(
    filename="system.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# DATABASE CREATION

def create_database():

    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS weather_data(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        city TEXT,
        timestamp TEXT,
        temperature REAL,
        humidity INTEGER,
        pressure INTEGER,
        wind_speed REAL,
        condition TEXT
    )
    """)

    conn.commit()
    conn.close()

    logging.info("Database Created Successfully")


# FETCH WEATHER DATA

def fetch_weather(city):

    url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        return {
            "city": city,
            "timestamp": datetime.now(),
            "temperature": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "pressure": data["main"]["pressure"],
            "wind_speed": data["wind"]["speed"],
            "condition": data["weather"][0]["description"]
        }

    except Exception as e:

        logging.error(f"API Error for {city}: {e}")

        return None


# EXTRACT

def extract():

    weather_records = []

    for city in CITIES:

        data = fetch_weather(city)

        if data:
            weather_records.append(data)

    return weather_records


# TRANSFORM

def transform(records):

    df = pd.DataFrame(records)

    df.drop_duplicates(inplace=True)

    df.dropna(inplace=True)

    return df


# VALIDATION

def validate(df):

    if df.isnull().sum().sum() == 0:

        print("Validation Successful")

        logging.info("Validation Successful")

    else:

        print("Missing Values Found")

        logging.warning("Missing Values Found")


# LOAD TO DATABASE

def load(df):

    conn = sqlite3.connect(DATABASE_NAME)

    df.to_sql(
        "weather_data",
        conn,
        if_exists="append",
        index=False
    )

    conn.close()

    logging.info("Data Loaded Successfully")


# ALERT SYSTEM

def temperature_alert(temp, city):

    if temp > 40:

        print(f"High Temperature Alert in {city}")

    elif temp < 5:

        print(f"Low Temperature Alert in {city}")



# REPORT GENERATOR

def generate_report():

    conn = sqlite3.connect(DATABASE_NAME)

    query = """
    SELECT
    city,
    AVG(temperature) AS avg_temp,
    AVG(humidity) AS avg_humidity
    FROM weather_data
    GROUP BY city
    """

    report = pd.read_sql(query, conn)

    print("\n===== WEATHER REPORT =====")
    print(report)

    report.to_csv(
        "weather_report.csv",
        index=False
    )

    conn.close()

    logging.info("Report Generated Successfully")


# ANALYTICS FUNCTIONS

def average_temperature():

    conn = sqlite3.connect(DATABASE_NAME)

    query = """
    SELECT city,
    AVG(temperature)
    FROM weather_data
    GROUP BY city
    """

    result = pd.read_sql(query, conn)

    print("\nAverage Temperature")

    print(result)

    conn.close()


def maximum_temperature():

    conn = sqlite3.connect(DATABASE_NAME)

    query = """
    SELECT *
    FROM weather_data
    ORDER BY temperature DESC
    LIMIT 1
    """

    result = pd.read_sql(query, conn)

    print("\nHighest Temperature")

    print(result)

    conn.close()


def maximum_humidity():

    conn = sqlite3.connect(DATABASE_NAME)

    query = """
    SELECT *
    FROM weather_data
    ORDER BY humidity DESC
    LIMIT 1
    """

    result = pd.read_sql(query, conn)

    print("\nHighest Humidity")

    print(result)

    conn.close()


# HEALTH CHECK

def health_check():

    try:

        conn = sqlite3.connect(DATABASE_NAME)

        conn.execute("SELECT 1")

        conn.close()

        print("Database Healthy")

        logging.info("Health Check Successful")

    except Exception as e:

        print("Database Error")

        logging.error(str(e))


# GRAPH VISUALIZATION

def plot_graph():

    conn = sqlite3.connect(DATABASE_NAME)

    query = """
    SELECT city,
    AVG(temperature) avg_temp
    FROM weather_data
    GROUP BY city
    """

    df = pd.read_sql(query, conn)

    plt.figure(figsize=(8,5))

    plt.bar(
        df["city"],
        df["avg_temp"]
    )

    plt.xlabel("City")

    plt.ylabel("Temperature")

    plt.title("Average Temperature")

    plt.show()

    conn.close()


# MONITORING

def monitoring():

    print("System Running Properly")

    logging.info("Monitoring Successful")


# MAIN PIPELINE

def run_pipeline():

    print("\nStarting ETL Pipeline...")

    create_database()

    records = extract()

    if len(records) == 0:

        print("No Data Retrieved")

        return

    df = transform(records)

    validate(df)

    load(df)

    for index, row in df.iterrows():

        temperature_alert(
            row["temperature"],
            row["city"]
        )

    generate_report()

    average_temperature()

    maximum_temperature()

    maximum_humidity()

    health_check()

    monitoring()

    print("\nPipeline Completed Successfully")

    logging.info("Pipeline Completed")


# SQL QUERY FUNCTIONS

def total_records():

    conn = sqlite3.connect(DATABASE_NAME)

    query = """
    SELECT COUNT(*) AS total_records
    FROM weather_data
    """

    result = pd.read_sql(query, conn)

    print("\nTotal Records")
    print(result)

    conn.close()


def rainy_weather():

    conn = sqlite3.connect(DATABASE_NAME)

    query = """
    SELECT *
    FROM weather_data
    WHERE condition LIKE '%rain%'
    """

    result = pd.read_sql(query, conn)

    print("\nRainy Weather Data")
    print(result)

    conn.close()


# SCHEDULER

def schedule_pipeline():

    schedule.every(1).hours.do(run_pipeline)

    print("Scheduler Started")

    while True:

        schedule.run_pending()

        time.sleep(1)


# MENU SYSTEM

def menu():

    while True:

        print("\n WEATHER DATA PIPELINE ")
        print("1. Run Pipeline")
        print("2. Generate Report")
        print("3. Average Temperature")
        print("4. Maximum Temperature")
        print("5. Maximum Humidity")
        print("6. Plot Graph")
        print("7. Health Check")
        print("8. Total Records")
        print("9. Rainy Weather")
        print("10. Start Scheduler")
        print("0. Exit")

        choice = input("\nEnter Choice : ")

        if choice == "1":
            run_pipeline()

        elif choice == "2":
            generate_report()

        elif choice == "3":
            average_temperature()

        elif choice == "4":
            maximum_temperature()

        elif choice == "5":
            maximum_humidity()

        elif choice == "6":
            plot_graph()

        elif choice == "7":
            health_check()

        elif choice == "8":
            total_records()

        elif choice == "9":
            rainy_weather()

        elif choice == "10":
            schedule_pipeline()

        elif choice == "0":

            print("Program Closed")
            break

        else:

            print("Invalid Choice")


# MAIN FUNCTION

if __name__ == "__main__":

    print("\nWeather Data Pipeline System")

    menu()