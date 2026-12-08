"""Rule-based COD return-risk scoring."""
import pandas as pd

REQUIRED = ["order_id", "name", "phone", "address", "pincode", "amount", "payment", "past_returns"]


def digits(value):
    return "".join(c for c in str(value) if c.isdigit())


def score_order(row, repeat_phones=()):
    """Return (score 0-100, list of reasons). Prepaid orders score 0."""
    if str(row["payment"]).strip().upper() != "COD":
        return 0, ["Prepaid order"]
    score, reasons = 0, []
    phone = digits(row["phone"])
    checks = [
        (len(phone) != 10, 30, "Invalid phone number"),
        (len(str(row["address"]).strip()) < 20, 25, "Short address"),
        (len(digits(row["pincode"])) != 6, 20, "Invalid pincode"),
        (float(row["amount"]) > 1500, 15, "High COD amount"),
        (float(row["past_returns"]) > 0, 40, "Returned orders before"),
        (phone in repeat_phones, 20, "Same phone on multiple orders"),
    ]
    for failed, points, reason in checks:
        if failed:
            score += points
            reasons.append(reason)
    return min(score, 100), reasons


def level(score):
    return "High" if score >= 50 else "Medium" if score >= 25 else "Low"


def next_action(risk, reasons):
    """Suggest what the seller should do, based on why the order is risky."""
    if risk == "Low":
        return "Ship"
    if "Returned orders before" in reasons:
        return "Ask for prepayment"
    if "Invalid phone number" in reasons:
        return "Hold and verify contact"
    if "Short address" in reasons or "Invalid pincode" in reasons:
        return "Confirm full address"
    return "Confirm order on WhatsApp"


def validate(df):
    """Reject rows whose numbers cannot be scored."""
    for column in ("amount", "past_returns"):
        numbers = pd.to_numeric(df[column], errors="coerce")
        bad = df[~numbers.between(0, 10_000_000)]
        if not bad.empty:
            ids = ", ".join(bad["order_id"].astype(str).head(5))
            raise ValueError(f"Fix '{column}' (number, 0 or more) for orders: {ids}")


def analyse(df):
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing))
    if df.empty:
        raise ValueError("The file has no orders.")
    validate(df)
    df = df.copy()
    phones = df["phone"].map(digits)
    repeats = set(phones[phones.duplicated()])
    results = [score_order(row, repeats) for _, row in df.iterrows()]
    df["score"] = [s for s, _ in results]
    df["risk"] = df["score"].map(level)
    df["reasons"] = [", ".join(r) for _, r in results]
    df["action"] = [next_action(r, t) for r, t in zip(df["risk"], df["reasons"])]
    return df.sort_values("score", ascending=False)
