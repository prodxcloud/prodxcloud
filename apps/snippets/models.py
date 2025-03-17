from django.db import models
from pygments.lexers import get_all_lexers
from pygments.styles import get_all_styles
from django.contrib.auth import get_user_model
from django.utils.text import slugify

LEXERS = [item for item in get_all_lexers() if item[1]]
LANGUAGE_CHOICES = sorted([(item[1][0], item[0]) for item in LEXERS])
STYLE_CHOICES = sorted([(item, item) for item in get_all_styles()])

User = get_user_model()

class Snippet(models.Model):
    created = models.DateTimeField(auto_now_add=True)
    title = models.CharField(max_length=100, blank=True, default='')
    code = models.TextField()
    linenos = models.BooleanField(default=False)
    language = models.CharField(choices=LANGUAGE_CHOICES, default='python', max_length=100)
    style = models.CharField(choices=STYLE_CHOICES, default='friendly', max_length=100)

    class Meta:
        ordering = ['created']


class Sales(models.Model):
    region = models.CharField(max_length = 255)
    country = models.CharField(max_length=255)
    ptype = models.CharField(max_length=255)
    channel = models.CharField(max_length=255)
    date = models.DateField(auto_now=False)
    quantity = models.IntegerField()
    price = models.FloatField()
    cost = models.FloatField()
    revenue = models.FloatField()
    profit = models.FloatField()

    class Meta:
        ordering = ['cost']


class LowCodeApp(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    components = models.JSONField()
    html = models.TextField()
    css = models.TextField(blank=True)
    js = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_published = models.BooleanField(default=False)
    slug = models.SlugField(unique=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class InfrastructureWorkflow(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    )

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    resource_type = models.CharField(max_length=50)  # eks, ec2, vpc, etc.
    config = models.JSONField()  # Store terraform configuration
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    logs = models.TextField(blank=True)  # Store deployment logs

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.resource_type}"

    def save(self, *args, **kwargs):
        if not self.name:
            self.name = f"{self.resource_type}-{self.created_at.strftime('%Y%m%d-%H%M%S')}"
        super().save(*args, **kwargs)
