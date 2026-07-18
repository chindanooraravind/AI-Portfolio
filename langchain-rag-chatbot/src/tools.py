from langchain_core.tools import tool


@tool
def get_claim_status(claim_id: str) -> str:
    """
    Get claim status using claim ID.
    """

    mock_data = {
        "12345": "Under Investigation",
        "67890": "Resolved"
    }

    return mock_data.get(
        claim_id,
        "Claim not found"
    )


@tool
def get_customer_claims(customer_id: str) -> str:
    """
    Get all claims for customer.
    """

    mock_data = {
        "CUST001": [
            "12345 - Fraud",
            "67890 - Dispute"
        ]
    }

    return str(
        mock_data.get(customer_id, [])
    )


def create_policy_search_tool(retriever):

    @tool
    def search_policy(query: str) -> str:
        """
        Search policy documents.
        """

        docs = retriever.invoke(query)

        return "\n\n".join(
            d.page_content
            for d in docs
        )

    return search_policy


def create_tools(retriever):

    search_policy = create_policy_search_tool(retriever)

    return [
        get_claim_status,
        get_customer_claims,
        search_policy
    ]