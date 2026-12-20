disputes = [
    {"merchant_name": "Amazon", "amount": 150.00, "status": "OPEN"},
    {"merchant_name": "BestBuy", "amount": 600.00, "status": "CLOSED"},
    {"merchant_name": "Amazon", "amount": 300.50, "status": "UNDER_REVIEW"},
    {"merchant_name": "Target", "amount": 120.00, "status": "OPEN"},
    {"merchant_name": "Target", "amount": 95.00, "status": "OPEN"},
]


def get_high_value_merchants(disputes: list[dict], min_total: float) -> list[dict]:
    for dispute in disputes:
        trans_sts=dispute["status"]
        if trans_sts == "OPEN" or trans_sts == "UNDER_REVIEW":

            merchant=dispute["merchant_name"]
            amt=dispute["amount"]
            if(merchant in unique_merchants):
                unique_merchants[merchant]=unique_merchants.get(merchant)+amt
                print(merchant)
            else:
                unique_merchants.add((merchant,amt))
    # 1. Filter only OPEN or UNDER_REVIEW records
    # 2. Aggregate total amount (rounded to 2 decimals) and dispute_count per merchant
    # 3. Keep merchants where total_amount >= min_total
    # 4. Return list of dicts sorted by total_amount descending:
    #    [{"merchant": ..., "total_amount": ..., "dispute_count": ...}, ...]
    return unique_merchants


if __name__ == "__main__":
    result = get_high_value_merchants(disputes, min_total=200.0)
    print(result)