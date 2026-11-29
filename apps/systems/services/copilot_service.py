def answer_copilot_query(query: str, metrics: dict) -> str:
    q = (query or "").lower()
    if not q:
        return ""
    if "revenue" in q or "sales" in q or "order" in q:
        return (
            f"Total Orders: {metrics['total_orders']} | "
            f"Total Revenue: INR {metrics['total_revenue']} | "
            f"Escrow Held: INR {metrics['escrow_held']}."
        )
    if "pending" in q or "approval" in q:
        return (
            f"Pending Approvals ? Catalogues: {metrics['pending_catalogues']}, "
            f"Service Providers: {metrics['pending_services']}, "
            f"Role Requests: {metrics['pending_roles']}."
        )
    if "fraud" in q or "alert" in q or "audit" in q:
        return (
            f"High-Value Orders (> INR 50,000): {metrics['high_value_orders']} | "
            f"Recent Audit Logs: {metrics['audit_count']}."
        )
    return (
        f"Platform Snapshot ? Users: {metrics['total_users']}, "
        f"Approved Catalogues: {metrics['approved_catalogues']}, "
        f"Approved Services: {metrics['approved_services']}, "
        f"Orders: {metrics['total_orders']} (INR {metrics['total_revenue']})."
    )
