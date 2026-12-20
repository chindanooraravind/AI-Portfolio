from collections import defaultdict
from decimal import Decimal
from typing import Optional

raw_claim_docs = [
    {"claim_id": "CLM-1001", "merchant_id": "MRC-500", "net_settlement": "$1,245.50", "doc_type": "receipt"},
    {"claim_id": "CLM-1001", "merchant_id": "MRC-500", "net_settlement": "1245.50", "doc_type": "receipt_rescan"},  # duplicate
    {"claim_id": "CLM-1002", "merchant_id": "MRC-500", "net_settlement": None, "doc_type": "chargeback_notice"},     # missing amount
    {"claim_id": "CLM-1003", "merchant_id": "MRC-720", "net_settlement": "$320.00", "doc_type": "settlement_pdf"},
    {"claim_id": "CLM-1004", "merchant_id": "MRC-720", "net_settlement": "", "doc_type": "low_dpi_scan"},            # blank amount
    {"claim_id": "CLM-1005", "merchant_id": "MRC-720", "net_settlement": "$89.25", "doc_type": "receipt"},
]

def parse_amount(value: Optional[str]) -> Decimal:
    if not value:
        return Decimal("0.00")
    clean_value = value.replace("$","").replace(",","").strip()
    return Decimal(clean_value)

processed_records=set()
cleaned_records=[]

for doc in raw_claim_docs:
    if not doc["merchant_id"] in processed_records:
        processed_records.add(doc["merchant_id"])
        cleaned_doc= {**doc,"net_settlement":parse_amount(doc["net_settlement"])}
        cleaned_records.append(cleaned_doc)

print(cleaned_records)




