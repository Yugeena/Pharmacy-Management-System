import mysql.connector
from mysql.connector import Error

def get_connection():
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',         # your MySQL username
            password='',         # your MySQL password
            database='pharmacy_system'
        )
        return conn
    except Error as e:
        print("Error connecting to MySQL:", e)
        return None