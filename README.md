# RTO Shield: COD Return Risk Checker

## Chosen vertical
Industries

## Problem identified
Small online sellers lose shipping money when Cash on Delivery orders are refused or returned.

## Target audience
Small Indian online sellers. Persona: a solo store owner who checks orders before dispatch.

## Proposed solution
An explainable risk checker that scores each order, shows the reasons and suggests the next action.

## Approach and logic
Prepaid orders score 0. COD orders get points for:
- Invalid phone: 30
- Short address (under 20 characters): 25
- Invalid pincode: 20
- Amount above Rs 1500: 15
- Past returns: 40
- Same phone on multiple orders: 20

Score is capped at 100. 50 or more is High, 25 or more is Medium, otherwise Low.
The next action depends on the reasons: ship, confirm address, verify contact, ask for prepayment, or confirm on WhatsApp.

## Technology stack
Python, Streamlit, Pandas, pytest

## How it works
1. Check a single order by entering its details.
2. Or upload a CSV with: order_id, name, phone, address, pincode, amount, payment, past_returns.
3. View summary cards, risk chart and order table.
4. Download the report or send a WhatsApp confirmation.

## Run locally
    pip install -r requirements.txt
    streamlit run app.py
    python -m pytest

## Assumptions and limitations
- Indian 10-digit phone numbers and 6-digit pincodes.
- Past returns are provided by the seller.
- Rule weights are estimates, not validated on real data.
- WhatsApp messages are sent manually.
- Sample data is fake.

## Live application
https://ntevtzsv5dtc2kqyymxs88.streamlit.app/
