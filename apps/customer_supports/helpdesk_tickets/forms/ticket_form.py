from django import forms
from apps.customer_supports.helpdesk_tickets.models.ticket_profile import HelpdeskTicket


class HelpdeskTicketForm(forms.ModelForm):
    class Meta:
        model = HelpdeskTicket
        fields = ['subject', 'department', 'priority', 'description']
        widgets = {
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Short summary of request...'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Only necessary details...'}),
        }
