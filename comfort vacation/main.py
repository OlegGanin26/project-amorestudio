from fastapi import FastAPI, HTTPException
from database import get_database_connection

app = FastAPI(title="Комфортный отдых", description="API для управления базой данных 'comfort vacation'")

@app.get("/countries")
def get_countries():
    connection = get_database_connection()
    if connection is None:
        raise HTTPException(status_code=500, detail="Database connection failed")

    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM countries")
    countries = cursor.fetchall()
    cursor.close()
    connection.close()

    return countries

@app.post("/countries")
def create_country(data: dict):
    db = get_database_connection()
    cursor = db.cursor()

    sql = """
        INSERT INTO countries
        (name, description, visa_required)
        VALUES (%s, %s, %s)
    """

    values = (
        data["name"],
        data.get("description"),
        data.get("visa_required", False)
    )

    cursor.execute(sql, values)
    db.commit()

    country_id = cursor.lastrowid

    cursor.close()
    db.close()

    return {
        "message": "Страна добавлена",
        "id": country_id
    }