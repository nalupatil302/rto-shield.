from urllib.parse import quote

import pandas as pd
import streamlit as st

from scoring import analyse, digits

st.set_page_config(page_title="RTO Shield", layout="wide")
st.markdown(
    """<div style="background:#12355b;padding:28px;border-radius:14px;margin-bottom:16px">
    <div style="color:#ffffff;font-size:38px;font-weight:800">🛡️ RTO Shield</div>
    <div style="color:#d6e6f5;font-size:17px">Catch risky COD orders before you ship them.
    See why each one is risky and what to do next.</div></div>""",
    unsafe_allow_html=True,
)
file = st.file_uploader("Upload orders CSV", type="csv")
loss = st.number_input("Loss per returned order (₹)", min_value=0, value=150)

try:
    data = pd.read_csv(file if file else "sample_orders.csv", dtype=str).fillna("")
    result = analyse(data)
except (ValueError, pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError) as error:
    st.error(f"Could not read this file. {error}")
    st.stop()

if not file:
    st.info("Showing sample data. Upload your CSV to check your own orders.")

high = result[result["risk"] == "High"]
medium = result[result["risk"] == "Medium"]
cards = [("📦 Total orders", len(result)), ("🔴 High risk", len(high)),
         ("🟡 Medium risk", len(medium)), ("💸 Loss at risk", f"₹{len(high) * loss:,.0f}")]
for column, (label, value) in zip(st.columns(4), cards):
    with column.container(border=True):
        st.metric(label, value)

orders_tab, chart_tab, action_tab = st.tabs(["Orders", "Risk chart", "WhatsApp actions"])

with orders_tab:
    table = result[["order_id", "name", "amount", "risk", "score", "reasons", "action"]].copy()
    table["risk"] = table["risk"].map({"High": "🔴 High", "Medium": "🟡 Medium", "Low": "🟢 Low"})
    st.dataframe(table, hide_index=True, column_config={
        "score": st.column_config.ProgressColumn("score", min_value=0, max_value=100, format="%d")})
    safe = table.replace(r"^([=+\-@])", r"'\1", regex=True)
    st.download_button("Download report", safe.to_csv(index=False), "rto_report.csv", "text/csv")

with chart_tab:
    st.bar_chart(result["risk"].value_counts())

with action_tab:
    risky = result[result["risk"] != "Low"]
    if risky.empty:
        st.success("No risky orders. You can ship all of them.")
    for _, row in risky.iterrows():
        with st.container(border=True):
            st.markdown(f"*Order {row['order_id']}* | {row['risk']} risk | {row['action']}")
            st.caption(row["reasons"])
            phone = digits(row["phone"])
            if len(phone) != 10:
                st.warning("Phone number is invalid. Check it manually.")
                continue
            message = (f"Hi {row['name']}, please confirm your COD order {row['order_id']} "
                       f"of ₹{row['amount']}. Reply YES and share your full address.")
            st.link_button("Send WhatsApp confirmation",
                           f"https://wa.me/91{phone}?text={quote(message)}")
