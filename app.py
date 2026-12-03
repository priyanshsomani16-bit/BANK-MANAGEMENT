import json
import os
import random
import string

import streamlit as st

DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")
MAX_DEPOSIT = 10000

st.set_page_config(page_title="Simple Bank", page_icon="🏦", layout="centered")


# ---------- Storage ----------
def load_data():
    try:
        with open(DATABASE, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_data(data):
    with open(DATABASE, "w") as f:
        json.dump(data, f, indent=2)


def generate_account_no(existing):
    existing_nos = {acc["accountNo"] for acc in existing}
    while True:
        chars = (
            random.choices(string.digits, k=3)
            + random.choices(string.ascii_letters, k=2)
            + random.choices("!@#$%^&*()_", k=1)
        )
        random.shuffle(chars)
        candidate = "".join(chars)
        if candidate not in existing_nos:
            return candidate


def find_user(data, account_no, pin):
    for acc in data:
        if acc["accountNo"] == account_no.strip() and str(acc["pin"]) == pin.strip():
            return acc
    return None


# ---------- Page ----------
st.title("🏦 Simple Bank")
st.caption("A demo banking app. Please don't enter real personal details.")

data = load_data()

menu = st.sidebar.radio(
    "Choose an option",
    [
        "Create account",
        "Deposit money",
        "Withdraw money",
        "Show details",
        "Update details",
        "Delete account",
    ],
)

# ---------- Create account ----------
if menu == "Create account":
    st.header("Create a new account")
    with st.form("create"):
        name = st.text_input("Full name")
        age = st.number_input("Age", min_value=0, max_value=120, step=1)
        phone = st.text_input("Contact number (digits only)")
        email = st.text_input("Email")
        pin = st.text_input("4-digit PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Create account")

    if submitted:
        errors = []
        if not name.strip():
            errors.append("Name is required.")
        if age < 18:
            errors.append("You must be 18 or older to open an account.")
        if not (phone.isdigit() and len(phone) >= 7):
            errors.append("Enter a valid contact number.")
        if "@" not in email:
            errors.append("Enter a valid email.")
        if not (pin.isdigit() and len(pin) == 4):
            errors.append("PIN must be exactly 4 digits.")

        if errors:
            for e in errors:
                st.error(e)
        else:
            account_no = generate_account_no(data)
            data.append({
                "name": name.strip(),
                "age": int(age),
                "Phone": phone,
                "email": email.strip(),
                "pin": pin,
                "accountNo": account_no,
                "balance": 0,
            })
            save_data(data)
            st.success("Account created successfully!")
            st.info(f"Your account number is **{account_no}**. Save it, you'll need it to log in.")

# ---------- Deposit ----------
elif menu == "Deposit money":
    st.header("Deposit money")
    with st.form("deposit"):
        acc_no = st.text_input("Account number")
        pin = st.text_input("PIN", type="password", max_chars=4)
        amount = st.number_input("Amount to deposit", min_value=0, max_value=MAX_DEPOSIT, step=100)
        submitted = st.form_submit_button("Deposit")

    if submitted:
        user = find_user(data, acc_no, pin)
        if not user:
            st.error("No account matches that account number and PIN.")
        elif amount <= 0:
            st.error("Enter an amount greater than 0.")
        else:
            user["balance"] += int(amount)
            save_data(data)
            st.success(f"₹{int(amount):,} deposited. New balance: ₹{user['balance']:,}")

# ---------- Withdraw ----------
elif menu == "Withdraw money":
    st.header("Withdraw money")
    with st.form("withdraw"):
        acc_no = st.text_input("Account number")
        pin = st.text_input("PIN", type="password", max_chars=4)
        amount = st.number_input("Amount to withdraw", min_value=0, step=100)
        submitted = st.form_submit_button("Withdraw")

    if submitted:
        user = find_user(data, acc_no, pin)
        if not user:
            st.error("No account matches that account number and PIN.")
        elif amount <= 0:
            st.error("Enter an amount greater than 0.")
        elif user["balance"] < amount:
            st.error(f"Insufficient funds. Balance: ₹{user['balance']:,}")
        else:
            user["balance"] -= int(amount)
            save_data(data)
            st.success(f"₹{int(amount):,} withdrawn. New balance: ₹{user['balance']:,}")

# ---------- Show details ----------
elif menu == "Show details":
    st.header("Account details")
    with st.form("details"):
        acc_no = st.text_input("Account number")
        pin = st.text_input("PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Show details")

    if submitted:
        user = find_user(data, acc_no, pin)
        if not user:
            st.error("No account matches that account number and PIN.")
        else:
            st.metric("Balance", f"₹{user['balance']:,}")
            st.table({
                "Field": ["Name", "Age", "Phone", "Email", "Account number"],
                "Value": [user["name"], user["age"], user["Phone"], user["email"], user["accountNo"]],
            })

# ---------- Update details ----------
elif menu == "Update details":
    st.header("Update details")
    st.caption("Account number and balance can't be changed. Leave a field blank to keep it.")
    with st.form("update"):
        acc_no = st.text_input("Account number")
        pin = st.text_input("PIN", type="password", max_chars=4)
        new_name = st.text_input("New name")
        new_email = st.text_input("New email")
        new_phone = st.text_input("New contact number")
        new_pin = st.text_input("New 4-digit PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Update")

    if submitted:
        user = find_user(data, acc_no, pin)
        if not user:
            st.error("No account matches that account number and PIN.")
        else:
            errors = []
            if new_phone and not (new_phone.isdigit() and len(new_phone) >= 7):
                errors.append("Contact number must be digits only.")
            if new_email and "@" not in new_email:
                errors.append("Enter a valid email.")
            if new_pin and not (new_pin.isdigit() and len(new_pin) == 4):
                errors.append("PIN must be exactly 4 digits.")

            if errors:
                for e in errors:
                    st.error(e)
            else:
                if new_name.strip():
                    user["name"] = new_name.strip()
                if new_email.strip():
                    user["email"] = new_email.strip()
                if new_phone.strip():
                    user["Phone"] = new_phone.strip()
                if new_pin:
                    user["pin"] = new_pin
                save_data(data)
                st.success("Details updated successfully.")

# ---------- Delete account ----------
elif menu == "Delete account":
    st.header("Delete account")
    with st.form("delete"):
        acc_no = st.text_input("Account number")
        pin = st.text_input("PIN", type="password", max_chars=4)
        confirm = st.checkbox("I understand this permanently deletes my account.")
        submitted = st.form_submit_button("Delete my account")

    if submitted:
        user = find_user(data, acc_no, pin)
        if not user:
            st.error("No account matches that account number and PIN.")
        elif not confirm:
            st.warning("Tick the confirmation box to delete your account.")
        else:
            data.remove(user)
            save_data(data)
            st.success("Account deleted.")