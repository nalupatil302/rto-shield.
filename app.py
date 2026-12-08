from urllib.parse import quote

import pandas as pd
import streamlit as st

from scoring import analyse, digits

st.set_page_config(page_title="RTO Shield", layout="wide")
st.title("RTO Shield")
st.write("Find risky COD orders before you ship them.")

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
a, b, c = st.columns(3)
a.metric("Total orders", len(result))
b.metric("High risk", len(high))
c.metric("Shipping loss at risk", f"₹{len(high) * loss}")

st.bar_chart(result["risk"].value_counts())
st.dataframe(result[["order_id", "name", "amount", "risk", "score", "reasons", "action"]], hide_index=True)

st.subheader("Confirm risky orders on WhatsApp")
for _, row in result[result["risk"] != "Low"].iterrows():
    phone = digits(row["phone"])
    if len(phone) != 10:
        st.write(f"Order {row['order_id']}: phone number is invalid, check it manually.")
        continue
    message = (f"Hi {row['name']}, please confirm your COD order {row['order_id']} "
               f"of ₹{row['amount']}. Reply YES and share your full address.")
    st.link_button(f"Message {row['name']} (order {row['order_id']})",
                   f"https://wa.me/91{phone}?text={quote(message)}")
