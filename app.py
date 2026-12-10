# ============================================================
# TripWise - Smart Trip Budget Planner
# Subject: Python Programming for the AI Era
# Built ONLY with Python + Streamlit
# Run with:  python -m streamlit run app.py
# ============================================================

import json
from datetime import date
from urllib.request import urlopen

import altair as alt
import pandas as pd
import streamlit as st

# ------------------------------------------------------------
# 1. PAGE SETUP
# ------------------------------------------------------------
st.set_page_config(page_title="TripWise", page_icon="🧭", layout="wide")

# ------------------------------------------------------------
# 2. CONSTANTS (fixed values used all over the program)
# ------------------------------------------------------------
CATEGORIES = ["Travel", "Accommodation / Stay", "Food", "Activities", "Other expenses"]

# currency code -> symbol
CURRENCIES = {
    "INR": "₹", "USD": "$", "EUR": "€", "GBP": "£", "JPY": "¥",
    "AED": "AED ", "AUD": "A$", "CAD": "C$", "SGD": "S$", "THB": "฿",
}

# Approximate offline rates (1 USD = ?). Used only if internet is not available.
OFFLINE_RATES = {
    "USD": 1.0, "INR": 88.0, "EUR": 0.86, "GBP": 0.75, "JPY": 150.0,
    "AED": 3.67, "AUD": 1.52, "CAD": 1.38, "SGD": 1.30, "THB": 33.0,
}

PAGES = [
    "🏠 Home",
    "🧳 Trip Details",
    "📝 Expense Planning",
    "💳 Actual Expenses",
    "📊 Budget Dashboard",
    "📈 Charts & Reports",
    "💱 Currency Converter",
]

GREEN = "#1B4332"
PALETTE = ["#1B4332", "#52796F", "#A3B18A", "#D4A373", "#E9D8A6"]


# ------------------------------------------------------------
# 3. SESSION STATE (data remembered while the app is running)
# ------------------------------------------------------------
def init_state():
    """Create empty trip data the first time the app opens."""
    st.session_state.setdefault("trip", None)       # trip details (dict)
    st.session_state.setdefault("planned", [])      # list of planned expenses
    st.session_state.setdefault("actual", [])       # list of actual expenses
    st.session_state.setdefault("page", PAGES[0])   # current page
    st.session_state.setdefault("rates", None)      # currency rates


init_state()


# ------------------------------------------------------------
# 4. HELPER FUNCTIONS
# ------------------------------------------------------------
def go_to(page_name):
    """Button callback: jump to another page."""
    st.session_state["page"] = page_name


def reset_everything():
    """Button callback: clear all trip information."""
    st.session_state["trip"] = None
    st.session_state["planned"] = []
    st.session_state["actual"] = []
    st.session_state["rates"] = None
    st.session_state["page"] = PAGES[0]
    st.session_state["confirm_reset"] = False


def money(amount):
    """Format a number with the trip currency symbol."""
    code = st.session_state["trip"]["currency"] if st.session_state["trip"] else "INR"
    return f"{CURRENCIES[code]}{amount:,.2f}"


def total(expenses):
    """Add up the 'Amount' of every expense in a list."""
    return sum(item["Amount"] for item in expenses)


def total_by_category(expenses):
    """Return a dict like {'Food': 1200, 'Travel': 5000, ...}."""
    result = {c: 0.0 for c in CATEGORIES}
    for item in expenses:
        result[item["Category"]] += item["Amount"]
    return result


def require_trip():
    """Stop the page if the user has not saved trip details yet."""
    if st.session_state["trip"] is None:
        st.warning("Please fill in **Trip Details** first.")
        st.button("Go to Trip Details ➜", on_click=go_to, args=("🧳 Trip Details",))
        st.stop()


def get_live_rates():
    """Download live rates from a free public API (needs internet).
    Returns a dict of rates (1 USD = ?) or None if it fails."""
    try:
        with urlopen("https://open.er-api.com/v6/latest/USD", timeout=6) as response:
            data = json.loads(response.read().decode("utf-8"))
        if data.get("result") == "success":
            return data["rates"]
    except Exception:
        pass
    return None


def page_title(title, subtitle):
    st.title(title)
    st.caption(subtitle)
    st.divider()


def show_expense_table(expenses):
    """Show a list of expenses as a table with a serial number."""
    df = pd.DataFrame(expenses)
    df.index = range(1, len(df) + 1)
    df.index.name = "No."
    st.dataframe(df)


def delete_expense_box(key_name, label):
    """Let the user remove one expense from a list."""
    expenses = st.session_state[key_name]
    if not expenses:
        return
    with st.expander("🗑️ Remove an expense"):
        # Build a readable label for every expense
        labels = [f"{i + 1}. {e['Category']} - {e['Description']} ({money(e['Amount'])})"
                  for i, e in enumerate(expenses)]
        choice = st.selectbox(
            "Choose the expense to remove",
            range(len(expenses)),
            format_func=lambda i: labels[i],
            key=f"del_choice_{key_name}",
        )
        if st.button(f"Remove selected {label} expense", key=f"del_btn_{key_name}"):
            expenses.pop(choice)
            st.rerun()


# ------------------------------------------------------------
# 5. SIDEBAR (navigation + reset)
# ------------------------------------------------------------
with st.sidebar:
    st.header("🧭 TripWise")
    st.caption("Smart Trip Budget Planner")
    st.radio("Navigate", PAGES, key="page")
    st.divider()

    if st.session_state["trip"]:
        t = st.session_state["trip"]
        st.markdown(f"**{t['name']}**")
        st.caption(f"📍 {t['destination']}  •  👥 {t['travellers']} traveller(s)")
        st.caption(f"Budget: {money(t['budget'])}")
        st.divider()

    st.subheader("🔄 Reset")
    st.checkbox("I want to delete all trip data", key="confirm_reset")
    st.button(
        "Reset all trip information",
        on_click=reset_everything,
        disabled=not st.session_state.get("confirm_reset", False),
    )

page = st.session_state["page"]

# ------------------------------------------------------------
# 6. HOME PAGE
# ------------------------------------------------------------
if page == "🏠 Home":
    st.title("🧭 TripWise – Smart Trip Budget Planner")
    st.subheader("Plan smart. Spend wisely. Travel stress-free.")
    st.write(
        "TripWise helps you **plan your trip expenses**, **track what you actually spend**, "
        "and **stay within your total budget** – all in one simple place."
    )
    st.button("🚀 Start Planning", type="primary", on_click=go_to, args=("🧳 Trip Details",))
    st.divider()

    st.markdown("### ✨ What can TripWise do?")
    cols = st.columns(4)
    features = [
        ("🧳 Trip Details", "Set trip name, destination, travellers, budget and currency."),
        ("📝 Plan & Track", "Add planned and actual expenses in 5 categories."),
        ("📊 Dashboard", "See remaining budget, per-person share and budget status."),
        ("💱 Converter", "Convert money between 10 popular currencies."),
    ]
    for col, (title, text) in zip(cols, features):
        with col:
            with st.container(border=True):
                st.markdown(f"**{title}**")
                st.write(text)

    st.markdown("### 🗺️ How it works")
    st.markdown(
        "1. Enter your **trip details**\n"
        "2. Add **planned expenses** before the trip\n"
        "3. Record **actual expenses** during the trip\n"
        "4. Check the **dashboard** and **charts** to stay on budget"
    )

# ------------------------------------------------------------
# 7. TRIP DETAILS PAGE
# ------------------------------------------------------------
elif page == "🧳 Trip Details":
    page_title("🧳 Trip Details", "Tell us about your trip.")
    old = st.session_state["trip"] or {}

    with st.container(border=True):
        with st.form("trip_form"):
            c1, c2 = st.columns(2)
            name = c1.text_input("Trip name", value=old.get("name", ""), placeholder="e.g. Goa Beach Holiday")
            destination = c2.text_input("Destination", value=old.get("destination", ""), placeholder="e.g. Goa, India")
            c3, c4, c5 = st.columns(3)
            travellers = c3.number_input("Number of travellers", min_value=1, max_value=100,
                                         value=old.get("travellers", 1), step=1)
            codes = list(CURRENCIES.keys())
            currency = c4.selectbox("Trip currency", codes, index=codes.index(old.get("currency", "INR")))
            budget = c5.number_input("Total trip budget", min_value=0.0,
                                     value=float(old.get("budget", 0.0)), step=500.0)
            saved = st.form_submit_button("💾 Save Trip Details", type="primary")

        if saved:
            # Input validation
            if not name.strip():
                st.error("Please enter a trip name.")
            elif not destination.strip():
                st.error("Please enter a destination.")
            elif budget <= 0:
                st.error("Total budget must be greater than 0.")
            else:
                st.session_state["trip"] = {
                    "name": name.strip(), "destination": destination.strip(),
                    "travellers": int(travellers), "currency": currency, "budget": float(budget),
                }
                st.success("Trip details saved! ✅")
                st.rerun()

    if st.session_state["trip"]:
        t = st.session_state["trip"]
        st.markdown("#### Current trip")
        m = st.columns(4)
        m[0].metric("Trip", t["name"])
        m[1].metric("Destination", t["destination"])
        m[2].metric("Travellers", t["travellers"])
        m[3].metric("Budget", money(t["budget"]))
        st.button("Next: Plan expenses ➜", on_click=go_to, args=("📝 Expense Planning",))
        if old and old["currency"] != t["currency"]:
            st.info("Note: changing the currency only changes the symbol. Amounts are not converted.")

# ------------------------------------------------------------
# 8. EXPENSE PLANNING PAGE
# ------------------------------------------------------------
elif page == "📝 Expense Planning":
    page_title("📝 Expense Planning", "Add the expenses you EXPECT to have.")
    require_trip()

    with st.container(border=True):
        with st.form("planned_form", clear_on_submit=True):
            c1, c2, c3 = st.columns([2, 3, 2])
            category = c1.selectbox("Category", CATEGORIES)
            desc = c2.text_input("Description", placeholder="e.g. Train tickets")
            amount = c3.number_input("Planned amount", min_value=0.0, step=100.0)
            add = st.form_submit_button("➕ Add Planned Expense", type="primary")
        if add:
            if not desc.strip():
                st.error("Please enter a description.")
            elif amount <= 0:
                st.error("Amount must be greater than 0.")
            else:
                st.session_state["planned"].append(
                    {"Category": category, "Description": desc.strip(), "Amount": float(amount)})
                st.success("Planned expense added ✅")
                st.rerun()

    st.markdown("#### Planned expenses")
    if st.session_state["planned"]:
        show_expense_table(st.session_state["planned"])
        c1, c2 = st.columns(2)
        c1.metric("Total planned", money(total(st.session_state["planned"])))
        c2.metric("Trip budget", money(st.session_state["trip"]["budget"]))
        delete_expense_box("planned", "planned")
    else:
        st.info("No planned expenses yet. Add your first one above.")

# ------------------------------------------------------------
# 9. ACTUAL EXPENSES PAGE
# ------------------------------------------------------------
elif page == "💳 Actual Expenses":
    page_title("💳 Actual Expense Tracking", "Record the money you REALLY spent.")
    require_trip()

    with st.container(border=True):
        with st.form("actual_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            category = c1.selectbox("Category", CATEGORIES)
            desc = c2.text_input("Description", placeholder="e.g. Dinner at beach cafe")
            c3, c4 = st.columns(2)
            amount = c3.number_input("Amount spent", min_value=0.0, step=100.0)
            when = c4.date_input("Date", value=date.today())
            add = st.form_submit_button("➕ Add Actual Expense", type="primary")
        if add:
            if not desc.strip():
                st.error("Please enter a description.")
            elif amount <= 0:
                st.error("Amount must be greater than 0.")
            else:
                st.session_state["actual"].append(
                    {"Category": category, "Description": desc.strip(),
                     "Amount": float(amount), "Date": str(when)})
                st.success("Actual expense recorded ✅")
                st.rerun()

    st.markdown("#### All actual expenses")
    if st.session_state["actual"]:
        show_expense_table(st.session_state["actual"])
        st.metric("💰 Total amount spent", money(total(st.session_state["actual"])))
        delete_expense_box("actual", "actual")
    else:
        st.info("No expenses recorded yet.")

# ------------------------------------------------------------
# 10. BUDGET DASHBOARD PAGE
# ------------------------------------------------------------
elif page == "📊 Budget Dashboard":
    page_title("📊 Budget Dashboard", "Your trip budget at a glance.")
    require_trip()

    trip = st.session_state["trip"]
    planned_total = total(st.session_state["planned"])
    actual_total = total(st.session_state["actual"])
    remaining = trip["budget"] - actual_total
    per_person = actual_total / trip["travellers"]

    st.subheader(f"{trip['name']} – {trip['destination']}")

    row1 = st.columns(3)
    row1[0].metric("Total Budget", money(trip["budget"]))
    row1[1].metric("Total Planned", money(planned_total))
    row1[2].metric("Total Actual", money(actual_total))
    row2 = st.columns(3)
    row2[0].metric("Remaining Budget", money(remaining))
    row2[1].metric("Per-person spent", money(per_person))
    row2[2].metric("Per-person planned", money(planned_total / trip["travellers"]))

    # Status message
    st.markdown("#### Budget status")
    if actual_total > trip["budget"]:
        st.error(f"🚨 Budget EXCEEDED by {money(actual_total - trip['budget'])}")
    elif planned_total > trip["budget"]:
        st.warning(f"⚠️ Within budget so far, but your PLAN is {money(planned_total - trip['budget'])} over budget.")
    else:
        st.success("✅ You are WITHIN budget. Great job!")

    used = actual_total / trip["budget"]
    st.progress(min(used, 1.0), text=f"{used * 100:.1f}% of budget used")

# ------------------------------------------------------------
# 11. CHARTS & REPORTS PAGE
# ------------------------------------------------------------
elif page == "📈 Charts & Reports":
    page_title("📈 Charts & Reports", "Compare your plan with reality.")
    require_trip()

    planned_cat = total_by_category(st.session_state["planned"])
    actual_cat = total_by_category(st.session_state["actual"])

    summary = pd.DataFrame({
        "Category": CATEGORIES,
        "Planned": [planned_cat[c] for c in CATEGORIES],
        "Actual": [actual_cat[c] for c in CATEGORIES],
    })
    summary["Difference (Planned - Actual)"] = summary["Planned"] - summary["Actual"]

    if total(st.session_state["planned"]) == 0 and total(st.session_state["actual"]) == 0:
        st.info("Add some planned or actual expenses to see charts.")
        st.stop()

    # Chart 1: planned vs actual (grouped bars)
    st.markdown("#### Planned vs Actual by category")
    long_df = summary.melt(id_vars="Category", value_vars=["Planned", "Actual"],
                           var_name="Type", value_name="Amount")
    bars = alt.Chart(long_df).mark_bar().encode(
        x=alt.X("Category:N", sort=CATEGORIES, axis=alt.Axis(labelAngle=0)),
        xOffset="Type:N",
        y=alt.Y("Amount:Q"),
        color=alt.Color("Type:N", scale=alt.Scale(domain=["Planned", "Actual"],
                                                  range=["#A3B18A", GREEN])),
        tooltip=["Category", "Type", "Amount"],
    ).properties(height=350, width="container")
    st.altair_chart(bars)

    # Chart 2 and 3: category-wise donut charts
    def donut(column, title):
        data = summary[summary[column] > 0]
        st.markdown(f"#### {title}")
        if data.empty:
            st.info("No data yet.")
            return
        chart = alt.Chart(data).mark_arc(innerRadius=60).encode(
            theta=alt.Theta(f"{column}:Q"),
            color=alt.Color("Category:N", scale=alt.Scale(domain=CATEGORIES, range=PALETTE)),
            tooltip=["Category", column],
        ).properties(height=320, width="container")
        st.altair_chart(chart)

    c1, c2 = st.columns(2)
    with c1:
        donut("Planned", "Planned expenses by category")
    with c2:
        donut("Actual", "Actual expenses by category")

    # Report table + download
    st.markdown("#### 📄 Summary report")
    st.dataframe(summary, hide_index=True)
    st.download_button("⬇️ Download report (CSV)", summary.to_csv(index=False),
                       file_name="tripwise_report.csv", mime="text/csv")

# ------------------------------------------------------------
# 12. CURRENCY CONVERTER PAGE
# ------------------------------------------------------------
elif page == "💱 Currency Converter":
    page_title("💱 Currency Converter", "Convert money between currencies.")
    st.info(
        "🌐 **Internet:** Live rates need an internet connection. "
        "If you are offline, TripWise automatically uses built-in APPROXIMATE rates."
    )

    codes = list(CURRENCIES.keys())
    default_from = st.session_state["trip"]["currency"] if st.session_state["trip"] else "INR"
    default_to = "USD" if default_from != "USD" else "INR"

    with st.container(border=True):
        c1, c2, c3 = st.columns(3)
        amount = c1.number_input("Amount", min_value=0.0, value=1000.0, step=100.0)
        from_cur = c2.selectbox("From", codes, index=codes.index(default_from))
        to_cur = c3.selectbox("To", codes, index=codes.index(default_to))
        convert = st.button("🔁 Convert", type="primary")

    if convert:
        if amount <= 0:
            st.error("Please enter an amount greater than 0.")
        else:
            live = get_live_rates()
            if live and from_cur in live and to_cur in live:
                rates, source = live, "🟢 Live rates (internet)"
            else:
                rates, source = OFFLINE_RATES, "🟠 Offline approximate rates (no internet)"
            # Convert: first to USD, then to the target currency
            result = amount / rates[from_cur] * rates[to_cur]
            rate = rates[to_cur] / rates[from_cur]
            st.session_state["conversion"] = (amount, from_cur, to_cur, result, rate, source)

    if "conversion" in st.session_state:
        a, f, t, r, rate, src = st.session_state["conversion"]
        st.success(f"**{a:,.2f} {f} = {r:,.2f} {t}**")
        st.caption(f"1 {f} = {rate:,.4f} {t}   |   Source: {src}")