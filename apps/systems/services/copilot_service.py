def answer_copilot_query(query: str, metrics: dict, role: str = "superuser", warnings: list = None) -> str:
    q = (query or "").lower().strip()
    if not q: return ""
    w_cnt = len(warnings or [])
    if any(k in q for k in ("fraud", "alert", "audit", "risk", "gst", "stock", "sla")):
        return f"[{role.upper()} Risk Copilot] Active Alerts: {w_cnt} | High-Value Orders: {metrics['high_value_orders']} | Audits: {metrics['audit_count']}."
    if any(k in q for k in ("revenue", "sales", "order", "escrow", "money", "saas")):
        return f"[{role.upper()} Finance Copilot] Orders: {metrics['total_orders']} | Revenue: INR {metrics['total_revenue']} | Escrow Held: INR {metrics['escrow_held']}."
    if any(k in q for k in ("pending", "approval", "queue", "review")):
        tot = metrics['pending_catalogues'] + metrics['pending_services'] + metrics['pending_roles']
        return f"[{role.upper()} Ops Copilot] {tot} Pending Approvals (Cat: {metrics['pending_catalogues']}, Svc: {metrics['pending_services']}, Roles: {metrics['pending_roles']})."
    return f"[{role.upper()} Copilot] {metrics['total_users']} Users | {metrics['approved_catalogues']} Catalogues | {metrics['approved_services']} Services | {w_cnt} Risk Alerts."
