from django.db import models

from django.core.validators import MinValueValidator


#members database
class Member(models.Model):

    MINISTRY_CHOICES = [
        ('General', 'General'),
        ('Worship', 'Worship'),
        ('Youth', 'Youth'),
        ('Prayer', 'Prayer'),
        ('Children', 'Children'),
        ('Media', 'Media'),
        ('Ushering', 'Ushering'),
        ('Other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
    ]

    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=15)
    email = models.EmailField(unique=True)
    ministry = models.CharField(
        max_length=30,
        choices=MINISTRY_CHOICES,
        default='General'
    )
    joined_date = models.DateField()
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='Pending'
    )
    notes = models.TextField(blank=True)

    def __str__(self):
        return self.full_name

    class Meta:
        ordering = ['full_name']

#Event database
class Event(models.Model):
    CATEGORY_CHOICES = [
    ('worship', 'Worship'),
    ('prayer', 'Prayer'),
    ('youth', 'Youth'),
    ('special', 'Special Events'),
    ]

    category = models.CharField(
    max_length=20,
    choices=CATEGORY_CHOICES,
    default='worship'
    )

    title = models.CharField(max_length=200)

    description = models.TextField()

    event_date = models.DateField()

    start_time = models.TimeField()

    end_time = models.TimeField(blank=True, null=True)

    location = models.CharField(max_length=250)

    image_url = models.URLField(blank=True)

    registration_url = models.URLField(blank=True)

    is_featured = models.BooleanField(default=False)

    is_published = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['event_date', 'start_time']

    def __str__(self):
        return self.title

# Event Registration
class EventRegistration(models.Model):

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='registrations'
    )

    family_name = models.CharField(max_length=150)

    members_count = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )

    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-registered_at']

    def __str__(self):
        return f"{self.family_name} - {self.event.title}"

