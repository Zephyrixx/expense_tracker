


import streamlit as st
import pandas as pd
import os
from datetime import datetime
import matplotlib.pyplot as plt

# =====================================================
# Gemini API Setup
# =====================================================
USE_AI = False
model = None

API_KEY = os.getenv("API_KEY")  # Set this in your system if using Gemini

if API_KEY:
    try:
        import google.generativeai as genai
        genai.configure(api_key=API_KEY)
        model = genai.GenerativeModel("gemini-3-flash-preview")
        USE_AI = True
    except Exception as e:
        st.warning(f"AI features unavailable: {e}")
        USE_AI = False
    
    
print (f"AI Model Initialized" if USE_AI else "AI Model Initialization Failed")

# =====================================================
# File Setup (Permanent storage)
# Saves file in same folder as script
# =====================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(BASE_DIR, "expense_data.csv")

st.write("Data file location:", file_path)

if not os.path.exists(file_path):
    df_init = pd.DataFrame(columns=[
        "date",
        "amount",
        "description",
        "category",
        "transaction_type",
        "income_source"
    ])
    df_init.to_csv(file_path, index=False)

# =====================================================
# Load Data Safely
# =====================================================
def load_data():
    if not os.path.exists(file_path):
        return pd.DataFrame(columns=[
            "date", "amount", "description", "category", "transaction_type", "income_source"
        ])
    df = pd.read_csv(file_path, parse_dates=["date"])
    # coerce any non-datetime to NaT then drop
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.dropna(subset=["date"])
    # normalize transaction_type
    if "transaction_type" in df.columns:
        df["transaction_type"] = (
            df["transaction_type"].astype(str).str.strip().str.title()
        )
    return df

# load into data_frame for rest of app
data_frame = load_data()

# =====================================================
# AI Category Detection (Expense)
# =====================================================
def detect_expense_category(description):
    text = description.lower()

    if any(w in text for w in ["food", "pizza", "restaurant", "cafe", "mcd"]):
        return "Food"
    elif any(w in text for w in ["uber", "ola", "flight", "train"]):
        return "Travel"
    elif any(w in text for w in ["movie", "netflix", "prime"]):
        return "Entertainment"
    elif any(w in text for w in ["amazon", "shopping", "flipkart"]):
        return "Shopping"
    elif any(w in text for w in ["rent", "bill", "electricity", "wifi"]):
        return "Bills"

    if USE_AI:
        try:
            prompt = f"""You are given a short transaction description. Classify the transaction into exactly one expense category from the list below. Return only the single category label (no explanations, no punctuation, no quotes). If none fit, return Other.

Categories:
Food, Groceries, Rent, Utilities, Internet, Phone, Transportation, Fuel, Taxi, Parking, Travel, Flights, Accommodation, Entertainment, Movies, Subscriptions, Streaming, Shopping, Clothing, Electronics, Home, Household, Home Improvement, Furniture, Insurance, Health, Medical, Pharmacy, Doctor, Dental, Education, Books, Tuition, Childcare, Pets, Pet Supplies, Taxes, Fees, Bank Charges, Gifts, Donations, Refunds, Other

Examples:
- "Lunch at the cafe near office" -> Food
- "Monthly grocery bill at SuperMart" -> Groceries
- "Paid apartment rent for May" -> Rent
- "Electricity bill for April" -> Utilities
- "Uber ride to airport" -> Transportation
- "Filled petrol for car" -> Fuel
- "Booked flight to Mumbai" -> Flights
- "Netflix monthly subscription" -> Subscriptions
- "Bought headphones on Amazon" -> Electronics
- "Doctor consultation and medicine" -> Medical
- "Donation to charity" -> Donations

Now classify this description: {description}"""

            response = model.generate_content(prompt)
            return response.text.strip()
        except:
            return "Other"

    return "Other"

# =====================================================
# AI Income Source Detection
# =====================================================
def detect_income_source(description):
    text = description.lower()

    if any(w in text for w in ["job", "salary", "office", "work"]):
        return "Salary"
    elif any(w in text for w in ["stock", "trading", "dividend", "crypto"]):
        return "Investment"
    elif any(w in text for w in ["freelance", "client", "project"]):
        return "Freelance"
    elif any(w in text for w in ["sold", "business", "product"]):
        return "Business"
    elif any(w in text for w in ["friend", "gift", "family"]):
        return "Personal"

    if USE_AI:
        try:
            prompt = f"Classify this income source: {description}"
            response = model.generate_content(prompt)
            return response.text.strip()
        except:
            return "Other"

    return "Other"

# =====================================================
# App Title
# =====================================================
st.title("AI Smart Expense & Income Tracker")

# =====================================================
# Sidebar – Add Transaction
# =====================================================

st.sidebar.header("Add Transaction")

amount = st.sidebar.number_input("Amount (₹)", min_value=0.0)
description = st.sidebar.text_input("Description")

transaction_date = st.sidebar.date_input(
    "Transaction Date",
    value=datetime.today()
)
transaction_type = st.sidebar.radio("Type", ["Expense", "Income"])

monthly_budget = st.sidebar.number_input(
    "Monthly Budget (₹)",
    min_value=0.0,
    value=20000.0
)

# =====================================================
# Add Transaction (Permanent Save)
# =====================================================
if st.sidebar.button("Add Transaction"):
    if amount > 0 and description:
        if transaction_type == "Expense":
            category = detect_expense_category(description)
            income_source = ""
        else:
            category = ""  # keep income rows without an expense category
            income_source = detect_income_source(description)

        # ensure date is stored in a consistent ISO/timestamp form
        new_row = pd.DataFrame([{
            "date": pd.Timestamp(transaction_date),  # <- changed: keep datetime type
            "amount": float(amount),
            "description": description,
            "category": category,
            "transaction_type": transaction_type,
            "income_source": income_source
        }])

        existing_data = pd.read_csv(file_path, parse_dates=["date"])
        updated_data = pd.concat([existing_data, new_row], ignore_index=True)
        updated_data.to_csv(file_path, index=False)

        st.sidebar.success("Transaction Added")

        # Set the UI period selectors to the added transaction's month/year so it appears immediately
        ts = pd.Timestamp(transaction_date)
        st.session_state["selected_year"] = int(ts.year)
        st.session_state["selected_month"] = int(ts.month)

                # Some Streamlit releases remove experimental_rerun(); handle both cases.
        if hasattr(st, "experimental_rerun"):
            st.experimental_rerun()
        else:
            # Reload data in-place so the rest of this run reflects the new row.
            data_frame = load_data()
            if "date" in data_frame.columns and not pd.api.types.is_datetime64_any_dtype(data_frame["date"]):
                data_frame["date"] = pd.to_datetime(data_frame["date"], errors="coerce")
                data_frame = data_frame.dropna(subset=["date"])
            if "transaction_type" in data_frame.columns:
                data_frame["transaction_type"] = (
                    data_frame["transaction_type"].astype(str).str.strip().str.title()
                )


# =====================================================
# Reload Data after adding
# =====================================================
data_frame = load_data()  # canonical reload using your load_data()

# ensure "date" is datetime dtype so .dt accessor works
if "date" in data_frame.columns:
    if not pd.api.types.is_datetime64_any_dtype(data_frame["date"]):
        data_frame["date"] = pd.to_datetime(data_frame["date"], errors="coerce")
        data_frame = data_frame.dropna(subset=["date"])

# normalize transaction_type values
if "transaction_type" in data_frame.columns:
    data_frame["transaction_type"] = (
        data_frame["transaction_type"].astype(str).str.strip().str.title()
    )

# ==========================================
# Period Selector (Robust)
# ==========================================
st.sidebar.header("View Period")

# ensure session_state keys exist
if "selected_year" not in st.session_state:
    st.session_state["selected_year"] = datetime.now().year
if "selected_month" not in st.session_state:
    st.session_state["selected_month"] = datetime.now().month

current_year = datetime.now().year
 
if not data_frame.empty:
    available_years = sorted(data_frame["date"].dt.year.unique().tolist())
    if current_year not in available_years:
         available_years.append(current_year)
else:
     available_years = [current_year]

selected_year = st.sidebar.selectbox("Year", available_years, key="selected_year")
selected_month = st.sidebar.selectbox("Month", list(range(1, 13)), key="selected_month")
 
current_month_data = data_frame[
     (data_frame["date"].dt.year == selected_year) &
     (data_frame["date"].dt.month == selected_month)
 ]



# =====================================================
# Show Transactions
# =====================================================
st.subheader("Transactions")
st.dataframe(current_month_data)

# =====================================================
# Summary
# =====================================================
total_income = current_month_data[current_month_data["transaction_type"] == "Income"]["amount"].sum()
total_expense = current_month_data[current_month_data["transaction_type"] == "Expense"]["amount"].sum()
balance = total_income - total_expense

col1, col2, col3 = st.columns(3)
col1.metric("Total Income", total_income)
col2.metric("Total Expense", total_expense)
col3.metric("Balance", balance)

# =====================================================
# Budget Status
# =====================================================
st.subheader("Budget Status")

if total_expense > monthly_budget:
    st.error("You exceeded your monthly budget")
else:
    st.success(f"Remaining Budget: {monthly_budget - total_expense}")

# =====================================================
# Category Chart
# =====================================================

expense_data = current_month_data[
    current_month_data["transaction_type"] == "Expense"
]
category_expense = current_month_data[
    current_month_data["transaction_type"] == "Expense"
].groupby("category")["amount"].sum()

if not expense_data.empty:
    st.subheader("Expense by Category (Bar Chart)")

    category_expense = expense_data.groupby("category")["amount"].sum()

    fig, ax = plt.subplots()
    category_expense.sort_values().plot(kind="barh", ax=ax)
    ax.set_xlabel("Amount (₹)")
    st.pyplot(fig)
else:
    st.info("No expenses for this month.")

if not expense_data.empty:
    st.subheader("Expense Distribution (Pie Chart)")

    category_expense = expense_data.groupby("category")["amount"].sum()

    fig2, ax2 = plt.subplots()
    category_expense.plot(
        kind="pie",
        autopct="%1.1f%%",
        ax=ax2
    )
    ax2.set_ylabel("")
    st.pyplot(fig2)

# =====================================================
# Previous Month Comparison
# =====================================================
st.subheader("Comparison with Previous Month")

previous_month = selected_month - 1
previous_year = selected_year

if previous_month == 0:
    previous_month = 12
    previous_year -= 1

if not data_frame.empty:
    data_frame["date"] = pd.to_datetime(data_frame["date"], errors="coerce")

previous_data = data_frame[
    (data_frame["date"].dt.year == previous_year) &
    (data_frame["date"].dt.month == previous_month)
]

previous_category_expense = previous_data[
    previous_data["transaction_type"] == "Expense"
].groupby("category")["amount"].sum()

for category in category_expense.index:
    if category in previous_category_expense and previous_category_expense[category] > 0:
        change = (
            (category_expense[category] - previous_category_expense[category])
            / previous_category_expense[category]
        ) * 100

        if change > 0:
            st.warning(f"{category}: {change:.1f}% more than last month")
        else:
            st.info(f"{category}: {abs(change):.1f}% less than last month")

# =====================================================
# Spending Suggestions
# =====================================================
st.subheader("Spending Suggestions")

if total_expense > monthly_budget:
    st.write("Your spending exceeds your budget. Reduce discretionary expenses.")
elif not category_expense.empty:
    highest_category = category_expense.idxmax()
    st.write(f"You are spending the most on {highest_category}. Consider reducing this category.")
