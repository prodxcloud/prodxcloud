from django.contrib import admin

from .models import (
    AIProductDescription,
    Brand,
    BrandSettings,
    ContentGeneration,
    EmailProviderReport,
    GoogleAnalyticsIntegration,
    Keyword,
    MarketplaceProduct,
    MarketplaceProductImage,
    NewsletterSubscriber,
    PaidCustomer,
    PaymentLink,
    ProductKeyword,
    SalesFollowUp,
    SEOAudit,
    UserActivity,
    # New Models
    SiteAuditCrawl, CrawledPage, TenantSubuser, Lead, Campaign
)


@admin.register(EmailProviderReport)
class EmailProviderReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient_email', 'campaign', 'provider', 'status', 'sent_at', 'delivered_at', 'opened_at', 'bounced_at')
    list_filter = ('status', 'provider', 'sent_at')
    search_fields = ('recipient_email', 'provider', 'smtp_response')
    readonly_fields = ('id', 'created_at', 'updated_at')
    date_hierarchy = 'created_at'
    fieldsets = (
        (None, {
            'fields': ('id', 'campaign', 'provider', 'recipient_email', 'status', 'metadata'),
        }),
        ('Delivery Timeline', {
            'fields': ('sent_at', 'delivered_at', 'opened_at', 'clicked_at', 'bounced_at'),
        }),
        ('Diagnostics', {
            'classes': ('collapse',),
            'fields': ('error_message', 'smtp_response', 'created_at', 'updated_at'),
        }),
        ('Reserved', {
            'classes': ('collapse',),
            'fields': (
                'reserved_field_1', 'reserved_field_2', 'reserved_field_boolean',
                'reserved_field_json_1', 'reserved_field_json_2',
            ),
        }),
    )


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ('id', 'email', 'name', 'subscribed', 'subscription_source', 'subscribed_at', 'unsubscribed_at')
    list_filter = ('subscribed', 'subscription_source', 'subscribed_at')
    search_fields = ('email', 'name', 'token')
    readonly_fields = ('id', 'created_at', 'updated_at')
    fieldsets = (
        (None, {
            'fields': ('id', 'email', 'name', 'subscribed', 'subscription_source', 'token'),
        }),
        ('Lifecycle', {
            'fields': ('subscribed_at', 'unsubscribed_at', 'created_at', 'updated_at'),
        }),
        ('Reserved', {
            'classes': ('collapse',),
            'fields': (
                'reserved_field_1', 'reserved_field_2', 'reserved_field_boolean',
                'reserved_field_json_1', 'reserved_field_json_2',
            ),
        }),
    )



@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'website', 'sustainability_focus', 'target_audience', 'created_at')
    list_filter = ('sustainability_focus', 'created_at')
    search_fields = ('name', 'website', 'description')
    readonly_fields = ('id', 'created_at', 'updated_at')


@admin.register(MarketplaceProduct)
class MarketplaceProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'brand', 'category', 'price', 'sku', 'is_active', 'created_at')
    list_filter = ('category', 'is_active', 'created_at')
    search_fields = ('name', 'sku', 'brand__name', 'description')
    readonly_fields = ('id', 'created_at', 'updated_at')


@admin.register(MarketplaceProductImage)
class MarketplaceProductImageAdmin(admin.ModelAdmin):
    list_display = ('product', 'alt_text', 'is_primary', 'order', 'is_active', 'created_at')
    list_filter = ('is_primary', 'is_active')
    search_fields = ('alt_text', 'product__name')
    readonly_fields = ('created_at',)


@admin.register(AIProductDescription)
class AIProductDescriptionAdmin(admin.ModelAdmin):
    list_display = ('product', 'version', 'title', 'ai_model_used', 'generation_status', 'quality_score', 'is_active', 'created_at')
    list_filter = ('generation_status', 'is_active', 'ai_model_used', 'created_at')
    search_fields = ('title', 'product__name', 'short_description')
    readonly_fields = ('created_at',)


@admin.register(Keyword)
class KeywordAdmin(admin.ModelAdmin):
    list_display = ('keyword', 'keyword_type', 'search_volume', 'competition_score', 'trend_score', 'category', 'created_at')
    list_filter = ('keyword_type', 'category', 'created_at')
    search_fields = ('keyword',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ProductKeyword)
class ProductKeywordAdmin(admin.ModelAdmin):
    list_display = ('product', 'keyword', 'relevance_score', 'current_ranking', 'target_ranking')
    list_filter = ('current_ranking',)
    search_fields = ('product__name', 'keyword__keyword')


@admin.register(PaymentLink)
class PaymentLinkAdmin(admin.ModelAdmin):
    list_display = ('product', 'user_id', 'amount', 'currency', 'link_code', 'is_active', 'expires_at', 'created_at')
    list_filter = ('is_active', 'currency', 'created_at')
    search_fields = ('link_code', 'description')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(SEOAudit)
class SEOAuditAdmin(admin.ModelAdmin):
    list_display = ('brand', 'audit_type', 'overall_score', 'content_score', 'technical_score', 'keyword_score', 'audit_date')
    list_filter = ('audit_type', 'audit_date')
    search_fields = ('brand__name',)
    readonly_fields = ('audit_date',)


@admin.register(BrandSettings)
class BrandSettingsAdmin(admin.ModelAdmin):
    list_display = ('brand', 'app_name', 'primary_color', 'font_family', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('brand__name', 'app_name')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(GoogleAnalyticsIntegration)
class GoogleAnalyticsIntegrationAdmin(admin.ModelAdmin):
    list_display = ('brand', 'property_id', 'view_id', 'is_active', 'last_sync', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('brand__name', 'property_id')
    readonly_fields = ('created_at',)


@admin.register(ContentGeneration)
class ContentGenerationAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'product', 'content_type', 'model_used', 'tokens_used', 'readability_score', 'seo_score', 'created_at')
    list_filter = ('content_type', 'model_used', 'created_at')
    search_fields = ('product__name', 'prompt_used')
    readonly_fields = ('created_at',)


@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'activity_type', 'description', 'ip_address', 'created_at')
    list_filter = ('activity_type', 'created_at')
    search_fields = ('description', 'ip_address')
    readonly_fields = ('created_at',)


@admin.register(PaidCustomer)
class PaidCustomerAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'brand', 'payment_gateway', 'amount_paid', 'currency', 'payment_date')
    list_filter = ('payment_gateway', 'currency', 'payment_date')
    search_fields = ('user_id', 'transaction_id', 'brand__name')


@admin.register(SalesFollowUp)
class SalesFollowUpAdmin(admin.ModelAdmin):
    list_display = ('lead', 'lead_email', 'business_name', 'sales_rep_name', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('lead_email', 'business_name', 'sales_rep_name')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(SiteAuditCrawl)
class SiteAuditCrawlAdmin(admin.ModelAdmin):
    list_display = ('brand', 'base_url', 'status', 'site_health_score', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('base_url', 'brand__name')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(CrawledPage)
class CrawledPageAdmin(admin.ModelAdmin):
    list_display = ('url', 'status_code', 'title', 'indexable', 'created_at')
    list_filter = ('status_code', 'indexable', 'created_at')
    search_fields = ('url', 'title')
    readonly_fields = ('created_at',)


@admin.register(TenantSubuser)
class TenantSubuserAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'active', 'total_revenue', 'created_at')
    list_filter = ('active', 'created_at')
    search_fields = ('name', 'email')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ('business_name', 'email', 'lead_quality', 'contact_found', 'sales_representative', 'created_at')
    list_filter = ('lead_quality', 'contact_found', 'created_at', 'deal_closed')
    search_fields = ('business_name', 'email')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ('campaign_name', 'status', 'total_recipients', 'emails_sent', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('campaign_name',)
    readonly_fields = ('created_at', 'updated_at', 'started_at', 'completed_at')
