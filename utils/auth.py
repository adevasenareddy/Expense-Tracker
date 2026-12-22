import hashlib
import secrets
import oracledb
import sys
import os

# Import config.py from main project folder
sys.path.append(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from config import DB_CONFIG


# 1. Password Hashing
def hash_password(password, salt):

    data = salt + password

    hashed = hashlib.sha256(data.encode()).hexdigest()

    return hashed


# 2. User Registration
def register_user(username, password):

    connection = oracledb.connect(**DB_CONFIG)
    cursor = connection.cursor()

    try:
        # Generate salt
        salt = secrets.token_hex(16)

        # Hash password
        password_hash = hash_password(password, salt)

        # Insert user
        cursor.execute("""
            INSERT INTO users (username, password_hash, salt)
            VALUES (:1, :2, :3)
        """, [username, password_hash, salt])

        # Get user ID
        cursor.execute("""
            SELECT user_id FROM users
            WHERE username = :1
        """, [username])

        user_id = cursor.fetchone()[0]

        # Create default categories
        categories = [
            "Food",
            "Transport",
            "Shopping",
            "Entertainment",
            "Bills",
            "Healthcare",
            "Education"
        ]

        for category in categories:

            cursor.execute("""
                INSERT INTO categories
                (user_id, category_name, monthly_budget)
                VALUES (:1, :2, 0)
            """, [user_id, category])

        connection.commit()

        return True, "Registration successful!"

    except oracledb.IntegrityError:

        connection.rollback()

        return False, "Username already exists!"

    except Exception as e:

        connection.rollback()

        return False, str(e)

    finally:
        cursor.close()
        connection.close()


# 3. User Login
def authenticate_user(username, password):

    connection = oracledb.connect(**DB_CONFIG)
    cursor = connection.cursor()

    try:

        cursor.execute("""
            SELECT user_id, password_hash, salt
            FROM users
            WHERE username = :1
        """, [username])

        user = cursor.fetchone()

        if user is None:
            return False, None

        user_id, saved_hash, salt = user

        entered_hash = hash_password(password, salt)

        if entered_hash == saved_hash:
            return True, user_id

        return False, None

    finally:
        cursor.close()
        connection.close()


# 4. Run Authentication Directly
if __name__ == "__main__":

    print("\n===== EXPENSE TRACKER =====")

    print("1. Register")
    print("2. Login")

    choice = input("Enter your choice: ")

    username = input("Enter username: ")
    password = input("Enter password: ")

    if choice == "1":

        status, message = register_user(username, password)

        print(message)

    elif choice == "2":

        status, user_id = authenticate_user(username, password)

        if status:
            print("\nLogin successful!")
            print("User ID:", user_id)

        else:
            print("\nInvalid username or password!")

    else:
        print("Invalid choice!")
