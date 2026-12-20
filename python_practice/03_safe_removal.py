# testing for branch
claim_batch = ["CLM-101", "ERR-99", "ERR-100", "CLM-102", "ERR-101", "CLM-103"]
claim_status = {
    "CLM-101": "pending",
    "CLM-102": "blocked",
    "CLM-103": "approved",
    "CLM-104": "blocked",
}


# Filter claim_batch: Create a new list valid_claims containing only items that do not start with "ERR-" (use .startswith("ERR-")). (Bonus: try removing "ERR-" items directly inside for c in claim_batch: first just to watch Python accidentally skip "ERR-100"!)
cleaned_claimbatch=list()
while claim_batch:
    clm_id=claim_batch.pop(0)
    if not clm_id.startswith("ERR-"):
        cleaned_claimbatch.append(clm_id)

for claim_key in list(claim_status):
    if claim_status.get(claim_key)=="blocked":
        claim_status.pop(claim_key,None)


print(claim_status)




# Remove "blocked" entries from claim_status: Safely remove every key whose value is "blocked" without triggering RuntimeError: dictionary changed size during iteration—either by looping over list(claim_status.keys()) with .pop(key, None) or using a dict comprehension.