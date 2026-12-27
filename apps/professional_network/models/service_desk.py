from datetime import timedelta
import uuid
from datetime import date, timedelta
from decimal import Decimal
from django.conf import settings
from django.db import models


def _next_no(model_cls, owner, field_name, prefix):
    last = model_cls.objects.filter(owner=owner).order_by("-id").first()
    seq = (last.id + 1) if last else 1
    candidate = f"{prefix}-{seq:04d}"
    while model_cls.objects.filter(owner=owner, **{field_name: candidate}).exists():
        seq += 1
        candidate = f"{prefix}-{seq:04d}"
    return candidate


class InstallationReport(models.Model):
    STATUS_CHOICES = [
        ("SCHEDULED", "Scheduled"),
        ("INSTALLED", "Installed"),
        ("SIGNED_OFF", "Signed Off"),
    ]
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="pn_installations"
    )
    report_no = models.CharField(max_length=40, db_index=True, blank=True)
    customer_name = models.CharField(max_length=160)
    customer_phone = models.CharField(max_length=30, blank=True, default="")
    site_address = models.CharField(max_length=255, blank=True, default="")
    supply_source = models.CharField(
        max_length=32,
        default="OUR_SUPPLY",
        choices=[
            ("OUR_SUPPLY", "Supply from Our Invoice"),
            ("OTHER_SUPPLY", "Supply from Others"),
            ("EXISTING_MACHINE", "Existing Machine Entry"),
            ("OUR_SUPPLY_OTHER_VENDOR", "Our Supply — Installed by Other Vendor"),
        ],
    )
    vendor_name = models.CharField(max_length=200, blank=True, default="")
    sales_doc_no = models.CharField(max_length=60, blank=True, default="")
    product_name = models.CharField(max_length=200)
    serial_number = models.CharField(max_length=100, blank=True, default="")
    installed_on = models.DateField(default=date.today)
    warranty_months = models.PositiveIntegerField(default=12)
    warranty_end_date = models.DateField(null=True, blank=True)
    technician_name = models.CharField(max_length=120, blank=True, default="")
    checklist_notes = models.TextField(blank=True, default="")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="INSTALLED")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]

    delivery_challan = models.ForeignKey(
        "taxes.ERPDeliveryChallan",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_records",
    )
    linked_call = models.ForeignKey(
        "ServiceCall",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="installation_reports",
    )

    def save(self, *args, **kwargs):
        if not self.report_no:
            self.report_no = _next_no(InstallationReport, self.owner, "report_no", "INST")
        if self.installed_on and self.warranty_months:
            self.warranty_end_date = self.installed_on + timedelta(days=30 * int(self.warranty_months))
        super().save(*args, **kwargs)

    @property
    def is_under_warranty(self):
        return bool(self.warranty_end_date and self.warranty_end_date >= date.today())


class AMCContract(models.Model):
    STATUS_CHOICES = [
        ("ACTIVE", "Active"),
        ("EXPIRING", "Expiring Soon"),
        ("EXPIRED", "Expired"),
        ("RENEWED", "Renewed"),
    ]
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="pn_amc_contracts"
    )
    contract_no = models.CharField(max_length=40, db_index=True, blank=True)
    customer_name = models.CharField(max_length=160)
    customer_phone = models.CharField(max_length=30, blank=True, default="")
    product_name = models.CharField(max_length=200)
    serial_number = models.CharField(max_length=100, blank=True, default="")
    start_date = models.DateField(default=date.today)
    end_date = models.DateField(null=True, blank=True)
    contract_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    visits_allowed = models.PositiveIntegerField(default=0, help_text='0 = Unlimited visits')
    visits_used = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="ACTIVE")
    installation_report = models.ForeignKey(
        InstallationReport,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="amc_contracts",
    )
    machines = models.ManyToManyField(
        "InstalledMachine",
        blank=True,
        related_name="amc_contracts",
    )
    invoice_doc_no = models.CharField(max_length=60, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]

    def save(self, *args, **kwargs):
        if not self.contract_no:
            self.contract_no = _next_no(AMCContract, self.owner, "contract_no", "AMC")
        if not self.end_date and self.start_date:
            self.end_date = self.start_date + timedelta(days=365)
        if self.end_date and self.status != "RENEWED":
            days_left = (self.end_date - date.today()).days
            if days_left < 0:
                self.status = "EXPIRED"
            elif days_left <= 30:
                self.status = "EXPIRING"
            else:
                self.status = "ACTIVE"
        super().save(*args, **kwargs)

    @property
    def visits_remaining(self):
        return max(0, int(self.visits_allowed) - int(self.visits_used))

    @property
    def is_valid_cover(self):
        # AMC visits are unlimited; validity is governed by contract dates.
        return bool(self.end_date and self.end_date >= date.today())


class ServiceCall(models.Model):
    CALL_TYPES = [
        ("WARRANTY", "Warranty Service"),
        ("AMC", "AMC Visit"),
        ("PAID_CALL", "Paid Call / AMC Expired"),
        ("OUTSIDE_PRODUCT", "Outside Product (Call Basis)"),
    ]
    STATUS_CHOICES = [
        ("OPEN", "Open"),
        ("ASSIGNED", "Assigned"),
        ("IN_PROGRESS", "In Progress"),
        ("PENDING_SPARES", "Pending Spares"),
        ("COMPLETED", "Completed"),
        ("BILLED", "Billed / Invoiced"),
    ]
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="pn_service_calls"
    )
    call_no = models.CharField(max_length=40, db_index=True, blank=True)
    call_type = models.CharField(max_length=24, choices=CALL_TYPES, default="PAID_CALL")
    customer_name = models.CharField(max_length=160)
    customer_phone = models.CharField(max_length=30, blank=True, default="")
    product_name = models.CharField(max_length=200)
    serial_number = models.CharField(max_length=100, blank=True, default="")
    sales_doc_no = models.CharField(max_length=60, blank=True, default="")
    amc_contract = models.ForeignKey(
        AMCContract, on_delete=models.SET_NULL, null=True, blank=True, related_name="service_calls"
    )
    complaint = models.TextField(blank=True, default="")
    technician_name = models.CharField(max_length=120, blank=True, default="")
    service_charge = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    spare_item_id = models.IntegerField(null=True, blank=True)
    spare_name = models.CharField(max_length=200, blank=True, default="")
    spare_qty = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    spare_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    gst_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("18.00"))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="OPEN")
    invoice_doc_no = models.CharField(max_length=60, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]

    record_kind = models.CharField(
        max_length=16,
        choices=[("CALL", "Call Register"), ("REPORT", "Visit Report")],
        default="CALL",
        db_index=True,
    )
    source = models.CharField(
        max_length=24,
        choices=[
            ("DIRECT", "Direct Call"),
            ("INSTALLATION", "From Installation"),
            ("VISIT_REPORT", "From Visit Report"),
        ("INVOICE", "From Sales Bill"),
            ("ENQUIRY", "From Service Enquiry"),
        ],
        default="DIRECT",
    )
    machines = models.ManyToManyField(
        "InstalledMachine",
        blank=True,
        related_name="service_calls",
    )
    linked_calls = models.ManyToManyField(
        "self",
        symmetrical=False,
        blank=True,
        related_name="visit_reports",
    )
    work_done_notes = models.TextField(blank=True, default="")
    pending_reason = models.CharField(max_length=255, blank=True, default="")
    technician_signature = models.TextField(blank=True, default="")
    customer_signature = models.TextField(blank=True, default="")
    delivery_challan = models.ForeignKey(
        "taxes.ERPDeliveryChallan",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_records",
    )

    def save(self, *args, **kwargs):
        if not self.call_no:
            self.call_no = _next_no(ServiceCall, self.owner, "call_no", "SRV")
        super().save(*args, **kwargs)

    @property
    def taxable_total(self):
        return (self.service_charge or Decimal("0.00")) + (self.spare_amount or Decimal("0.00"))

    @property
    def grand_total(self):
        tax = (self.taxable_total * (self.gst_rate or Decimal("0.00"))) / Decimal("100")
        return (self.taxable_total + tax).quantize(Decimal("0.01"))


class InstalledMachine(models.Model):
    """One Installation Report -> Many Machines (Permanent Machine History)"""

    report = models.ForeignKey(
        InstallationReport,
        on_delete=models.CASCADE,
        related_name="machines",
    )
    existing_qr_data = models.TextField(blank=True, default="", help_text="Raw data from existing QR/Barcode on machine")
    machine_code = models.CharField(max_length=40, unique=True, blank=True)
    product_name = models.CharField(max_length=255)
    serial_no = models.CharField(max_length=120, blank=True, db_index=True)
    model_no = models.CharField(max_length=120, blank=True)
    installation_date = models.DateField(null=True, blank=True)
    warranty_months = models.PositiveIntegerField(default=12)
    warranty_end_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)

    def save(self, *args, **kwargs):
        if not self.machine_code:
            self.machine_code = f"BRX-MCH-{uuid.uuid4().hex[:6].upper()}"
        supply = getattr(self.report, "supply_source", "")
        if supply in ("OTHER_SUPPLY", "EXISTING_MACHINE"):
            self.warranty_months = 0
            self.warranty_end_date = None
        elif self.warranty_months > 0 and self.installation_date:
            self.warranty_end_date = self.installation_date + timedelta(days=30 * self.warranty_months)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.product_name} ({self.serial_no or self.machine_code})"


class InstallationPart(models.Model):
    """Catalogue parts / accessories used during installation"""

    machine = models.ForeignKey(
        InstalledMachine,
        on_delete=models.CASCADE,
        related_name="parts_used",
    )
    part_name = models.CharField(max_length=255)
    qty = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("1.00"))
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    is_billable = models.BooleanField(default=False)

    @property
    def line_total(self):
        return self.qty * self.unit_price if self.is_billable else Decimal("0.00")

    def __str__(self):
        return f"{self.part_name} x {self.qty}"
