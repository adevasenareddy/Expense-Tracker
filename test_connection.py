import oracledb
from config import DB_CONFIG

try:
    connection = oracledb.connect(**DB_CONFIG)

    print("Oracle Database connected successfully!")

    cursor = connection.cursor()
    cursor.execute("SELECT USER FROM DUAL")

    result = cursor.fetchone()
    print("Connected User:", result[0])

    cursor.close()
    connection.close()

except Exception as e:
    print("Connection failed:", e)