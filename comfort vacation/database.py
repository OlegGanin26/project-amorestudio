import mysql.connector

def get_database_connection():

    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='',
            database='komfort_otdyh'
        )
        return connection
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return None