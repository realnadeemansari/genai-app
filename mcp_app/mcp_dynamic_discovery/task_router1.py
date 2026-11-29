
def detect_categories(query):

    query = query.lower()

    if "refund" in query:
        return ["policy", "customer", "payment"]

    if "payment" in query:
        return ["payment"]

    if "shipment" in query or "delivery" in query:
        return ["shipping"]

    if "inventory" in query or "stock" in query:
        return ["inventory"]

    if "policy" in query:
        return ["policy"]

    return []
