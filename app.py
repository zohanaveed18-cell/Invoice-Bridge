import streamlit as st
import pandas as pd
from datetime import date, timedelta

st.set_page_config(
    page_title="InvoiceBridge | Invoice Finance",
    page_icon="🌉",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Theme and styling ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #F4F7FA; color: #243B53; }
[data-testid="stSidebar"] { background: #102A43; }
[data-testid="stSidebar"] * { color: #F4F7FA !important; }
.hero {
  background: linear-gradient(120deg, #102A43 0%, #164E63 100%);
  padding: 28px 30px; border-radius: 18px; color: white; margin-bottom: 22px;
}
.hero h1 { color: white; margin: 0 0 8px 0; font-size: 2rem; }
.hero p { color: #D9EAF0; margin: 0; font-size: 1rem; }
.metric-card {
  background: white; padding: 18px 20px; border-radius: 14px;
  border: 1px solid #E3EAF0; min-height: 112px;
}
.metric-label { color: #627D98; font-size: .88rem; margin-bottom: 8px; }
.metric-value { color: #102A43; font-size: 1.65rem; font-weight: 800; }
.section-title { color: #102A43; font-size: 1.2rem; font-weight: 800; margin: 18px 0 10px; }
.info-card {
  background: white; padding: 18px; border-radius: 14px;
  border: 1px solid #E3EAF0; height: 100%;
}
.small-muted { color: #627D98; font-size: .9rem; }
div.stButton > button { border-radius: 9px; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

# ---------- Demo data ----------
if "invoices" not in st.session_state:
    st.session_state.invoices = [
        {"Invoice ID": "INV-1001", "Buyer": "ABC Retail Ltd.", "Amount (PKR)": 500000,
         "Due Date": date.today()+timedelta(days=30), "Supplier": "Bright Star Foods", "Status": "Verified"},
        {"Invoice ID": "INV-1002", "Buyer": "Metro Supplies", "Amount (PKR)": 320000,
         "Due Date": date.today()+timedelta(days=40), "Supplier": "Demo SME", "Status": "Under Review"},
        {"Invoice ID": "INV-1003", "Buyer": "North Star Traders", "Amount (PKR)": 275000,
         "Due Date": date.today()+timedelta(days=60), "Supplier": "Demo SME", "Status": "Funded"},
        {"Invoice ID": "INV-1004", "Buyer": "City Stores", "Amount (PKR)": 400000,
         "Due Date": date.today()+timedelta(days=45), "Supplier": "Urban Office Supplies", "Status": "Verified"},
    ]
if "transactions" not in st.session_state:
    st.session_state.transactions = [
        {"Date": "2026-12-10", "Reference": "TRX-7001", "Description": "Demo funding — INV-1003",
         "Amount (PKR)": 264000, "Status": "Completed"}
    ]

# ---------- Sidebar ----------
st.sidebar.markdown("## 🌉 InvoiceBridge")
st.sidebar.caption("Submit • Finance • Grow")
st.sidebar.divider()
role = st.sidebar.selectbox("Demo role", ["Supplier / SME", "Funder"])
page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Submit Invoice", "My Invoices", "Funding Marketplace", "Transactions", "About"],
)
st.sidebar.divider()
st.sidebar.caption("University demonstration prototype")
st.sidebar.caption("No real money or financing is processed.")

# ---------- Helpers ----------
def money(value):
    return f"Rs. {value:,.0f}"

def metric(label, value, note=""):
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div><div class="small-muted">{note}</div></div>',
        unsafe_allow_html=True,
    )

def hero(title, subtitle):
    st.markdown(
        f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )

st.session_state.setdefault("offers", [])
st.sidebar.caption("Switch roles in this tab. Reloading resets the demo.")

def notify(message):
    st.session_state.notice = message
    st.rerun()

def invoice_header(inv):
    st.subheader(f"{inv['Invoice ID']} · {money(inv['Amount (PKR)'])}")
    days = (inv["Due Date"] - date.today()).days
    st.text(f"{inv['Supplier']}  →  {inv['Buyer']}  •  Due {inv['Due Date']:%d %b %Y} ({days} days left)")

def breakdown(face, advance, fee):
    profit = face - advance - fee
    for col, (label, value) in zip(st.columns(3), [
        ("Supplier receives", advance), ("Platform fee", fee), ("Funder profit", profit)]):
        col.metric(label, money(value))
    st.caption(f"Supplier discount {money(face-advance)}  •  Funder collects {money(face-fee)} at maturity  •  Expected term return {profit/advance:.2%}")

def show_terms(inv, offer):
    invoice_header(inv)
    st.write(f"**Offer #{offer['ID']} · {offer['Decision']}**")
    breakdown(inv["Amount (PKR)"], offer["Advance"], offer["Fee"])

def decide(inv, offer, decision):
    if inv["Status"] != "Offer pending" or offer["Decision"] != "Pending":
        return
    offer["Decision"] = decision
    accepted = decision == "Accepted"
    inv["Status"] = "Funded" if accepted else "Verified"
    if accepted:
        st.session_state.transactions.append({
            "Date": date.today().isoformat(), "Reference": f"TRX-{7001+len(st.session_state.transactions)}",
            "Description": f"Demo funding — {inv['Invoice ID']}", "Amount (PKR)": offer["Advance"],
            "Status": "Completed"})
    notify("Offer accepted. Demo payment recorded in Transactions." if accepted
           else "Offer declined. The invoice is available for a new offer.")

for offer in st.session_state.offers:
    if offer["Decision"] == "Pending":
        inv = next(i for i in st.session_state.invoices if i["Invoice ID"] == offer["Invoice ID"])
        if inv["Due Date"] <= date.today():
            offer["Decision"] = inv["Status"] = "Expired"

if "notice" in st.session_state:
    st.success(st.session_state.pop("notice"))

# ---------- Pages ----------
if page == "Dashboard":
    hero("Smarter cash flow starts here.", "A digital marketplace concept connecting businesses with potential invoice funders.")
    invoices = st.session_state.invoices
    total = sum(int(x["Amount (PKR)"]) for x in invoices)
    funded = sum(int(x["Amount (PKR)"]) for x in invoices if x["Status"] == "Funded")
    c1, c2, c3 = st.columns(3)
    with c1: metric("Invoices submitted", str(len(invoices)), "Across this demo account")
    with c2: metric("Invoice value", money(total), "Total submitted value")
    with c3: metric("Funded invoice value", money(funded), "Illustrative demo activity")

    st.markdown('<div class="section-title">How InvoiceBridge works</div>', unsafe_allow_html=True)
    cols = st.columns(4)
    steps = [
        ("01", "Submit", "The business uploads an unpaid invoice."),
        ("02", "Verify", "Invoice and buyer details are reviewed."),
        ("03", "Match", "Eligible invoices are shown to potential funders."),
        ("04", "Settle", "The supplier accepts an offer and a demo payment is recorded."),
    ]
    for col, (num, title, desc) in zip(cols, steps):
        with col:
            st.markdown(f'<div class="info-card"><div class="small-muted">{num}</div><h3>{title}</h3><p>{desc}</p></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">Recent invoices</div>', unsafe_allow_html=True)
    st.dataframe(pd.DataFrame(invoices), width="stretch", hide_index=True)

elif page == "Submit Invoice":
    hero("Submit an invoice", "Enter invoice details to add a sample record to this local demo.")
    if role == "Funder":
        st.info("Select Supplier / SME to submit an invoice.")
        st.stop()
    with st.form("invoice_form"):
        left, right = st.columns(2)
        with left:
            invoice_id = st.text_input("Invoice ID", placeholder="e.g. INV-1005")
            buyer = st.text_input("Buyer / customer name")
            amount = st.number_input("Invoice amount (PKR)", min_value=1, step=1000, value=100000)
        with right:
            due_date = st.date_input("Invoice due date", value=date.today()+timedelta(days=30), min_value=date.today()+timedelta(days=1))
            supplier = st.text_input("Supplier / business name", placeholder="Your business")
            notes = st.text_area("Additional notes (optional)")
        submitted = st.form_submit_button("Submit demo invoice", type="primary", width="stretch")
        if submitted:
            if not invoice_id.strip() or not buyer.strip():
                st.error("Please enter an Invoice ID and buyer name.")
            elif any(x["Invoice ID"].lower() == invoice_id.strip().lower() for x in st.session_state.invoices):
                st.error("This Invoice ID already exists in the demo.")
            else:
                st.session_state.invoices.append({
                    "Invoice ID": invoice_id.strip(),
                    "Buyer": buyer.strip(),
                    "Amount (PKR)": int(amount),
                    "Due Date": due_date,
                    "Status": "Submitted", "Supplier": supplier.strip() or "Demo SME", "Notes": notes.strip(),
                })
                notify("Invoice submitted. Open My Invoices to simulate verification.")

elif page == "My Invoices":
    hero("My invoices", "Review the sample invoices and their current demo statuses.")
    df = pd.DataFrame(st.session_state.invoices)
    if not df.empty:
        st.dataframe(df, width="stretch", hide_index=True)
        st.download_button("Download invoice list (CSV)", df.to_csv(index=False).encode("utf-8"),
                           file_name="invoicebridge_invoices.csv", mime="text/csv")
    else:
        st.info("No invoices have been submitted yet.")


    if role == "Supplier / SME":
        for inv in st.session_state.invoices:
            if inv["Status"] in ("Submitted", "Under Review") and inv["Due Date"] > date.today():
                if st.button(f"Simulate verification · {inv['Invoice ID']}"):
                    inv["Status"] = "Verified"
                    notify("Verified for demo purposes. Open Funding Marketplace as Funder.")

    st.subheader("Funding offers")
    if role != "Supplier / SME":
        st.info("Switch to Supplier / SME to review offers.")
    else:
        if not st.session_state.offers:
            st.info("Switch to Funder and open Funding Marketplace to make an offer.")
        for offer in reversed(st.session_state.offers):
            inv = next(i for i in st.session_state.invoices if i["Invoice ID"] == offer["Invoice ID"])
            with st.container(border=True):
                show_terms(inv, offer)
                if offer["Decision"] == "Pending":
                    if inv["Due Date"] <= date.today():
                        st.warning("This invoice has reached its due date.")
                        continue
                    left, right = st.columns(2)
                    if left.button("Accept offer", key=f"accept_{offer['ID']}", type="primary"):
                        decide(inv, offer, "Accepted")
                    if right.button("Decline offer", key=f"decline_{offer['ID']}"):
                        decide(inv, offer, "Declined")

elif page == "Funding Marketplace":
    hero("Funding marketplace", "Choose an invoice and offer the supplier an early payment in PKR.")
    if role != "Funder":
        st.info("Select Funder in the sidebar to send offers. Review them as Supplier / SME under My Invoices.")
    else:
        st.caption("Demo assumption • InvoiceBridge takes 1% of the invoice at maturity, rounded to the nearest rupee. Returns assume full buyer payment.")
        available = [i for i in st.session_state.invoices
                     if i["Status"] == "Verified" and i["Due Date"] > date.today()]
        if not available:
            st.info("No verified invoices are available. Check your offers below or verify a new demo invoice in My Invoices.")
        for inv in available:
            ref, face = inv["Invoice ID"], inv["Amount (PKR)"]
            fee = (face + 50) // 100
            with st.container(border=True):
                invoice_header(inv)
                if face - fee < 2:
                    st.warning("Invoice too small for a positive return in whole rupees.")
                    continue
                advance = st.number_input("Early payment to supplier (PKR)", min_value=1,
                    max_value=face, value=max(1, face * 94 // 100), step=1, key=f"amount_{ref}")
                profit = face - fee - advance
                if profit <= 0:
                    st.error(f"Offer at most {money(face - fee - 1)} to leave a positive return after the fee.")
                else:
                    breakdown(face, advance, fee)
                if st.button("Send offer", key=f"send_{ref}", type="primary", disabled=profit <= 0):
                    if profit > 0 and inv["Status"] == "Verified":
                        st.session_state.offers.append({"ID": len(st.session_state.offers)+1,
                            "Invoice ID": ref, "Advance": advance, "Fee": fee, "Decision": "Pending"})
                        inv["Status"] = "Offer pending"
                        notify(f"Offer sent for {ref}. Switch to Supplier / SME → My Invoices to review it.")
        if st.session_state.offers:
            st.subheader("My offers")
            for offer in reversed(st.session_state.offers):
                inv = next(i for i in st.session_state.invoices if i["Invoice ID"] == offer["Invoice ID"])
                with st.container(border=True):
                    show_terms(inv, offer)

elif page == "Transactions":
    hero("Transactions", "Track illustrative activity recorded in this demo.")
    df = pd.DataFrame(st.session_state.transactions)
    if not df.empty:
        st.dataframe(df, width="stretch", hide_index=True)
        st.download_button("Download transactions (CSV)", df.to_csv(index=False).encode("utf-8"),
                           file_name="invoicebridge_transactions.csv", mime="text/csv")
    else:
        st.info("No demo transactions are available.")

elif page == "About":
    hero("About InvoiceBridge", "A fintech concept designed to help SMEs manage delayed invoice payments.")
    st.markdown("""
    ### The problem
    Small and medium-sized businesses may wait 30, 60 or 90 days for customers to pay invoices.
    This delay can create cash-flow pressure and make it difficult to pay suppliers, salaries and operating costs.

    ### The proposed solution
    InvoiceBridge is a proposed digital platform where a business can submit an unpaid invoice,
    have its details reviewed, and potentially connect with a suitable funder for early payment.

    ### Key stakeholders
    - **Suppliers / SMEs:** submit invoices and seek earlier access to cash.
    - **Funders:** review eligible opportunities and decide whether to provide financing.
    - **Buyers:** are the customers expected to pay the original invoices.
    - **InvoiceBridge:** facilitates discovery, information exchange and tracking.
    - **Verification and payment partners:** may support checks and payment operations.

    ### Important project disclaimer
    This is an educational prototype using sample data. It does not verify real invoices, provide credit,
    accept deposits, arrange actual funding, or process payments. A real launch in Pakistan would require
    legal and regulatory assessment, appropriate approvals, partner due diligence, KYC/AML controls,
    cybersecurity safeguards and operational risk management.
    """)
