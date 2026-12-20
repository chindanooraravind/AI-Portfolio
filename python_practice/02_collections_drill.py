doc_queue = ["CLM-101", "CLM-102", "CLM-103", "CLM-102", "CLM-104"]
blocked_claims = {"CLM-103"}
claim_status = {
    "CLM-101": "pending",
    "CLM-102": "pending",
    "CLM-103": "blocked",
    "CLM-104": "blocked",
}


# Add "CLM-105" to doc_queue, add "CLM-106" to blocked_claims, and add "CLM-105": "pending" to claim_status.
doc_queue.append("CLM-105") # use append method for list
blocked_claims.add("CLM-106") # use add method for set
claim_status["CLM-105"]="pending"

#Remove "CLM-103" from blocked_claims safely (so it wouldn't crash even if it weren't there), and remove "CLM-103" from claim_status.

blocked_claims.discard("CLM-103")
claim_status.pop("CLM-103",None)

# Loop through doc_queue and build:
# a set called unique_seen tracking every claim ID you've processed
# a list called clean_queue containing only unique claim IDs that are not in blocked_claims
# Print clean_queue, unique_seen, and loop over claim_status.items() to print each remaining claim_id -> status.

unique_seen=set()
cleaned_queue=[]
for doc in doc_queue:
    if doc not in unique_seen:
        unique_seen.add(doc)
        if doc not in blocked_claims:
            if claim_status.get(doc) != "blocked":
                cleaned_queue.append(doc)


print(f"cleaned-Queue ----{cleaned_queue}")
print(f"unique_seen -------'{unique_seen}")

for id,status in claim_status.items():
    print(f"{id} and its status is {status}")
