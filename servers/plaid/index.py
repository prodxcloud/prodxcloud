import os
from dotenv import load_dotenv
from plaid import Client

load_dotenv()

# Your Plaid API credentials
PLAID_CLIENT_ID = "60fa04baf3e02c0011f02313"
PLAID_SECRET = os.environ.get('PLAID_SECRET')
PLAID_ENV = "sandbox"  # or change to "development" / "production" as needed

# Initialize the Plaid client
client = Client(client_id=PLAID_CLIENT_ID, secret=PLAID_SECRET, environment=PLAID_ENV)

print("Plaid client initialized successfully!")

# Generate a Link Token
response = client.LinkToken.create({
    'user': {
        'client_user_id': 'unique_user_id',
    },
    'client_name': 'Your App Name',
    'products': ['auth', 'transactions'],  # Specify the products you need
    'country_codes': ['US'],
    'language': 'en',
    'redirect_uri': 'https://your-redirect-url.com',  # Optional
})

link_token = response['link_token']
print("Link Token:", link_token)

# Exchange Public Token for Access Token (example after frontend authentication)
# Replace 'your_public_token' with the actual token received from the frontend
# response = client.Item.public_token.exchange("your_public_token")
# access_token = response['access_token']
# print("Access Token:", access_token)
