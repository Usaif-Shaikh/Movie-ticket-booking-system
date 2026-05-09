import mysql.connector

def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host="127.0.0.1",   # ⚠️ IMPORTANT (not localhost)
            user="root",
            password="Aman@9699",
            database="movie_booking_db",
            auth_plugin='mysql_native_password'
        )
        return conn
    except Exception as e:
        print("DB Error:", e)
        return None