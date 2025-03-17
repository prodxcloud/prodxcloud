import stripe
import os
from dotenv import load_dotenv

load_dotenv()

stripe.api_key = os.environ.get('STRIPE_SECRET_KEY')

# List the first 10 payment links
payment_links = stripe.PaymentLink.list(limit=10)

# Display payment link details
for link in payment_links['data']:
    print(f"Payment Link ID: {link['id']}")
    print(f"URL: {link['url']}")
    # print(f"Created: {link['created']}")
    print(f"Active: {link['active']}")
    print(f"Line Items: {link['line_items']}")
    print(f"Metadata: {link.get('metadata', {})}")
    print(f"After Completion Options: {link['after_completion']}")
    print("=" * 40)
