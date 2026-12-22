# Expense Tracker

A simple expense management application developed using Python, Streamlit, and Oracle Database. It helps users record daily expenses, manage categories, set monthly budgets, and monitor their spending.

## Features

- User Registration and Login
- Add and Manage Expenses
- View Expense History
- Update and Delete Expenses
- Custom Expense Categories
- Monthly Budget Management
- Spending Alerts
- Monthly Expense Reports
- CSV Download of Expense Records

## Technologies Used

- Python
- Streamlit
- Oracle Database 23ai Free
- SQL
- Pandas
- Plotly

## Project Structure

Expense_Tracker/
│
├── database/
│   ├── schema.sql
│   └── db_manager.py
│
├── utils/
│   ├── auth.py
│   └── analytics.py
│
├── app.py
├── config.py
├── config.example.py
├── .gitignore
├── README.md
└── run_app.bat

## Requirements

- Python 3.12
- Oracle Database 23ai Free
- VS Code (recommended)

## Installation and Setup

### 1. Clone the Repository

git clone https://github.com/adevasenareddy/Expense-Tracker.git

### 2. Open the Project Folder

cd Expense-Tracker

### 3. Create a Virtual Environment

python -m venv venv

### 4. Activate the Virtual Environment

Windows PowerShell:

.\venv\Scripts\Activate.ps1

### 5. Install Required Packages

pip install streamlit oracledb pandas plotly

### 6. Configure Oracle Database

Create a `config.py` file using `config.example.py` as a reference.

Add your Oracle database connection details:

DB_CONFIG = {
    "user": "SYSTEM",
    "password": "YOUR_ORACLE_PASSWORD",
    "dsn": "localhost:1521/FREEPDB1"
}

Replace the password with your Oracle database password.

### 7. Run the Application

python -m streamlit run app.py

The application will open in your web browser.

## Database

The application uses Oracle Database to store:

- User information
- Expense categories
- Expense transactions
- Monthly budgets
- Spending alerts

## Author

Developed as a Python and Database Management project.
