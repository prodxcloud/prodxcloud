from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid
from django.conf import settings

# This SaaS platform helps small to medium-sized ethical and sustainable Product brands quickly create authentic, detailed, and SEO-optimized product content that resonates with conscious consumers. By automating content generation and integrating payment processing, it saves brands time and expands their market reach.. each products user can create products, can add paymnet method, we have stripe app, paypal app, cyrpto . we need tables, what are api that needs to be created. aiside from we we will also on google analytics integration, keywords analysist, site audits, we needs django models. views. urls. and ai prompt

# Core Value Proposition
# The platform automates the creation of values-driven product descriptions and SEO metadata, saving niche businesses time and improving their online visibility.

def default_json_field():
    return dict()

class Brand(models.Model):
    """Brand model for Product companies"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='brands')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    website = models.URLField(blank=True)
    logo = models.ImageField(upload_to='brand_logos/', blank=True, null=True)
    sustainability_focus = models.TextField(help_text="Brand's sustainability values and practices")
    target_audience = models.CharField(max_length=500, help_text="Primary target demographic")
    brand_voice = models.CharField(max_length=100, choices=[
        ('professional', 'Professional'),
        ('casual', 'Casual & Friendly'),
        ('luxury', 'Luxury & Sophisticated'),
        ('activist', 'Activist & Bold'),
        ('minimalist', 'Clean & Minimalist')
    ], default='casual')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # AI-related fields for enhanced data
    ai_risk_assessment = models.JSONField(default=default_json_field, null=True, blank=True, help_text='AI-generated risk assessment for the operation')
    ai_completion_prediction = models.JSONField(default=default_json_field, null=True, blank=True, help_text='AI-generated prediction for operation completion')
    ai_code_adopted = models.BooleanField(null=True, blank=True, help_text='Indicates if AI-generated source code was adopted/used')
    user_modification_details = models.JSONField(default=default_json_field, null=True, blank=True, help_text='Details of user modifications to AI-generated source code or configurations')

    query_terms = models.JSONField(
        null=True,
        blank=True,
        help_text="Query terms used for AI processing",
        default=default_json_field
    )
    inputs = models.JSONField(
        null=True,
        blank=True,
        help_text="Inputs used for AI processing",
        default=default_json_field
    )
    search_keys = models.JSONField(
        null=True,
        blank=True,
        help_text="Search keys used for AI processing",
        default=default_json_field
    )
    search_results = models.JSONField(
        null=True,
        blank=True,
        help_text="Search results from AI processing",
        default=default_json_field
    )
    # New AI-related Agents and models fields
    ai_model_editable_field_1 = models.CharField(null=True, blank=True, max_length=255)
    ai_model_editable_field_2 = models.JSONField(null=True, blank=True, default=default_json_field)
    ai_model_editable_field_3 = models.JSONField(null=True, blank=True, default=default_json_field)
    ai_model_editable_field_4 = models.JSONField(null=True, blank=True, default=default_json_field)
    ai_model_editable_field_5 = models.CharField(null=True, blank=True, max_length=255)
    ai_model_editable_field_6 = models.CharField(null=True, blank=True, max_length=255)
    
    # Reserved fields for future use
    reserved_field_1 = models.TextField(blank=True, null=True)
    reserved_field_2 = models.TextField(blank=True, null=True)
    reserved_field_boolean = models.BooleanField(default=False)
    reserved_field_json_1 = models.JSONField(default=default_json_field, null=True, blank=True)
    reserved_field_json_2 = models.JSONField(default=default_json_field, null=True, blank=True)
    
    def __str__(self):
        return self.name

class MarketplaceProduct(models.Model):
    """Marketplace product (distinct from billing products)."""
    PRODUCT_CATEGORIES = [
        ('clothing', 'Clothing'),
        ('accessories', 'Accessories'),
        ('footwear', 'Footwear'),
        ('bags', 'Bags & Purses'),
        ('jewelry', 'Jewelry'),
        ('home', 'Home & Lifestyle'),
    ]
    
    SUSTAINABILITY_FEATURES = [
        ('organic', 'Organic Materials'),
        ('recycled', 'Recycled Materials'),
        ('fair_trade', 'Fair Trade'),
        ('carbon_neutral', 'Carbon Neutral'),
        ('biodegradable', 'Biodegradable'),
        ('cruelty_free', 'Cruelty Free'),
        ('local_made', 'Locally Made'),
        ('zero_waste', 'Zero Waste'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=300)
    category = models.CharField(max_length=50, choices=PRODUCT_CATEGORIES)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    sku = models.CharField(max_length=100, unique=True)
    
    # Product details for AI generation
    materials = models.TextField(help_text="Materials used in the product")
    colors = models.CharField(max_length=200, help_text="Available colors")
    sizes = models.CharField(max_length=200, help_text="Available sizes")
    care_instructions = models.TextField(blank=True)
    
    # Sustainability info
    sustainability_features = models.JSONField(default=list, help_text="List of sustainability features")
    origin_country = models.CharField(max_length=100, blank=True)
    certifications = models.TextField(blank=True, help_text="Sustainability certifications")
    
    # Product images
    primary_image = models.ImageField(upload_to='products/', blank=True, null=True)
    
    # SEO & Analytics
    current_description = models.TextField(blank=True)
    meta_title = models.CharField(max_length=60, blank=True)
    meta_description = models.CharField(max_length=160, blank=True)
    
    subscription_product = models.ForeignKey(
        'subscriptions.Product',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='marketplace_products',
        help_text="Billing product from subscriptions app"
    )
    # Declared exactly as the FastAPI client declares it — a bare nullable UUID
    # with NO foreign-key constraint (vxcloud_fastapiclient/app/orm/marketplace.py).
    # Deliberately not a Django ForeignKey: FastAPI is in production and accepts
    # this id straight from the client (ProductCreate/UpdateSchema), so a real FK
    # would make Postgres reject writes it currently allows.
    subscription_plan_id = models.UUIDField(
        null=True,
        blank=True,
        help_text="Optional plan mapping for access or billing (subscriptions_subscriptionplan.id)",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # AI-related fields for enhanced data
    ai_risk_assessment = models.JSONField(default=default_json_field, null=True, blank=True, help_text='AI-generated risk assessment for the operation')
    ai_completion_prediction = models.JSONField(default=default_json_field, null=True, blank=True, help_text='AI-generated prediction for operation completion')
    ai_code_adopted = models.BooleanField(null=True, blank=True, help_text='Indicates if AI-generated source code was adopted/used')
    user_modification_details = models.JSONField(default=default_json_field, null=True, blank=True, help_text='Details of user modifications to AI-generated source code or configurations')

    query_terms = models.JSONField(
        null=True,
        blank=True,
        help_text="Query terms used for AI processing",
        default=default_json_field
    )
    inputs = models.JSONField(
        null=True,
        blank=True,
        help_text="Inputs used for AI processing",
        default=default_json_field
    )
    search_keys = models.JSONField(
        null=True,
        blank=True,
        help_text="Search keys used for AI processing",
        default=default_json_field
    )
    search_results = models.JSONField(
        null=True,
        blank=True,
        help_text="Search results from AI processing",
        default=default_json_field
    )
    # New AI-related Agents and models fields
    ai_model_editable_field_1 = models.CharField(null=True, blank=True, max_length=255)
    ai_model_editable_field_2 = models.JSONField(null=True, blank=True, default=default_json_field)
    ai_model_editable_field_3 = models.JSONField(null=True, blank=True, default=default_json_field)
    ai_model_editable_field_4 = models.JSONField(null=True, blank=True, default=default_json_field)
    ai_model_editable_field_5 = models.CharField(null=True, blank=True, max_length=255)
    ai_model_editable_field_6 = models.CharField(null=True, blank=True, max_length=255)
    
    def __str__(self):
        return f"{self.brand.name} - {self.name}"

    class Meta:
        db_table = 'marketplace_product'
        verbose_name = "Marketplace Product"
        verbose_name_plural = "Marketplace Products"

class MarketplaceProductImage(models.Model):
    """Additional product images"""
    product = models.ForeignKey(MarketplaceProduct, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='products/')
    alt_text = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # AI-related fields for enhanced data
    ai_risk_assessment = models.JSONField(default=default_json_field, null=True, blank=True, help_text='AI-generated risk assessment for the operation')
    ai_completion_prediction = models.JSONField(default=default_json_field, null=True, blank=True, help_text='AI-generated prediction for operation completion')
    ai_code_adopted = models.BooleanField(null=True, blank=True, help_text='Indicates if AI-generated source code was adopted/used')
    user_modification_details = models.JSONField(default=default_json_field, null=True, blank=True, help_text='Details of user modifications to AI-generated source code or configurations')

    query_terms = models.JSONField(
        null=True,
        blank=True,
        help_text="Query terms used for AI processing",
        default=default_json_field
    )
    inputs = models.JSONField(
        null=True,
        blank=True,
        help_text="Inputs used for AI processing",
        default=default_json_field
    )
    search_keys = models.JSONField(
        null=True,
        blank=True,
        help_text="Search keys used for AI processing",
        default=default_json_field
    )
    search_results = models.JSONField(
        null=True,
        blank=True,
        help_text="Search results from AI processing",
        default=default_json_field
    )
    # New AI-related Agents and models fields
    ai_model_editable_field_1 = models.CharField(null=True, blank=True, max_length=255)
    ai_model_editable_field_2 = models.JSONField(null=True, blank=True, default=default_json_field)
    ai_model_editable_field_3 = models.JSONField(null=True, blank=True, default=default_json_field)
    ai_model_editable_field_4 = models.JSONField(null=True, blank=True, default=default_json_field)
    ai_model_editable_field_5 = models.CharField(null=True, blank=True, max_length=255)
    ai_model_editable_field_6 = models.CharField(null=True, blank=True, max_length=255)

    # Reserved fields for future use
    reserved_field_1 = models.TextField(blank=True, null=True)
    reserved_field_2 = models.TextField(blank=True, null=True)
    reserved_field_boolean = models.BooleanField(default=False)
    reserved_field_json_1 = models.JSONField(default=default_json_field, null=True, blank=True)
    reserved_field_json_2 = models.JSONField(default=default_json_field, null=True, blank=True)

    class Meta:
        ordering = ['order']
        db_table = 'marketplace_productimage'
        verbose_name = "Marketplace Product Image"
        verbose_name_plural = "Marketplace Product Images"

class AIProductDescription(models.Model):
    """AI-generated product descriptions with versioning"""
    GENERATION_STATUS = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(MarketplaceProduct, on_delete=models.CASCADE, related_name='ai_descriptions')
    version = models.PositiveIntegerField(default=1)
    
    # Generated content
    title = models.CharField(max_length=300)
    short_description = models.TextField(max_length=500)
    long_description = models.TextField()
    key_features = models.JSONField(default=list)
    sustainability_highlights = models.TextField()
    
    # SEO content
    meta_title = models.CharField(max_length=60)
    meta_description = models.CharField(max_length=160)
    focus_keywords = models.JSONField(default=list)
    
    # Generation metadata
    ai_model_used = models.CharField(max_length=50, default='gpt-4')
    prompt_template = models.TextField()
    generation_status = models.CharField(max_length=20, choices=GENERATION_STATUS, default='pending')
    quality_score = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(1.0)], null=True, blank=True)
    
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # AI-related fields for enhanced data
    ai_risk_assessment = models.JSONField(default=default_json_field, null=True, blank=True, help_text='AI-generated risk assessment for the operation')
    ai_completion_prediction = models.JSONField(default=default_json_field, null=True, blank=True, help_text='AI-generated prediction for operation completion')
    ai_code_adopted = models.BooleanField(null=True, blank=True, help_text='Indicates if AI-generated source code was adopted/used')
    user_modification_details = models.JSONField(default=default_json_field, null=True, blank=True, help_text='Details of user modifications to AI-generated source code or configurations')

    query_terms = models.JSONField(
        null=True,
        blank=True,
        help_text="Query terms used for AI processing",
        default=default_json_field
    )
    inputs = models.JSONField(
        null=True,
        blank=True,
        help_text="Inputs used for AI processing",
        default=default_json_field
    )
    search_keys = models.JSONField(
        null=True,
        blank=True,
        help_text="Search keys used for AI processing",
        default=default_json_field
    )
    search_results = models.JSONField(
        null=True,
        blank=True,
        help_text="Search results from AI processing",
        default=default_json_field
    )
    # New AI-related Agents and models fields
    ai_model_editable_field_1 = models.CharField(null=True, blank=True, max_length=255)
    ai_model_editable_field_2 = models.JSONField(null=True, blank=True, default=default_json_field)
    ai_model_editable_field_3 = models.JSONField(null=True, blank=True, default=default_json_field)
    ai_model_editable_field_4 = models.JSONField(null=True, blank=True, default=default_json_field)
    ai_model_editable_field_5 = models.CharField(null=True, blank=True, max_length=255)
    ai_model_editable_field_6 = models.CharField(null=True, blank=True, max_length=255)

    class Meta:
        unique_together = ['product', 'version']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.product.name} - v{self.version}"

class Keyword(models.Model):
    """SEO keywords for products and categories"""
    KEYWORD_TYPES = [
        ('primary', 'Primary'),
        ('secondary', 'Secondary'),
        ('long_tail', 'Long Tail'),
        ('brand', 'Brand'),
        ('competitor', 'Competitor'),
    ]
    
    keyword = models.CharField(max_length=200, unique=True)
    keyword_type = models.CharField(max_length=20, choices=KEYWORD_TYPES)
    search_volume = models.IntegerField(default=0)
    competition_score = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(1.0)], default=0.5)
    trend_score = models.FloatField(validators=[MinValueValidator(-1.0), MaxValueValidator(1.0)], default=0.0)
    category = models.CharField(max_length=50, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Reserved fields for future use
    reserved_field_1 = models.TextField(blank=True, null=True)
    reserved_field_2 = models.TextField(blank=True, null=True)
    reserved_field_boolean = models.BooleanField(default=False)
    reserved_field_json_1 = models.JSONField(default=default_json_field, null=True, blank=True)
    reserved_field_json_2 = models.JSONField(default=default_json_field, null=True, blank=True)
    
    def __str__(self):
        return self.keyword

class ProductKeyword(models.Model):
    """Many-to-many relationship between products and keywords"""
    product = models.ForeignKey(MarketplaceProduct, on_delete=models.CASCADE)
    keyword = models.ForeignKey(Keyword, on_delete=models.CASCADE)
    relevance_score = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(1.0)])
    current_ranking = models.IntegerField(null=True, blank=True)
    target_ranking = models.IntegerField(default=10)
    
    class Meta:
        unique_together = ['product', 'keyword']

class PaymentLink(models.Model):
    """Model to manage unique payment links generated for products or custom amounts."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payment_links')
    product = models.ForeignKey(MarketplaceProduct, on_delete=models.SET_NULL, null=True, blank=True, help_text="Associated product (optional)")
    amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="Custom amount if not linked to a product")
    currency = models.CharField(max_length=3, default='USD')
    link_code = models.CharField(max_length=50, unique=True, help_text="Unique code for the payment link")
    description = models.TextField(blank=True, help_text="Description for the payment link")
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Reserved fields for future use
    reserved_field_1 = models.TextField(blank=True, null=True)
    reserved_field_2 = models.TextField(blank=True, null=True)
    reserved_field_boolean = models.BooleanField(default=False)
    reserved_field_json_1 = models.JSONField(default=default_json_field, null=True, blank=True)
    reserved_field_json_2 = models.JSONField(default=default_json_field, null=True, blank=True)

    def __str__(self):
        return f"Payment Link: {self.link_code} for {self.product.name if self.product else self.amount}"

class SEOAudit(models.Model):
    """SEO audit results for products or brands"""
    AUDIT_TYPES = [
        ('product', 'Product'),
        ('brand', 'Brand'),
        ('category', 'Category'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name='seo_audits')
    product = models.ForeignKey(MarketplaceProduct, on_delete=models.CASCADE, related_name='seo_audits', null=True, blank=True)
    audit_type = models.CharField(max_length=20, choices=AUDIT_TYPES)
    
    # Audit scores
    overall_score = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    content_score = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    technical_score = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    keyword_score = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    
    # Audit results
    recommendations = models.JSONField(default=list)
    issues_found = models.JSONField(default=list)
    opportunities = models.JSONField(default=list)
    
    # Analytics data
    organic_traffic = models.IntegerField(default=0)
    click_through_rate = models.FloatField(default=0.0)
    bounce_rate = models.FloatField(default=0.0)
    conversion_rate = models.FloatField(default=0.0)
    
    audit_date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"SEO Audit - {self.brand.name} ({self.audit_date.date()})"

class BrandSettings(models.Model):
    """Model to store brand-specific UI and payment configurations."""
    brand = models.OneToOneField(Brand, on_delete=models.CASCADE, related_name='settings')
    
    # Theme Configuration
    primary_color = models.CharField(max_length=7, default='#3B82F6') # Hex color
    secondary_color = models.CharField(max_length=7, default='#10B981') # Hex color
    background_color = models.CharField(max_length=7, default='#FFFFFF') # Hex color
    text_color = models.CharField(max_length=7, default='#1F2937') # Hex color
    font_family = models.CharField(max_length=100, blank=True, help_text="CSS font-family value")

    # Branding Configuration
    app_name = models.CharField(max_length=100, default='xPayment')
    logo_url = models.URLField(blank=True, null=True)
    favicon_url = models.URLField(blank=True, null=True)

    # Payment Configuration
    supported_currencies = models.JSONField(default=list, help_text="List of supported currency codes (e.g., ['USD', 'EUR'])")
    payment_methods = models.JSONField(default=list, help_text="List of supported payment methods (e.g., ['Credit Card', 'PayPal'])")
    transaction_fees = models.FloatField(default=2.9, help_text="Default transaction fee percentage")
    minimum_amount = models.FloatField(default=1.0, help_text="Minimum transaction amount")

    # Integration Settings (for connecting to external services)
    shopify_api_key = models.CharField(max_length=255, blank=True, null=True)
    shopify_api_secret = models.CharField(max_length=255, blank=True, null=True)
    gmail_api_key = models.CharField(max_length=255, blank=True, null=True)
    # ... add other integration fields as needed

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Reserved fields for future use
    reserved_field_1 = models.TextField(blank=True, null=True)
    reserved_field_2 = models.TextField(blank=True, null=True)
    reserved_field_boolean = models.BooleanField(default=False)
    reserved_field_json_1 = models.JSONField(default=default_json_field, null=True, blank=True)
    reserved_field_json_2 = models.JSONField(default=default_json_field, null=True, blank=True)

    def __str__(self):
        return f"Settings for {self.brand.name}"

class GoogleAnalyticsIntegration(models.Model):
    """Google Analytics integration settings"""
    brand = models.OneToOneField(Brand, on_delete=models.CASCADE, related_name='analytics_integration')
    property_id = models.CharField(max_length=50)
    view_id = models.CharField(max_length=50, blank=True)
    access_token = models.TextField()
    refresh_token = models.TextField()
    is_active = models.BooleanField(default=True)
    last_sync = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"GA Integration - {self.brand.name}"

class ContentGeneration(models.Model):
    """Track AI content generation requests and usage"""
    CONTENT_TYPES = [
        ('product_description', 'Product Description'),
        ('meta_tags', 'Meta Tags'),
        ('blog_post', 'Blog Post'),
        ('social_media', 'Social Media'),
        ('email_marketing', 'Email Marketing'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='content_generations')
    product = models.ForeignKey(MarketplaceProduct, on_delete=models.CASCADE, related_name='content_generations', null=True, blank=True)
    content_type = models.CharField(max_length=30, choices=CONTENT_TYPES)
    
    # Request details
    prompt_used = models.TextField()
    input_data = models.JSONField(default=dict)
    
    # Generation results
    generated_content = models.TextField()
    tokens_used = models.IntegerField(default=0)
    generation_time = models.FloatField(help_text="Time in seconds")
    model_used = models.CharField(max_length=50)
    
    # Quality metrics
    readability_score = models.FloatField(null=True, blank=True)
    seo_score = models.FloatField(null=True, blank=True)
    authenticity_score = models.FloatField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Reserved fields for future use
    reserved_field_1 = models.TextField(blank=True, null=True)
    reserved_field_2 = models.TextField(blank=True, null=True)
    reserved_field_boolean = models.BooleanField(default=False)
    reserved_field_json_1 = models.JSONField(default=default_json_field, null=True, blank=True)
    reserved_field_json_2 = models.JSONField(default=default_json_field, null=True, blank=True)
    
    def __str__(self):
        return f"{self.content_type} - {self.user.username}"

class UserActivity(models.Model):
    """Track user activities for analytics"""
    ACTIVITY_TYPES = [
        ('login', 'Login'),
        ('product_created', 'Product Created'),
        ('content_generated', 'Content Generated'),
        ('seo_audit', 'SEO Audit'),
        ('keyword_research', 'Keyword Research'),
        ('payment_made', 'Payment Made'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=30, choices=ACTIVITY_TYPES)
    description = models.CharField(max_length=200)
    metadata = models.JSONField(default=dict)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.activity_type}"

class PaidCustomer(models.Model):
    """Customers who have made payments for a specific tenant/brand."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='paid_customers')
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name='paid_customers', help_text="The brand (tenant) this customer paid for.")
    payment_gateway = models.CharField(max_length=50, help_text="e.g., Stripe, PayPal, Adyen, Wise, etc.")
    transaction_id = models.CharField(max_length=255, unique=True, null=True, blank=True, help_text="Transaction ID from the payment gateway")
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, help_text="Amount paid in the transaction.")
    currency = models.CharField(max_length=10, help_text="Currency of the payment (e.g., USD, EUR).")
    payment_date = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField(default=default_json_field, null=True, blank=True, help_text="Additional payment-related metadata")

    # Reserved fields for future use
    reserved_field_1 = models.TextField(blank=True, null=True)
    reserved_field_2 = models.TextField(blank=True, null=True)
    reserved_field_boolean = models.BooleanField(default=False)
    reserved_field_json_1 = models.JSONField(default=default_json_field, null=True, blank=True)
    reserved_field_json_2 = models.JSONField(default=default_json_field, null=True, blank=True)

    class Meta:
        unique_together = ['user', 'brand', 'transaction_id']
        verbose_name = "Paid Customer"
        verbose_name_plural = "Paid Customers"
        ordering = ['-payment_date']

    def __str__(self):
        return f"Paid Customer {self.user.username} for {self.brand.name} ({self.amount_paid} {self.currency})"

class SiteAuditCrawl(models.Model):
    """Detailed site audit crawl results"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name='site_crawls')
    seo_audit = models.OneToOneField(SEOAudit, on_delete=models.CASCADE, related_name='crawl_data', null=True, blank=True)
    
    # Crawl configuration
    base_url = models.URLField()
    max_pages = models.IntegerField(default=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Crawl results summary
    pages_crawled = models.IntegerField(default=0)
    pages_found = models.IntegerField(default=0)
    crawl_duration = models.FloatField(default=0.0, help_text="Duration in seconds")
    
    # Site health metrics
    ssl_status = models.BooleanField(default=False)
    crawlability = models.BooleanField(default=False)
    site_health_score = models.IntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    
    # Performance metrics
    average_load_time = models.FloatField(default=0.0, help_text="Average page load time in ms")
    max_load_time = models.FloatField(default=0.0, help_text="Maximum page load time in ms")
    slow_pages_count = models.IntegerField(default=0)
    
    # Issue counts
    critical_issues = models.IntegerField(default=0)
    warning_issues = models.IntegerField(default=0)
    
    # Error details
    error_log = models.JSONField(default=list, help_text="List of errors encountered during crawl")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Site Crawl - {self.brand.name} ({self.status})"

class CrawledPage(models.Model):
    """Individual page data from site audit crawl"""
    crawl = models.ForeignKey(SiteAuditCrawl, on_delete=models.CASCADE, related_name='pages')
    
    # Page basics
    url = models.URLField()
    status_code = models.IntegerField()
    load_time = models.FloatField(help_text="Page load time in milliseconds")
    page_size = models.IntegerField(default=0, help_text="Page size in bytes")
    
    # SEO elements
    title = models.CharField(max_length=500, blank=True)
    meta_description = models.TextField(blank=True)
    h1_text = models.CharField(max_length=500, blank=True)
    h2_count = models.IntegerField(default=0)
    image_count = models.IntegerField(default=0)
    internal_links = models.IntegerField(default=0)
    external_links = models.IntegerField(default=0)
    
    # SEO status
    indexable = models.BooleanField(default=True)
    has_title = models.BooleanField(default=False)
    has_meta_description = models.BooleanField(default=False)
    has_h1 = models.BooleanField(default=False)
    title_length = models.IntegerField(default=0)
    meta_description_length = models.IntegerField(default=0)
    
    # Content analysis
    word_count = models.IntegerField(default=0)
    readability_score = models.FloatField(null=True, blank=True)
    
    # Technical details
    content_type = models.CharField(max_length=100, blank=True)
    canonical_url = models.URLField(blank=True)
    robots_meta = models.CharField(max_length=200, blank=True)
    
    # Page depth in site structure
    page_depth = models.IntegerField(default=1)
    
    # Issues found on this page
    issues = models.JSONField(default=list, help_text="List of issues found on this page")
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Reserved fields for future use
    reserved_field_1 = models.TextField(blank=True, null=True)
    reserved_field_2 = models.TextField(blank=True, null=True)
    reserved_field_boolean = models.BooleanField(default=False)
    reserved_field_json_1 = models.JSONField(default=default_json_field, null=True, blank=True)
    reserved_field_json_2 = models.JSONField(default=default_json_field, null=True, blank=True)
    
    class Meta:
        unique_together = ['crawl', 'url']
    
    def __str__(self):
        return f"{self.url} ({self.status_code})"

class TenantSubuser(models.Model):
    """Tenant subuser model for managing tenant subusers (to avoid confusion with User model)"""
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True, blank=True, null=True)
    phone_number = models.CharField(max_length=50, blank=True, null=True)
    active = models.BooleanField(default=True)
    total_leads = models.IntegerField(default=0)
    total_calls = models.IntegerField(default=0)
    total_meetings_booked = models.IntegerField(default=0)
    total_deals_closed = models.IntegerField(default=0)
    total_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    notes = models.TextField(blank=True, default='')
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2, default=10.00)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Reserved fields for future use
    reserved_field_1 = models.TextField(blank=True, null=True)
    reserved_field_2 = models.TextField(blank=True, null=True)
    reserved_field_boolean = models.BooleanField(default=False)
    reserved_field_json_1 = models.JSONField(default=default_json_field, null=True, blank=True)
    reserved_field_json_2 = models.JSONField(default=default_json_field, null=True, blank=True)
    
    class Meta:
        db_table = 'sales_representatives'  # Keep table name for backward compatibility
        indexes = [
            models.Index(fields=['active'], name='idx_sales_rep_active'),
            models.Index(fields=['name'], name='idx_sales_rep_name'),
            models.Index(fields=['email'], name='idx_sales_rep_email'),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.email})"

class Lead(models.Model):
    """Lead/Contact model for managing business leads"""
    LEAD_QUALITY_CHOICES = [
        ('new', 'New'),
        ('hot', 'Hot'),
        ('warm', 'Warm'),
        ('cold', 'Cold'),
        ('bad', 'Bad'),
    ]
    
    MEETING_BOOKED_CHOICES = [
        ('', 'Not Booked'),
        ('YES', 'Yes'),
        ('NO', 'No'),
        ('Canceled', 'Canceled'),
        ('Rescheduled', 'Rescheduled'),
    ]
    
    DEAL_CLOSED_CHOICES = [
        ('', 'Not Closed'),
        ('YES', 'Yes'),
        ('NO', 'No'),
    ]
    
    CONTACT_FOUND_CHOICES = [
        ('YES', 'Yes'),
        ('NO', 'No'),
    ]
    
    id = models.AutoField(primary_key=True)
    contact_person = models.CharField(max_length=255, blank=True, null=True)
    business_name = models.CharField(max_length=255, unique=True)
    email = models.EmailField(blank=True, null=True)
    category = models.CharField(max_length=255, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=100, blank=True, null=True)
    postal = models.CharField(max_length=20, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    phone_number = models.CharField(max_length=50, blank=True, null=True)
    website = models.TextField(blank=True, null=True)
    facebook_page = models.TextField(blank=True, null=True)
    twitter = models.TextField(blank=True, null=True)
    linkedin = models.TextField(blank=True, null=True)
    enrichment_source = models.CharField(max_length=255, blank=True, null=True)
    
    # Email tracking fields
    sent = models.BooleanField(default=False)
    clicked = models.BooleanField(default=False)
    replied = models.BooleanField(default=False)
    contact_found = models.CharField(max_length=10, choices=CONTACT_FOUND_CHOICES, blank=True, null=True)
    
    # Sales tracking fields
    called = models.CharField(max_length=10, default='', blank=True)
    follow_up = models.CharField(max_length=10, default='', blank=True)
    notes = models.TextField(blank=True, default='')
    recommendation = models.TextField(blank=True, default='')
    sales_representative = models.CharField(max_length=255, default='', blank=True)
    sales_rep = models.ForeignKey(TenantSubuser, on_delete=models.SET_NULL, null=True, blank=True, related_name='leads')
    date_generated = models.DateTimeField(auto_now_add=True)
    industry = models.CharField(max_length=255, blank=True, null=True)
    lead_respond = models.CharField(max_length=10, default='', blank=True)
    sent_sms = models.CharField(max_length=10, default='NO', blank=True)
    lead_quality = models.CharField(max_length=20, choices=LEAD_QUALITY_CHOICES, default='new')
    
    # Meeting and deal fields
    meeting_booked = models.CharField(max_length=20, choices=MEETING_BOOKED_CHOICES, default='', blank=True)
    meeting_date = models.DateTimeField(blank=True, null=True)
    deal_closed = models.CharField(max_length=20, choices=DEAL_CLOSED_CHOICES, default='', blank=True)
    deal_value = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Reserved fields for future use
    reserved_field_1 = models.TextField(blank=True, null=True)
    reserved_field_2 = models.TextField(blank=True, null=True)
    reserved_field_boolean = models.BooleanField(default=False)
    reserved_field_json_1 = models.JSONField(default=default_json_field, null=True, blank=True)
    reserved_field_json_2 = models.JSONField(default=default_json_field, null=True, blank=True)
    
    class Meta:
        db_table = 'leads'
        indexes = [
            models.Index(fields=['email'], name='idx_email_not_found', condition=models.Q(email__isnull=True) | models.Q(email='') | models.Q(email='not found')),
            models.Index(fields=['contact_found'], name='idx_contact_found'),
            models.Index(fields=['business_name'], name='idx_business_name'),
            models.Index(fields=['date_generated'], name='idx_date_generated'),
            models.Index(fields=['sales_rep'], name='idx_sales_rep_id'),
            models.Index(fields=['sales_representative'], name='idx_sales_representative'),
            models.Index(fields=['follow_up'], name='idx_follow_up', condition=models.Q(follow_up='YES')),
            models.Index(fields=['lead_quality'], name='idx_lead_quality'),
            models.Index(fields=['meeting_date'], name='idx_meeting_date', condition=models.Q(meeting_date__isnull=False)),
            models.Index(fields=['deal_value'], name='idx_deal_value', condition=models.Q(deal_value__isnull=False)),
        ]
        constraints = [
            models.UniqueConstraint(fields=['email'], condition=models.Q(email__isnull=False) & ~models.Q(email='') & ~models.Q(email='not found'), name='unique_email_when_valid'),
        ]
    
    def __str__(self):
        return f"{self.business_name} - {self.email or 'No Email'}"

class Campaign(models.Model):
    """Email campaign model for tracking email marketing campaigns"""
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.AutoField(primary_key=True)
    campaign_name = models.CharField(max_length=255)
    campaign_industry = models.CharField(max_length=100, blank=True, null=True)
    sales_rep = models.ForeignKey(TenantSubuser, on_delete=models.SET_NULL, null=True, blank=True, related_name='campaigns')
    sales_representative = models.CharField(max_length=255, default='', blank=True)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='active')
    
    # Campaign metrics
    total_recipients = models.IntegerField(default=0)
    emails_sent = models.IntegerField(default=0)
    emails_failed = models.IntegerField(default=0)
    emails_clicked = models.IntegerField(default=0)
    emails_replied = models.IntegerField(default=0)
    
    # Campaign content
    template_path = models.CharField(max_length=500, blank=True, null=True)
    subject_line = models.TextField(blank=True, null=True)
    message_body = models.TextField(blank=True, null=True)
    provider = models.CharField(max_length=100, blank=True, null=True)
    origin = models.CharField(max_length=50, default='unknown', blank=True)
    
    # Campaign filters
    filter_city = models.CharField(max_length=100, blank=True, null=True)
    filter_state = models.CharField(max_length=100, blank=True, null=True)
    filter_lead_quality = models.CharField(max_length=20, blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    started_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    notes = models.TextField(blank=True, default='')
    
    # Reserved fields for future use
    reserved_field_1 = models.TextField(blank=True, null=True)
    reserved_field_2 = models.TextField(blank=True, null=True)
    reserved_field_boolean = models.BooleanField(default=False)
    reserved_field_json_1 = models.JSONField(default=default_json_field, null=True, blank=True)
    reserved_field_json_2 = models.JSONField(default=default_json_field, null=True, blank=True)
    
    class Meta:
        db_table = 'campaign'
        unique_together = [['campaign_name', 'created_at']]
        indexes = [
            models.Index(fields=['campaign_name'], name='idx_campaign_name'),
            models.Index(fields=['status'], name='idx_campaign_status'),
            models.Index(fields=['created_at'], name='idx_campaign_created_at'),
        ]
    
    def __str__(self):
        return f"{self.campaign_name} ({self.status})"

class EmailProviderReport(models.Model):
    """
    Per-recipient email delivery report for a campaign.

    Table owned by the FastAPI client
    (vxcloud_fastapiclient/app/orm/marketplace.py::EmailProviderReport),
    so managed = False — Django reads/edits it but never creates or alters it.
    """
    id = models.AutoField(primary_key=True)
    campaign = models.ForeignKey(
        Campaign,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='campaign_id',
        related_name='email_provider_reports',
    )
    provider = models.CharField(max_length=100, blank=True, null=True)
    recipient_email = models.EmailField(max_length=254, blank=True, null=True)
    status = models.CharField(max_length=50, default='pending', blank=True, null=True)

    sent_at = models.DateTimeField(blank=True, null=True)
    delivered_at = models.DateTimeField(blank=True, null=True)
    opened_at = models.DateTimeField(blank=True, null=True)
    clicked_at = models.DateTimeField(blank=True, null=True)
    bounced_at = models.DateTimeField(blank=True, null=True)

    error_message = models.TextField(blank=True, null=True)
    smtp_response = models.TextField(blank=True, null=True)
    metadata = models.JSONField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Reserved fields for future use
    reserved_field_1 = models.TextField(blank=True, null=True)
    reserved_field_2 = models.TextField(blank=True, null=True)
    reserved_field_boolean = models.BooleanField(default=False)
    reserved_field_json_1 = models.JSONField(default=default_json_field, null=True, blank=True)
    reserved_field_json_2 = models.JSONField(default=default_json_field, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'email_provider_report'
        verbose_name = 'Email Provider Report'
        verbose_name_plural = 'Email Provider Reports'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.recipient_email} - {self.status} ({self.provider})"


class NewsletterSubscriber(models.Model):
    """
    Newsletter subscriber list.

    Table owned by the FastAPI client
    (vxcloud_fastapiclient/app/orm/marketplace.py::NewsletterSubscriber),
    so managed = False.
    """
    id = models.AutoField(primary_key=True)
    email = models.EmailField(max_length=254, unique=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    subscribed = models.BooleanField(default=True)
    subscription_source = models.CharField(
        max_length=100, default='manual', blank=True, null=True,
    )
    subscribed_at = models.DateTimeField(blank=True, null=True)
    unsubscribed_at = models.DateTimeField(blank=True, null=True)
    token = models.CharField(max_length=100, unique=True, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Reserved fields for future use
    reserved_field_1 = models.TextField(blank=True, null=True)
    reserved_field_2 = models.TextField(blank=True, null=True)
    reserved_field_boolean = models.BooleanField(default=False)
    reserved_field_json_1 = models.JSONField(default=default_json_field, null=True, blank=True)
    reserved_field_json_2 = models.JSONField(default=default_json_field, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'newsletter_subscribers'
        verbose_name = 'Newsletter Subscriber'
        verbose_name_plural = 'Newsletter Subscribers'
        ordering = ['-subscribed_at']

    def __str__(self):
        state = 'subscribed' if self.subscribed else 'unsubscribed'
        return f"{self.email} ({state})"


class SalesFollowUp(models.Model):
    """Sales follow-up tracking model"""
    id = models.AutoField(primary_key=True)
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name='follow_ups')
    lead_email = models.EmailField(blank=True, null=True)
    business_name = models.CharField(max_length=255, blank=True, null=True)
    sales_rep = models.ForeignKey(TenantSubuser, on_delete=models.SET_NULL, null=True, blank=True, related_name='follow_ups')
    sales_rep_name = models.CharField(max_length=255, blank=True, null=True)
    follow_up_history = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Reserved fields for future use
    reserved_field_1 = models.TextField(blank=True, null=True)
    reserved_field_2 = models.TextField(blank=True, null=True)
    reserved_field_boolean = models.BooleanField(default=False)
    reserved_field_json_1 = models.JSONField(default=default_json_field, null=True, blank=True)
    reserved_field_json_2 = models.JSONField(default=default_json_field, null=True, blank=True)
    
    class Meta:
        db_table = 'sales_follow_up'
        indexes = [
            models.Index(fields=['lead'], name='idx_follow_up_lead_id'),
            models.Index(fields=['lead_email'], name='idx_follow_up_lead_email'),
            models.Index(fields=['sales_rep'], name='idx_follow_up_sales_rep_id'),
            models.Index(fields=['business_name'], name='idx_follow_up_business_name'),
            models.Index(fields=['created_at'], name='idx_follow_up_created_at'),
        ]
    
    def __str__(self):
        return f"Follow-up for {self.business_name or self.lead.business_name}"