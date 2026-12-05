import streamlit as st
import pandas as pd
from datetime import date
from Project import add_medicine, remove_medicine, load_data, check_expired, check_low_stock

st.set_page_config(
    page_title="MediStock | Medicine Manager",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- Styling ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: linear-gradient(135deg, #f4fbf7 0%, #f5f8ff 55%, #eef8f3 100%); }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #103f35 0%, #176b55 100%); }
[data-testid="stSidebar"] * { color: #ffffff !important; }
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] { color: #ffffff !important; }
.main .block-container { padding-top: 1.8rem; padding-bottom: 3rem; max-width: 1250px; }
.hero {
  padding: 1.5rem 1.8rem; border-radius: 22px; color: white;
  background: linear-gradient(120deg, #114b3d, #218765);
  box-shadow: 0 12px 28px rgba(17,75,61,.16); margin-bottom: 1.2rem;
}
.hero h1 { color: white; font-size: 2rem; margin: 0; font-weight: 800; }
.hero p { color: #e0f5eb; margin: .45rem 0 0 0; font-size: .98rem; }
.metric-card {
  background: rgba(255,255,255,.92); border: 1px solid #e0eee6;
  border-radius: 18px; padding: 1.1rem 1.2rem; min-height: 118px;
  box-shadow: 0 6px 20px rgba(25,70,52,.06);
}
.metric-label { color: #64756c; font-size: .85rem; font-weight: 600; }
.metric-value { color: #123d31; font-size: 2rem; font-weight: 800; margin-top: .25rem; }
.metric-icon { font-size: 1.3rem; }
.section-title { color: #174c3d; font-size: 1.25rem; font-weight: 800; margin: .5rem 0 1rem 0; }
div.stButton > button {
  background: linear-gradient(90deg, #176b55, #22966e); color: white;
  border: 0; border-radius: 10px; font-weight: 700; min-height: 2.7rem;
}
div.stButton > button:hover { background: #104b3c; color: white; border: 0; }
.stTextInput input, .stNumberInput input, .stDateInput input, div[data-baseweb="select"] {
  border-radius: 10px !important;
}
div[data-testid="stDataFrame"] { border: 1px solid #e0eee6; border-radius: 14px; overflow: hidden; }
</style>
""", unsafe_allow_html=True)

def safe_load():
    df = load_data()
    if df is None or df.empty:
        return pd.DataFrame(columns=["Name", "Quantity", "Expiry_Date"])
    df = df.copy()
    df.columns = df.columns.str.strip()
    if "Expiry_Date" not in df.columns and "Expiry Date" in df.columns:
        df = df.rename(columns={"Expiry Date": "Expiry_Date"})
    for col in ["Name", "Quantity", "Expiry_Date"]:
        if col not in df.columns:
            df[col] = None
    df["Name"] = df["Name"].fillna("").astype(str)
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").fillna(0).astype(int)
    df["Expiry_Date"] = pd.to_datetime(df["Expiry_Date"], errors="coerce")
    return df[["Name", "Quantity", "Expiry_Date"]]

def metric_card(icon, label, value, note=""):
    st.markdown(
        f'<div class="metric-card"><div class="metric-icon">{icon}</div>'
        f'<div class="metric-label">{label}</div><div class="metric-value">{value}</div>'
        f'<div style="color:#84958c;font-size:.78rem;margin-top:.25rem">{note}</div></div>',
        unsafe_allow_html=True
    )

# ---------- Header ----------
st.markdown("""
<div class="hero">
  <h1>💊 MediStock Dashboard</h1>
  <p>Medicine inventory • Expiry tracking • Stock alerts — all in one place</p>
</div>
""", unsafe_allow_html=True)

df = safe_load()
today = pd.Timestamp(date.today())
expired_df = df[df["Expiry_Date"].notna() & (df["Expiry_Date"] < today)]
expiring_df = df[df["Expiry_Date"].notna() & (df["Expiry_Date"] >= today) &
                 (df["Expiry_Date"] <= today + pd.Timedelta(days=30))]
low_df = df[df["Quantity"] < 5]
total_units = int(df["Quantity"].sum()) if not df.empty else 0

m1, m2, m3, m4 = st.columns(4)
with m1: metric_card("🧴", "Medicine types", len(df), "Unique entries in inventory")
with m2: metric_card("📦", "Total units", total_units, "Units currently recorded")
with m3: metric_card("⏳", "Expiring in 30 days", len(expiring_df), "Check these soon")
with m4: metric_card("🚨", "Expired medicines", len(expired_df), "Review before use")

st.write("")
with st.sidebar:
    st.markdown("## 💊 MediStock")
    st.caption("INVENTORY MANAGEMENT")
    choice = st.radio(
        "NAVIGATION",
        ["Dashboard", "Add Medicine", "Remove Medicine", "View Inventory", "Expiry & Stock Alerts"],
        label_visibility="visible"
    )
    st.markdown("---")
    st.caption("Keep medicine records accurate and up to date.")

if choice == "Dashboard":
    st.markdown('<div class="section-title">Inventory overview</div>', unsafe_allow_html=True)
    left, right = st.columns([1.3, 1])
    with left:
        st.markdown("#### 📋 Recent inventory")
        if df.empty:
            st.info("Your inventory is empty. Use **Add Medicine** to add your first item.")
        else:
            display = df.copy()
            display["Expiry_Date"] = display["Expiry_Date"].dt.strftime("%Y-%m-%d").fillna("Not set")
            st.dataframe(display.tail(8).iloc[::-1], use_container_width=True, hide_index=True)
    with right:
        st.markdown("#### 🔔 Attention needed")
        if not expired_df.empty:
            st.error(f"{len(expired_df)} medicine type(s) have expired. Review them immediately.")
        if not expiring_df.empty:
            st.warning(f"{len(expiring_df)} medicine type(s) expire within 30 days.")
        if not low_df.empty:
            st.info(f"{len(low_df)} medicine type(s) have low stock (less than 5 units).")
        if expired_df.empty and expiring_df.empty and low_df.empty:
            st.success("No expiry or low-stock alerts right now.")

elif choice == "Add Medicine":
    st.markdown('<div class="section-title">➕ Add a medicine</div>', unsafe_allow_html=True)
    st.write("Enter the medicine details below to update your inventory.")
    with st.form("add_medicine_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input("Medicine name", placeholder="e.g. Paracetamol")
            quantity = st.number_input("Quantity (units)", min_value=1, step=1, value=1)
        with c2:
            expiry_date = st.date_input("Expiry date", min_value=date(1900, 1, 1))
            st.caption("Please verify the expiry date from the medicine packaging.")
        submitted = st.form_submit_button("➕ Add to inventory", use_container_width=True)
    if submitted:
        if not name.strip():
            st.error("Please enter a medicine name.")
        else:
            add_medicine(name.strip(), int(quantity), expiry_date.strftime("%Y-%m-%d"))
            st.success(f"Added **{name.strip()}** to the inventory.")
            st.rerun()

elif choice == "Remove Medicine":
    st.markdown('<div class="section-title">🗑️ Remove a medicine</div>', unsafe_allow_html=True)
    if df.empty:
        st.info("No medicines to remove yet.")
    else:
        names = sorted(df["Name"].dropna().unique().tolist())
        selected = st.selectbox("Choose medicine name", names)
        st.warning("This removes every inventory row with the selected medicine name.")
        if st.button("Remove selected medicine", use_container_width=True):
            remove_medicine(selected)
            st.success(f"Removed {selected}.")
            st.rerun()

elif choice == "View Inventory":
    st.markdown('<div class="section-title">📦 Medicine inventory</div>', unsafe_allow_html=True)
    if df.empty:
        st.info("No inventory records found. Add a medicine to get started.")
    else:
        search = st.text_input("🔎 Search medicine", placeholder="Type a medicine name...")
        filtered = df[df["Name"].str.contains(search, case=False, na=False)] if search else df.copy()
        filtered = filtered.copy()
        filtered["Expiry_Date"] = filtered["Expiry_Date"].dt.strftime("%Y-%m-%d").fillna("Not set")
        st.caption(f"Showing {len(filtered)} of {len(df)} record(s)")
        st.dataframe(filtered, use_container_width=True, hide_index=True)
        st.download_button(
            "⬇️ Download inventory as CSV",
            data=filtered.to_csv(index=False).encode("utf-8"),
            file_name="medicine_inventory.csv",
            mime="text/csv"
        )

elif choice == "Expiry & Stock Alerts":
    st.markdown('<div class="section-title">🔔 Expiry and stock alerts</div>', unsafe_allow_html=True)
    tab1, tab2, tab3 = st.tabs(["Expired", "Expiring in 30 days", "Low stock"])
    with tab1:
        if expired_df.empty:
            st.success("No expired medicines found.")
        else:
            st.error("Expired medicines — review and remove from usable stock.")
            out = expired_df.copy()
            out["Expiry_Date"] = out["Expiry_Date"].dt.strftime("%Y-%m-%d")
            st.dataframe(out, use_container_width=True, hide_index=True)
    with tab2:
        if expiring_df.empty:
            st.success("No medicines expiring in the next 30 days.")
        else:
            out = expiring_df.copy()
            out["Expiry_Date"] = out["Expiry_Date"].dt.strftime("%Y-%m-%d")
            st.warning("These medicines expire within the next 30 days.")
            st.dataframe(out, use_container_width=True, hide_index=True)
    with tab3:
        if low_df.empty:
            st.success("No low-stock medicines found.")
        else:
            st.warning("Low stock is defined as fewer than 5 units.")
            st.dataframe(low_df, use_container_width=True, hide_index=True)

st.markdown("---")
st.caption("MediStock • Student project demo. Always verify expiry and inventory information against physical stock.")
