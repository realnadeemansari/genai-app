
# Sometime in distributed systems, duplicate requests can occur due to network retries or client-side issues. 
# To handle this, we can implement idempotency in our payment processing system. 
# The following code demonstrates a simple idempotent payment processing function that ensures the same operation ID does not result in multiple charges.

payments = {}
actual_charges = 0


def charge_customer(operation_id: str, amount: int):
    global actual_charges

    if operation_id in payments:
        print("Duplicate request detected; returning saved result")
        return payments[operation_id]

    actual_charges += 1

    result = {
        "operation_id": operation_id,
        "amount": amount,
        "status": "charged",
    }

    payments[operation_id] = result
    return result


first = charge_customer("refund_123", 500)
second = charge_customer("refund_123", 500)

print(first)
print(second)
print("Actual charges:", actual_charges)
