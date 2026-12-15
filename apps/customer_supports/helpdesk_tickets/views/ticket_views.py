from apps.customer_supports.selectors.portal_selectors import SupportSmallSelector
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from apps.customer_supports.helpdesk_tickets.models.ticket_profile import HelpdeskTicket
from apps.customer_supports.helpdesk_tickets.forms.ticket_form import HelpdeskTicketForm

@login_required
def ticket_list_view(request):
    tickets = SupportSmallSelector.user_tickets(request.user)
    return render(request, 'helpdesk_tickets/ticket_list.html', {'tickets': tickets})

@login_required
def ticket_create_view(request):
    if request.method == 'POST':
        form = HelpdeskTicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.user = request.user
            ticket.save()
            return redirect('ticket_list')
    else:
        form = HelpdeskTicketForm()
    return render(request, 'helpdesk_tickets/ticket_form.html', {'form': form})

@login_required
def shift_request_api(request):
    import json
    from django.contrib import messages
    from django.http import JsonResponse
    from django.shortcuts import get_object_or_404

    if request.method == "GET":
        dept = (request.GET.get("department") or "").upper()
        qs = HelpdeskTicket.objects.all().order_by("-id")
        if not request.user.is_superuser:
            qs = qs.filter(user=request.user)
        if dept:
            qs = qs.filter(department=dept)
        rows = list(qs[:50].values("id", "subject", "department", "priority", "status", "shift_note", "created_at"))
        return JsonResponse({"ok": True, "requests": rows})

    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        data = request.POST
    ticket_id = data.get("ticket_id")
    dept = (data.get("department") or "SUPPORT").upper()
    note = (data.get("shift_note") or "").strip()[:255]
    if ticket_id:
        t = get_object_or_404(HelpdeskTicket, id=ticket_id)
        t.department = dept
        if note:
            t.shift_note = note
        t.save(update_fields=["department", "shift_note"])
        msg = f"Request #{t.id} shifted to {dept} department."
    else:
        t = HelpdeskTicket.objects.create(
            user=request.user,
            subject=(data.get("subject") or "Department Request")[:255],
            description=(data.get("description") or note or "Routed via Department Shift"),
            department=dept,
            priority=(data.get("priority") or "Medium"),
            shift_note=note,
        )
        msg = f"Request #{t.id} created & routed to {dept} department."
    messages.success(request, msg)
    return JsonResponse({"ok": True, "id": t.id, "department": t.department, "message": msg})
