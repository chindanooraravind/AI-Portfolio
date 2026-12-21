from pathlib import Path

def parse_validclaims(file_path,invalidstatus) -> dict:
    claim_details={}
    with open(file_path,"r",encoding="utf-8") as f:
        for line in f:
            content=line.strip()
            if not content:
                continue
            line_values=content.split(",")
            i = len(line_values)
            if i==3:
                claim_id,status,amount=line_values
                if not claim_id.startswith("ERR-") and status not in invalidstatus:
                    # yield {
                    #     "claim_id":claim_id,
                    #     "status":status,
                    #     "amount":float(amount)
                    # }
                    try:
                        parsed_amount=float(amount)
                    except ValueError:
                        continue
                    claim_details[claim_id]={"claim_id":claim_id,"status":status,"amount":parsed_amount}
                    
    return claim_details


if __name__ == "__main__" :
    # file_path= "/Users/aravindchindanoor/AI-Portfolio/python_practice/docs/sampletext.txt"
    base_dir=Path(__file__).resolve().parent
    file_path=base_dir/"docs"/"sampletext.txt"
    print(file_path)

    Ignored_status={"blocked","inactive"}
    claim_output=parse_validclaims(file_path,Ignored_status)
    # for claim in parse_validclaims(file_path,Ignored_status):
    #     print (claim)
    print(claim_output)

