import stripe
import os
from dotenv import load_dotenv
import traceback  # Add for detailed errors

load_dotenv()

stripe.api_key = os.environ.get('STRIPE_SECRET_KEY')

def create_payment_link(price_id, order_id):
    try:
        # Verify price exists first
        price = stripe.Price.retrieve(price_id)
        print(f"Using price: {price.id} ({price.unit_amount/100} {price.currency.upper()})")

        # Create payment link
        payment_link = stripe.PaymentLink.create(
            line_items=[{"price": price_id, "quantity": 1}],
            after_completion={
                "type": "redirect",
                "redirect": {"url": f"https://example.com/order/{order_id}/success"}  # Use real domain
            },
            metadata={"order_id": order_id},
            idempotency_key=f"order_{order_id}_{price_id}"
        )
        
        print(f"Created PaymentLink: {payment_link}")
        return payment_link.url

    except stripe.error.StripeError as e:
        print(f"Stripe API Error: {e.error}")  # More detailed error
        print(f"HTTP Status: {e.http_status}")
        print(f"Request ID: {e.request_id}")
        return None
    except Exception as e:
        print(f"Unexpected error: {traceback.format_exc()}")  # Full traceback
        return None

# Test Execution
if __name__ == "__main__":
    # Use test price ID from your Stripe dashboard
    test_price_id = "price_1LXnD6I1Paqp8Qt31JwHSeM4"  # Replace with valid test price ID
    test_order_id = "TEST_ORDER_123"
    
    result = create_payment_link(test_price_id, test_order_id)
    print(f"\nResult: {'Success' if result else 'Failure'}")
    if result: print(f"Payment URL: {result}")