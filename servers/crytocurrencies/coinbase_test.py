import os
from dotenv import load_dotenv
from cdp_sdk import CDPSession
from cdp_sdk.scopes import MarketData

load_dotenv()

# Configuration
project_id = "8ee2f5bd-29bd-47ef-8d56-f681ddad5e56"
api_key_name = "organizations/4de05712-9771-4271-b31c-839ace0f3fa6/apiKeys/17fb4890-21c3-4ac0-ba5c-b2fa8a2fd3ce"
secret = """-----BEGIN EC PRIVATE KEY-----
MHcCAQEEIM9AtezKnrRIxkeD6IGo8PiZOnAlb1iG37b+q+VTkmr8oAoGCCqGSM49
AwEHoUQDQgAEiG+vCXgG58eEUm+h/P4iA3b8xL0ig5L8BFEYjg5+sw/+UK3MAuhn
hOXFZeQjQHB2iTuS9ehiifwA2u7KiY+vIw==
-----END EC PRIVATE KEY-----
"""
client_api_key = os.environ.get('COINBASE_API_KEY')

# Initialize CDP Session
session = CDPSession(
    project_id=project_id,
    api_key_name=api_key_name,
    secret_key=secret,
    client_api_key=client_api_key,
)

# Fetch market price
def get_market_price(crypto_pair="BTC-USD"):
    market_data = MarketData(session)
    price = market_data.get_price(crypto_pair)
    return price

if __name__ == "__main__":
    crypto_pair = "BTC-USD"  # Replace with the desired cryptocurrency pair (e.g., ETH-USD)
    try:
        market_price = get_market_price(crypto_pair)
        print(f"The current market price for {crypto_pair} is: {market_price['price']} {crypto_pair.split('-')[1]}")
    except Exception as e:
        print(f"Error fetching market price: {e}")
