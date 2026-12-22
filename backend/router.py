
def recommend_route(category, urgency):

    routes = {

        "Customer Support": {
            "department": "Customer Support",
            "action": "Investigate customer complaint"
        },

        "Finance & Payments": {
            "department": "Finance",
            "action": "Verify payment or invoice"
        },

        "Human Resources": {
            "department": "HR",
            "action": "Review employee request"
        },

        "IT Support": {
            "department": "IT Department",
            "action": "Investigate technical issue"
        },

        "Sales": {
            "department": "Sales",
            "action": "Assign sales representative"
        },

        "Vendor Management": {
            "department": "Vendor Management",
            "action": "Review supplier request"
        },

        "Legal & Compliance": {
            "department": "Legal Department",
            "action": "Review legal or compliance issue"
        },

        "General Enquiry": {
            "department": "General Enquiry",
            "action": "Provide requested information"
        }
    }

    result = routes.get(
        category,
        {
            "department": "Manual Review",
            "action": "Review email and assign department"
        }
    )

    if urgency == "Critical":

        result["action"] = (
            "Escalate immediately. " + result["action"]
        )

    elif urgency == "High":

        result["action"] = (
            "Prioritize for prompt review. " + result["action"]
        )

    return result
