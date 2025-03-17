
import stripe
import os
from dotenv import load_dotenv

load_dotenv()

stripe.api_key = os.environ.get('STRIPE_SECRET_KEY')

# List the first 3 products
products = stripe.Product.list(limit=3)

# Loop through products and display their features
for product in products['data']:
    print(f"Product ID: {product['id']}")
    print(f"Name: {product['name']}")
    print(f"Description: {product.get('description', 'No description')}")
    print(f"Active: {product['active']}")
    print(f"Created at: {product['created']}")
    print(f"Updated at: {product['updated']}")
    print(f"Metadata: {product.get('metadata', {})}")
    print(f"Images: {product.get('images', [])}")
    print(f"Shippable: {product.get('shippable', 'N/A')}")
    print(f"Statement Descriptor: {product.get('statement_descriptor', 'N/A')}")
    print(f"Unit Label: {product.get('unit_label', 'N/A')}")
    print("=" * 40)
