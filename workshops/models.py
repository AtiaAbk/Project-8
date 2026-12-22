import secrets

from django.db import models


def generate_registration_id() -> str:
    """Generate a unique 12-character registration ID in the format REG-XXXXXXXX."""
    while True:
        candidate = f"REG-{secrets.token_hex(4).upper()}"
        if not Registration.objects.filter(registration_id=candidate).exists():
            return candidate


class Workshop(models.Model):
    """A workshop offered for public registration."""

    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=200)
    description = models.TextField()
    duration = models.CharField(max_length=100)
    venue = models.CharField(max_length=200)
    scheduled_date = models.DateField()
    registration_open = models.BooleanField(default=True)

    class Meta:
        ordering = ['scheduled_date', 'code']

    def __str__(self) -> str:
        return f"{self.code} - {self.title}"


class Registration(models.Model):
    """A visitor's registration for a workshop."""

    STATUS_PENDING = 'Pending'
    STATUS_CONFIRMED = 'Confirmed'
    STATUS_CANCELLED = 'Cancelled'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_CONFIRMED, 'Confirmed'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    registration_id = models.CharField(max_length=12, unique=True, editable=False)
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    workshop = models.ForeignKey(
        Workshop,
        on_delete=models.PROTECT,
        related_name='registrations',
    )
    message = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-submitted_at']

    def save(self, *args, **kwargs) -> None:
        if not self.registration_id:
            self.registration_id = generate_registration_id()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.registration_id} ({self.full_name})"
