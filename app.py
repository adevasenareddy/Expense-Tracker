
import streamlit as st
import pandas as pd
from datetime import date

from utils.auth import register_user, authenticate_user

from database.db_manager import (
    add_expense,
    view_expenses,
    view_categories,
    update_expense,
    delete_expense,
    set_budget,
    add_category,
    view_alerts,
    mark_alert_read,
    get_monthly_budget_summary
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Expense Tracker",
    page_icon="",
    layout="wide"
)


# ==========================================
# SESSION STATE
# ==========================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "username" not in st.session_state:
    st.session_state.username = ""


# ==========================================
# LOGIN AND REGISTRATION
# ==========================================

def login_page():

    st.title("Expense Tracker")
    st.subheader("Login or Create an Account")

    option = st.radio(
        "Choose an option",
        ["Login", "Register"],
        horizontal=True
    )

    if option == "Register":

        st.subheader("Create Account")

        with st.form("register_form"):

            username = st.text_input("Username")

            password = st.text_input(
                "Password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            submit = st.form_submit_button("Register")

        if submit:

            if not username.strip() or not password:
                st.error("Please fill all fields.")

            elif password != confirm_password:
                st.error("Passwords do not match.")

            else:

                status, message = register_user(
                    username.strip(),
                    password
                )

                if status:
                    st.success(message)
                else:
                    st.error(message)

    else:

        st.subheader("Login")

        with st.form("login_form"):

            username = st.text_input("Username")

            password = st.text_input(
                "Password",
                type="password"
            )

            submit = st.form_submit_button("Login")

        if submit:

            status, user_id = authenticate_user(
                username,
                password
            )

            if status:

                st.session_state.logged_in = True
                st.session_state.user_id = user_id
                st.session_state.username = username

                st.success("Login successful!")
                st.rerun()

            else:
                st.error("Invalid username or password!")


# ==========================================
# GET EXPENSE DATA
# ==========================================

def get_expense_dataframe(user_id):

    expenses = view_expenses(user_id)

    columns = [
        "Transaction ID",
        "Category",
        "Amount",
        "Description",
        "Date"
    ]

    if expenses:

        df = pd.DataFrame(
            expenses,
            columns=columns
        )

        df["Date"] = pd.to_datetime(df["Date"])

    else:

        df = pd.DataFrame(columns=columns)

    return expenses, df


# ==========================================
# MAIN APPLICATION
# ==========================================

def main_app():

    user_id = st.session_state.user_id

    st.sidebar.title("Expense Tracker")

    st.sidebar.write(
        f"Welcome, {st.session_state.username}!"
    )

    menu = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard",
            "Add Expense",
            "View Expenses",
            "Manage Expenses",
            "Categories & Budgets",
            "Spending Alerts",
            "Reports"
        ]
    )

    st.sidebar.divider()

    if st.sidebar.button("Logout"):

        st.session_state.logged_in = False
        st.session_state.user_id = None
        st.session_state.username = ""

        st.rerun()

    expenses, df = get_expense_dataframe(user_id)

    categories = view_categories(user_id)

    # ======================================
    # DASHBOARD
    # ======================================

    if menu == "Dashboard":

        st.title("Dashboard")

        if not df.empty:

            total_expenses = df["Amount"].sum()

            transaction_count = len(df)

            average_expense = df["Amount"].mean()

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total Expenses",
                f"₹{total_expenses:,.2f}"
            )

            col2.metric(
                "Total Transactions",
                transaction_count
            )

            col3.metric(
                "Average Expense",
                f"₹{average_expense:,.2f}"
            )

            st.subheader("Recent Transactions")

            recent = df.sort_values(
                "Date",
                ascending=False
            ).head(5)

            st.dataframe(
                recent,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No expenses found. Add your first expense!")

        st.divider()

        st.subheader("Monthly Budget Tracking")

        budget_summary = get_monthly_budget_summary(user_id)

        if budget_summary:

            total_budget = sum(
                float(row[1] or 0)
                for row in budget_summary
            )

            total_spent = sum(
                float(row[2] or 0)
                for row in budget_summary
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total Monthly Budget",
                f"₹{total_budget:,.2f}"
            )

            col2.metric(
                "Total Amount Spent",
                f"₹{total_spent:,.2f}"
            )

            col3.metric(
                "Remaining Budget",
                f"₹{total_budget - total_spent:,.2f}"
            )

            for category, budget, spent in budget_summary:

                budget = float(budget or 0)
                spent = float(spent or 0)

                st.write(f"### {category}")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Monthly Budget",
                    f"₹{budget:,.2f}"
                )

                col2.metric(
                    "Amount Spent",
                    f"₹{spent:,.2f}"
                )

                remaining = budget - spent

                col3.metric(
                    "Remaining Budget",
                    f"₹{remaining:,.2f}"
                )

                if budget > 0:

                    progress = min(spent / budget, 1.0)

                    st.progress(progress)

                    if spent > budget:
                        st.warning("Budget exceeded!")

                    elif spent == budget:
                        st.warning("You have used your entire budget.")

                    else:
                        st.write(
                            f"{(spent / budget) * 100:.1f}% of budget used."
                        )

                else:
                    st.info("No monthly budget set.")

                st.divider()

        else:

            st.info("No budget information available.")

    # ======================================
    # ADD EXPENSE
    # ======================================

    elif menu == "Add Expense":

        st.title("Add Expense")

        if categories:

            category_options = {
                category[1]: category[0]
                for category in categories
            }

            with st.form("add_expense_form"):

                category_name = st.selectbox(
                    "Select Category",
                    list(category_options.keys())
                )

                amount = st.number_input(
                    "Amount (₹)",
                    min_value=0.01,
                    step=1.0
                )

                description = st.text_input("Description")

                submit = st.form_submit_button("Add Expense")

            if submit:

                category_id = category_options[category_name]

                result = add_expense(
                    user_id,
                    category_id,
                    amount,
                    description
                )

                if result is False:
                    st.error("Unable to add expense.")
                else:
                    st.success("Expense added successfully!")
                    st.rerun()

        else:

            st.warning("No categories available. Add a category first.")

    # ======================================
    # VIEW EXPENSES
    # ======================================

    elif menu == "View Expenses":

        st.title("View Expenses")

        if not df.empty:

            st.subheader("Filter Expenses")

            col1, col2 = st.columns(2)

            with col1:

                start_date = st.date_input(
                    "Start Date",
                    value=df["Date"].min().date()
                )

            with col2:

                end_date = st.date_input(
                    "End Date",
                    value=date.today()
                )

            if start_date > end_date:

                st.error("Start date cannot be after end date.")

            else:

                filtered_df = df[
                    (df["Date"].dt.date >= start_date) &
                    (df["Date"].dt.date <= end_date)
                ]

                st.subheader("Expense Records")

                st.dataframe(
                    filtered_df,
                    use_container_width=True,
                    hide_index=True
                )

                csv = filtered_df.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    "Download Expenses as CSV",
                    data=csv,
                    file_name="my_expenses.csv",
                    mime="text/csv"
                )

        else:

            st.info("No expenses found.")

    # ======================================
    # MANAGE EXPENSES
    # ======================================

    elif menu == "Manage Expenses":

        st.title("Manage Expenses")

        if expenses:

            expense_options = {
                f"ID: {expense[0]} | {expense[1]} | ₹{expense[2]} | {expense[3]}": expense
                for expense in expenses
            }

            selected = st.selectbox(
                "Select Expense",
                list(expense_options.keys())
            )

            expense = expense_options[selected]

            transaction_id = expense[0]

            st.subheader("Update Expense")

            with st.form("update_expense_form"):

                amount = st.number_input(
                    "Amount (₹)",
                    min_value=0.01,
                    value=float(expense[2]),
                    step=1.0
                )

                description = st.text_input(
                    "Description",
                    value=str(expense[3] or "")
                )

                update_button = st.form_submit_button(
                    "Update Expense"
                )

            if update_button:

                result = update_expense(
                    user_id,
                    transaction_id,
                    amount,
                    description
                )

                if result is False:
                    st.error("Unable to update expense.")
                else:
                    st.success("Expense updated successfully!")
                    st.rerun()

            st.divider()

            st.subheader("Delete Expense")

            confirm_delete = st.checkbox(
                "I want to delete this expense."
            )

            if st.button("Delete Expense"):

                if confirm_delete:

                    result = delete_expense(
                        user_id,
                        transaction_id
                    )

                    if result is False:
                        st.error("Unable to delete expense.")
                    else:
                        st.success("Expense deleted successfully!")
                        st.rerun()

                else:

                    st.warning("Please confirm before deleting.")

        else:

            st.info("No expenses available.")

    # ======================================
    # CATEGORIES AND BUDGETS
    # ======================================

    elif menu == "Categories & Budgets":

        st.title("Categories & Budgets")

        st.subheader("Your Categories")

        if categories:

            category_df = pd.DataFrame(
                categories,
                columns=[
                    "Category ID",
                    "Category Name",
                    "Monthly Budget"
                ]
            )

            st.dataframe(
                category_df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No categories available.")

        st.divider()

        st.subheader("Add Custom Category")

        with st.form("add_category_form"):

            category_name = st.text_input("Category Name")

            category_budget = st.number_input(
                "Monthly Budget (₹)",
                min_value=0.0,
                step=100.0
            )

            submit_category = st.form_submit_button("Add Category")

        if submit_category:

            if category_name.strip():

                result = add_category(
                    user_id,
                    category_name.strip(),
                    category_budget
                )

                if result is False:
                    st.error("Unable to add category.")
                else:
                    st.success("Category added successfully!")
                    st.rerun()

            else:

                st.error("Please enter a category name.")

        st.divider()

        st.subheader("Set Monthly Budget")

        if categories:

            category_options = {
                category[1]: category[0]
                for category in categories
            }

            with st.form("budget_form"):

                selected_category = st.selectbox(
                    "Select Category",
                    list(category_options.keys())
                )

                budget_amount = st.number_input(
                    "New Monthly Budget (₹)",
                    min_value=0.0,
                    step=100.0
                )

                budget_button = st.form_submit_button(
                    "Update Budget"
                )

            if budget_button:

                category_id = category_options[selected_category]

                result = set_budget(
                    user_id,
                    category_id,
                    budget_amount
                )

                if result is False:
                    st.error("Unable to update budget.")
                else:
                    st.success("Budget updated successfully!")
                    st.rerun()

    # ======================================
    # SPENDING ALERTS
    # ======================================

    elif menu == "Spending Alerts":

        st.title("Spending Alerts")

        alerts = view_alerts(user_id)

        if alerts:

            # Supports the current six-column alert records.
            # Also supports the original four-column format.

            unread_count = 0

            for alert in alerts:

                if len(alert) >= 6:

                    alert_id = alert[0]
                    alert_message = alert[3]
                    is_read = alert[4]
                    created_at = alert[5]

                else:

                    alert_id = alert[0]
                    alert_message = alert[1]
                    is_read = alert[2]
                    created_at = alert[3]

                if is_read == 0:
                    unread_count += 1

            st.metric("Unread Alerts", unread_count)

            for alert in alerts:

                if len(alert) >= 6:

                    alert_id = alert[0]
                    alert_message = alert[3]
                    is_read = alert[4]
                    created_at = alert[5]

                else:

                    alert_id = alert[0]
                    alert_message = alert[1]
                    is_read = alert[2]
                    created_at = alert[3]

                if is_read == 0:
                    st.warning(alert_message)
                else:
                    st.info(alert_message)

                st.caption(f"Date: {created_at}")

                if is_read == 0:

                    if st.button(
                        "Mark as Read",
                        key=f"read_{alert_id}"
                    ):

                        result = mark_alert_read(
                            user_id,
                            alert_id
                        )

                        if result is False:
                            st.error("Unable to update alert.")
                        else:
                            st.success("Alert marked as read.")
                            st.rerun()

                st.divider()

        else:

            st.success("No spending alerts!")

    # ======================================
    # MONTHLY REPORTS
    # ======================================

    elif menu == "Reports":

        st.title("Monthly Expense Reports")

        if df.empty:

            st.info("No expenses available to generate reports.")

        else:

            report_df = df.copy()

            report_df["Month"] = (
                report_df["Date"]
                .dt.to_period("M")
                .astype(str)
            )

            available_months = sorted(
                report_df["Month"].unique(),
                reverse=True
            )

            selected_month = st.selectbox(
                "Select Month",
                available_months
            )

            monthly_df = report_df[
                report_df["Month"] == selected_month
            ].copy()

            total = monthly_df["Amount"].sum()

            count = len(monthly_df)

            average = total / count if count > 0 else 0

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total Monthly Spending",
                f"₹{total:,.2f}"
            )

            col2.metric(
                "Number of Transactions",
                count
            )

            col3.metric(
                "Average Expense",
                f"₹{average:,.2f}"
            )

            st.divider()

            st.subheader("Category-wise Monthly Spending")

            category_data = (
                monthly_df.groupby("Category")["Amount"]
                .sum()
                .reset_index()
            )

            category_data.columns = [
                "Category",
                "Total Amount"
            ]

            st.dataframe(
                category_data,
                use_container_width=True,
                hide_index=True
            )

            st.subheader("Highest Spending Category")

            if not category_data.empty:

                highest_category = category_data.loc[
                    category_data["Total Amount"].idxmax()
                ]

                st.write(
                    f"Category: {highest_category['Category']}"
                )

                st.write(
                    f"Amount: ₹{highest_category['Total Amount']:,.2f}"
                )

            st.divider()

            st.subheader("Monthly Comparison")

            monthly_comparison = (
                report_df.groupby("Month")["Amount"]
                .sum()
                .reset_index()
                .sort_values("Month")
            )

            st.dataframe(
                monthly_comparison,
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            st.subheader("Monthly Transaction Details")

            monthly_details = monthly_df.drop(
                columns=["Month"]
            )

            st.dataframe(
                monthly_details,
                use_container_width=True,
                hide_index=True
            )

            csv = monthly_details.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "Download Monthly Report",
                data=csv,
                file_name=f"expense_report_{selected_month}.csv",
                mime="text/csv"
            )


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if st.session_state.logged_in:

    main_app()

else:

    login_page()