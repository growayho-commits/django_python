from django import forms
from ..models import RoleUpgradeRequest


class RoleUpgradeRequestForm(forms.ModelForm):
    """
    Form for Members, Sellers, Merchants, and Executives to submit a role upgrade request.
    All KYC fields remain optional initially and can be enforced via config later.
    """
    class Meta:
        model = RoleUpgradeRequest
        fields = [
            'requested_role', 'business_name', 'gst_number', 'pan_number',
            'aadhaar_number', 'udyam_msme_number', 'iec_code',
            'fssai_number', 'drug_license_number', 'warehouse_fleet_rc',
            'brand_auth_letter', 'cancelled_cheque', 'reason',
        ]
        widgets = {
            'requested_role': forms.Select(attrs={'class': 'form-select w-full rounded-xl border border-slate-300 px-3 py-2 text-sm'}),
            'business_name': forms.TextInput(attrs={'class': 'form-control w-full rounded-xl border border-slate-300 px-3 py-2 text-sm', 'placeholder': 'Business / Store Name (Optional)'}),
            'gst_number': forms.TextInput(attrs={'class': 'form-control w-full rounded-xl border border-slate-300 px-3 py-2 text-sm', 'placeholder': 'GST Number (Optional)'}),
            'pan_number': forms.TextInput(attrs={'class': 'form-control w-full rounded-xl border border-slate-300 px-3 py-2 text-sm', 'placeholder': 'PAN Number (Optional)'}),
            'aadhaar_number': forms.TextInput(attrs={'class': 'form-control w-full rounded-xl border border-slate-300 px-3 py-2 text-sm', 'placeholder': 'Aadhaar Number (Optional)'}),
            'udyam_msme_number': forms.TextInput(attrs={'class': 'form-control w-full rounded-xl border border-slate-300 px-3 py-2 text-sm', 'placeholder': 'Udyam / MSME Number (Optional)'}),
            'iec_code': forms.TextInput(attrs={'class': 'form-control w-full rounded-xl border border-slate-300 px-3 py-2 text-sm', 'placeholder': 'Import Export Code - IEC (Optional)'}),
            'fssai_number': forms.TextInput(attrs={'class': 'form-control w-full rounded-xl border border-slate-300 px-3 py-2 text-sm', 'placeholder': 'FSSAI License (Optional)'}),
            'drug_license_number': forms.TextInput(attrs={'class': 'form-control w-full rounded-xl border border-slate-300 px-3 py-2 text-sm', 'placeholder': 'Drug License (Optional)'}),
            'warehouse_fleet_rc': forms.TextInput(attrs={'class': 'form-control w-full rounded-xl border border-slate-300 px-3 py-2 text-sm', 'placeholder': 'Warehouse / Fleet RC Details (Optional)'}),
            'reason': forms.Textarea(attrs={'class': 'form-control w-full rounded-xl border border-slate-300 px-3 py-2 text-sm', 'rows': 2, 'placeholder': 'Brief note about your business / service (Optional)'}),
        }

    def __init__(self, *args, **kwargs):
        excluded_roles = kwargs.pop('excluded_roles', None)
        super().__init__(*args, **kwargs)

        excluded_set = {r.lower() for r in (excluded_roles or [])} | {'superuser'}
        if 'requested_role' in self.fields:
            current_choices = self.fields['requested_role'].choices
            self.fields['requested_role'].choices = [
                (choice_value, choice_label)
                for choice_value, choice_label in current_choices
                if choice_value.lower() not in excluded_set
            ]
        for name, field in self.fields.items():
            if name != 'requested_role':
                field.required = False
