import re

def extract_data(text):
    text = text.lower()
    data = {}

    # Price per unit
    price_match = re.search(r'(\d+)\s*(per unit|/unit)', text)
    data['price'] = int(price_match.group(1)) if price_match else None

    # Total cost
    total_match = re.search(r'total.*?(\d+)', text)
    data['total_cost'] = int(total_match.group(1)) if total_match else None

    # Delivery time
    delivery_match = re.search(r'(\d+)\s*days', text)
    data['delivery'] = int(delivery_match.group(1)) if delivery_match else None

    # Quality
    data['quality'] = any(word in text for word in [
        "iso", "premium", "high quality", "certified"
    ])

    # Hidden charges
    data['hidden_charges'] = any(word in text for word in [
        "extra", "additional", "excluding", "transport extra"
    ])

    # Payment terms
    data['payment_terms'] = any(word in text for word in [
        "credit", "net", "after delivery"
    ])

    # Warranty
    data['warranty'] = "warranty" in text

    # Compliance
    data['compliance'] = ("price" in text and "delivery" in text)

    # Risk
    data['risk'] = any(word in text for word in [
        "delay", "uncertain", "subject to"
    ])

    # Professionalism
    data['professional'] = len(text) > 100 and "regards" in text

    return data