import oracledb
import sys
import os

# Add project root to Python path
sys.path.append(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from config import DB_CONFIG


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():
    return oracledb.connect(**DB_CONFIG)


# ==========================================
# ADD EXPENSE
# ==========================================

def add_expense(user_id, category_id, amount, description):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO transactions (
                user_id,
                category_id,
                amount,
                description,
                transaction_date
            )
            VALUES (:1, :2, :3, :4, SYSDATE)
        """, [
            user_id,
            category_id,
            amount,
            description
        ])

        connection.commit()

    except Exception as e:
        connection.rollback()
        print("Error adding expense:", e)

    finally:
        cursor.close()
        connection.close()


# ==========================================
# VIEW EXPENSES
# ==========================================

def view_expenses(user_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT
                t.transaction_id,
                c.category_name,
                t.amount,
                t.description,
                t.transaction_date
            FROM transactions t
            JOIN categories c
                ON t.category_id = c.category_id
            WHERE t.user_id = :1
            ORDER BY t.transaction_date DESC
        """, [user_id])

        return cursor.fetchall()

    except Exception as e:
        print("Error viewing expenses:", e)
        return []

    finally:
        cursor.close()
        connection.close()


# ==========================================
# UPDATE EXPENSE
# ==========================================

def update_expense(
    user_id,
    transaction_id,
    amount,
    description
):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE transactions
            SET
                amount = :1,
                description = :2
            WHERE
                transaction_id = :3
                AND user_id = :4
        """, [
            amount,
            description,
            transaction_id,
            user_id
        ])

        connection.commit()

    except Exception as e:
        connection.rollback()
        print("Error updating expense:", e)

    finally:
        cursor.close()
        connection.close()


# ==========================================
# DELETE EXPENSE
# ==========================================

def delete_expense(user_id, transaction_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            DELETE FROM spend_alerts
            WHERE transaction_id = :1
            AND user_id = :2
        """, [
            transaction_id,
            user_id
        ])

        deleted_count = cursor.rowcount

        cursor.execute("""
            DELETE FROM transactions
            WHERE transaction_id = :1
            AND user_id = :2
        """, [
            transaction_id,
            user_id
        ])

        connection.commit()

        return deleted_count

    except Exception as e:
        connection.rollback()
        print("Error deleting expense:", e)
        return 0

    finally:
        cursor.close()
        connection.close()


# ==========================================
# ADD CATEGORY
# ==========================================

def add_category(
    user_id,
    category_name,
    monthly_budget=0
):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO categories (
                user_id,
                category_name,
                monthly_budget
            )
            VALUES (:1, :2, :3)
        """, [
            user_id,
            category_name,
            monthly_budget
        ])

        connection.commit()

    except oracledb.IntegrityError:
        connection.rollback()
        print("Category already exists!")

    except Exception as e:
        connection.rollback()
        print("Error adding category:", e)

    finally:
        cursor.close()
        connection.close()


# ==========================================
# VIEW CATEGORIES
# ==========================================

def view_categories(user_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT
                category_id,
                category_name,
                monthly_budget
            FROM categories
            WHERE user_id = :1
            ORDER BY category_name
        """, [user_id])

        return cursor.fetchall()

    except Exception as e:
        print("Error viewing categories:", e)
        return []

    finally:
        cursor.close()
        connection.close()


# ==========================================
# SET MONTHLY BUDGET
# ==========================================

def set_budget(
    user_id,
    category_id,
    monthly_budget
):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE categories
            SET monthly_budget = :1
            WHERE
                category_id = :2
                AND user_id = :3
        """, [
            monthly_budget,
            category_id,
            user_id
        ])

        connection.commit()

    except Exception as e:
        connection.rollback()
        print("Error updating budget:", e)

    finally:
        cursor.close()
        connection.close()


# ==========================================
# VIEW SPENDING ALERTS
# ==========================================

def view_alerts(user_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT
                alert_id,
                alert_message,
                is_read,
                created_at
            FROM spend_alerts
            WHERE user_id = :1
            ORDER BY created_at DESC
        """, [user_id])

        return cursor.fetchall()

    except Exception as e:
        print("Error viewing alerts:", e)
        return []

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MARK ALERT AS READ
# ==========================================

def mark_alert_read(user_id, alert_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE spend_alerts
            SET is_read = 1
            WHERE
                alert_id = :1
                AND user_id = :2
        """, [
            alert_id,
            user_id
        ])

        connection.commit()

        return cursor.rowcount > 0

    except Exception as e:
        connection.rollback()
        print("Error marking alert as read:", e)
        return False

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MONTHLY BUDGET SUMMARY
# ==========================================

def get_monthly_budget_summary(user_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT
                c.category_name,
                c.monthly_budget,
                NVL(SUM(t.amount), 0) AS amount_spent
            FROM categories c

            LEFT JOIN transactions t
                ON c.category_id = t.category_id
                AND t.user_id = c.user_id
                AND t.transaction_date >= TRUNC(SYSDATE, 'MM')
                AND t.transaction_date < ADD_MONTHS(
                    TRUNC(SYSDATE, 'MM'), 1
                )

            WHERE c.user_id = :1

            GROUP BY
                c.category_name,
                c.monthly_budget

            ORDER BY c.category_name
        """, [user_id])

        return cursor.fetchall()

    except Exception as e:
        print("Error fetching monthly budget summary:", e)
        return []

    finally:
        cursor.close()
        connection.close()


# ==========================================
# DATABASE CONNECTION TEST
# ==========================================

if __name__ == "__main__":

    try:
        connection = get_connection()

        print("Database connected successfully!")

        connection.close()

    except Exception as e:

        print("Database connection failed:", e)