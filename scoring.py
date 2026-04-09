def score_vendor(data, ideal_price, ideal_delivery):

    breakdown = {}
    score = 0

    # Price (25)
    s = max(0, 25 - abs(data['price'] - ideal_price)/100) if data['price'] else 0
    breakdown['Price'] = round(s,2)
    score += s

    # Total Cost (10)
    s = 10 if data['total_cost'] else 5
    breakdown['Total Cost'] = s
    score += s

    # Delivery (15)
    s = max(0, 15 - abs(data['delivery'] - ideal_delivery)*2) if data['delivery'] else 0
    breakdown['Delivery'] = s
    score += s

    # Quality (10)
    s = 10 if data['quality'] else 5
    breakdown['Quality'] = s
    score += s

    # Hidden Charges (10)
    s = 0 if data['hidden_charges'] else 10
    breakdown['Hidden Charges'] = s
    score += s

    # Payment (5)
    s = 5 if data['payment_terms'] else 2
    breakdown['Payment'] = s
    score += s

    # Warranty (5)
    s = 5 if data['warranty'] else 0
    breakdown['Warranty'] = s
    score += s

    # Compliance (10)
    s = 10 if data['compliance'] else 3
    breakdown['Compliance'] = s
    score += s

    # Risk (5)
    s = 0 if data['risk'] else 5
    breakdown['Risk'] = s
    score += s

    # Professionalism (5)
    s = 5 if data['professional'] else 2
    breakdown['Professionalism'] = s
    score += s

    return round(score, 2), breakdown