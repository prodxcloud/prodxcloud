# Generated for the 2026-05 pricing change: add Free (Self-Hosted) tier,
# reduce Developer/Pro/Business prices, reduce node prices.
#
# `subscription_plans` is managed=False (owned by va_fastapiclient seed
# scripts). This migration is a data-only RunPython that:
#   - skips silently if the table does not exist (fresh Django-only dev DB)
#   - otherwise mirrors the same UPSERT/UPDATE statements run by
#     va_fastapiclient/scripts/database/migrate_pricing_2026_05_free_tier.py
#
# Keep this in sync with that script and with create_subscription_tables.py /
# create_node_pricing_plans.py if you change pricing again.

import json

from django.db import migrations


SUBSCRIPTION_PLAN_UPDATES = [
    {
        "plan_slug": "free",
        "plan_name": "Free Plan",
        "plan_type": "Free",
        "description": "Self-Hosted — run vxcloud on your own computer or instances. Bring your own infra, no card required.",
        "price_monthly": "0.00",
        "price_yearly": "0.00",
        "max_users": 1,
        "max_nodes": 0,
        "features": [
            "Self-Hosted",
            "Bring your own computer or cloud instances",
            "1 Seat",
            "GitHub + GitLab integration",
            "SSH access",
            "1 environment",
        ],
        "feature_set": (
            "Self-Hosted • Bring your own computer or cloud instances • 1 Seat "
            "• GitHub + GitLab integration • SSH access • 1 environment"
        ),
    },
    {
        "plan_slug": "developer",
        "plan_name": "Developer Plan",
        "plan_type": "Developer",
        "description": "For individual developers getting started with prodxcloud.",
        "price_monthly": "15.00",
        "price_yearly": "150.00",
        "max_users": 1,
        "max_nodes": 1,
        "features": [
            "1 Seat",
            "1 Node included",
            "Code-server IDE",
            "GitHub + GitLab integration",
            "SSH access",
            "vxcloud API",
            "Basic backups",
            "1 environment",
        ],
        "feature_set": (
            "1 Seat • 1 Node included • Code-server IDE "
            "• GitHub + GitLab integration • SSH access • vxcloud API "
            "• Basic backups • 1 environment"
        ),
    },
    {
        "plan_slug": "pro",
        "plan_name": "Pro Plan",
        "plan_type": "Pro",
        "description": "Most popular — workflows, scheduler, backups and CI workers for small teams.",
        "price_monthly": "29.00",
        "price_yearly": "290.00",
        "max_users": 3,
        "max_nodes": 2,
        "features": [
            "Everything in Developer",
            "3 Seats",
            "2 Nodes included",
            "Workflows & scheduler",
            "CI workers",
            "Daily backups",
            "Multi-cloud blueprints",
            "Terraform IaC",
            "GitOps",
            "3 environments",
            "Priority support",
        ],
        "feature_set": (
            "Everything in Developer • 3 Seats • 2 Nodes included "
            "• Workflows & scheduler • CI workers • Daily backups • Multi-cloud blueprints "
            "• Terraform IaC • GitOps • 3 environments • Priority support"
        ),
    },
    {
        "plan_slug": "business",
        "plan_name": "Business Plan",
        "plan_type": "Business",
        "description": "Enterprise-grade controls, compliance and SLA for scaling organizations.",
        "price_monthly": "70.00",
        "price_yearly": "700.00",
        "max_users": 10,
        "max_nodes": 4,
        "features": [
            "Everything in Pro",
            "10 Seats",
            "4 Nodes included",
            "Advanced workflows & scheduler",
            "Dedicated CI workers",
            "Continuous backups",
            "SSO / SAML",
            "SOC 2 audit logs",
            "Secrets management",
            "Slack/Teams SLA support",
            "Quarterly architecture review",
        ],
        "feature_set": (
            "Everything in Pro • 10 Seats • 4 Nodes included "
            "• Advanced workflows & scheduler • Dedicated CI workers • Continuous backups "
            "• SSO / SAML • SOC 2 audit logs • Secrets management • Slack/Teams SLA support "
            "• Quarterly architecture review"
        ),
    },
    {
        # plan_slug stays 'custom' so existing FK refs are preserved;
        # plan_name + plan_type renamed to Enterprise.
        "plan_slug": "custom",
        "plan_name": "Enterprise Plan",
        "plan_type": "Enterprise",
        "description": "Tailored deployment with dedicated infra, white-label and bulk node discounts. Contact us for pricing.",
        "price_monthly": "0.00",
        "price_yearly": "0.00",
        "max_users": 9999,
        "max_nodes": 9999,
        "features": [
            "Everything in Business",
            "Unlimited Seats",
            "Unlimited Nodes",
            "Custom VxThinking Fine Tuning",
            "White-label",
            "On-prem / air-gapped",
            "Dedicated infrastructure",
            "99.99% SLA",
            "Bulk node discounts",
        ],
        "feature_set": (
            "Everything in Business • Unlimited Seats • Unlimited Nodes "
            "• Custom VxThinking Fine Tuning • White-label • On-prem / air-gapped "
            "• Dedicated infrastructure • 99.99% SLA • Bulk node discounts"
        ),
    },
]


NODE_PLAN_UPDATES = [
    {"plan_slug": "node_nano",     "price_monthly": "6.00",  "price_yearly": "60.00"},
    {"plan_slug": "node_micro",    "price_monthly": "16.00", "price_yearly": "160.00"},
    {"plan_slug": "node_standard", "price_monthly": "29.00", "price_yearly": "290.00"},
    {"plan_slug": "node_pro",      "price_monthly": "49.00", "price_yearly": "490.00"},
    {"plan_slug": "node_power",    "price_monthly": "79.00", "price_yearly": "790.00"},
]


UPSERT_SQL = """
INSERT INTO subscription_plans
    (plan_name, plan_slug, plan_type, description,
     price_monthly, price_yearly, features, feature_set,
     max_users, max_nodes, trial_days, is_active, created_at, updated_at)
VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb, %s, %s, %s, 0, TRUE, NOW(), NOW())
ON CONFLICT (plan_slug) DO UPDATE SET
    plan_name     = EXCLUDED.plan_name,
    plan_type     = EXCLUDED.plan_type,
    description   = EXCLUDED.description,
    price_monthly = EXCLUDED.price_monthly,
    price_yearly  = EXCLUDED.price_yearly,
    features      = EXCLUDED.features,
    feature_set   = EXCLUDED.feature_set,
    max_users     = EXCLUDED.max_users,
    max_nodes     = EXCLUDED.max_nodes,
    is_active     = TRUE,
    updated_at    = NOW();
"""

UPDATE_NODE_SQL = """
UPDATE subscription_plans
SET price_monthly = %s,
    price_yearly  = %s,
    updated_at    = NOW()
WHERE plan_slug = %s AND plan_type = 'Node';
"""


def _table_exists(cursor, name: str) -> bool:
    cursor.execute(
        "SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = %s)",
        [name],
    )
    return bool(cursor.fetchone()[0])


def apply_pricing(apps, schema_editor):
    with schema_editor.connection.cursor() as cursor:
        if not _table_exists(cursor, "subscription_plans"):
            # Unmanaged table not seeded yet (e.g. fresh Django-only dev DB).
            # The va_fastapiclient seed scripts create + populate it directly.
            return

        for plan in SUBSCRIPTION_PLAN_UPDATES:
            cursor.execute(
                UPSERT_SQL,
                [
                    plan["plan_name"],
                    plan["plan_slug"],
                    plan["plan_type"],
                    plan["description"],
                    plan["price_monthly"],
                    plan["price_yearly"],
                    json.dumps(plan["features"]),
                    plan["feature_set"],
                    plan["max_users"],
                    plan["max_nodes"],
                ],
            )

        for node in NODE_PLAN_UPDATES:
            cursor.execute(
                UPDATE_NODE_SQL,
                [node["price_monthly"], node["price_yearly"], node["plan_slug"]],
            )


def revert_pricing(apps, schema_editor):
    # No safe reverse: we don't know what the prior prices were per-row.
    # Reverse is a no-op; if you need to roll back, restore from backup
    # or re-run create_subscription_tables.py with the prior seed values.
    return


class Migration(migrations.Migration):

    dependencies = [
        ("subscriptions", "0005_advancedsubscriptionplan_subscriptioninvoice_and_more"),
    ]

    operations = [
        migrations.RunPython(apply_pricing, revert_pricing),
    ]
