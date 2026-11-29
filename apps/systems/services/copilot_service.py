def answer_copilot_query(query: str, metrics: dict) -> str:
    q = (query or "").lower().strip()
    if not q:
        return ""
    if any(k in q for k in ("revenue", "sales", "order", "escrow", "money")):
        return (
            f"AI Revenue Intelligence ? Total Orders: {metrics['total_orders']} | "
            f"Revenue: INR {metrics['total_revenue']} | Escrow Held: INR {metrics['escrow_held']}. "
            f"Action: Release delivered escrow orders promptly to accelerate seller payouts."
        )
    if any(k in q for k in ("pending", "approval", "queue", "review")):
        total_pending = metrics['pending_catalogues'] + metrics['pending_services'] + metrics['pending_roles']
        return (
            f"AI Bottleneck Alert ? {total_pending} Pending Approvals "
            f"(Catalogues: {metrics['pending_catalogues']}, Services: {metrics['pending_services']}, Roles: {metrics['pending_roles']})."
        )
    if any(k in q for k in ("fraud", "alert", "audit", "risk")):
        return (
            f"AI Risk & Anomaly Monitor ? High-Value Orders (> INR 50,000): {metrics['high_value_orders']} | "
            f"Audit Logs Tracked: {metrics['audit_count']}."
        )
    return (
        f"AI Executive Briefing ? {metrics['total_users']} Users | "
        f"{metrics['approved_catalogues']} Approved Catalogues | {metrics['approved_services']} Verified Services | "
        f"{metrics['total_orders']} Orders (INR {metrics['total_revenue']})."
    )
