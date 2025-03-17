from web3 import Web3
import requests
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

# Fetch environment variables
infura_url = os.getenv("INFURA_URL")
wallet_address = os.getenv("PRIMARY_WALLET_ADDRESS")

# Connect to an Ethereum node provider (e.g., Infura or Alchemy)
web3 = Web3(Web3.HTTPProvider(infura_url))

# Check if connected to the network
if not web3.is_connected():
    print("Failed to connect to Ethereum network.")
else:
    print("Connected to Ethereum network.")

# Fetch the balance in Wei (smallest unit of Ether)
balance_wei = web3.eth.get_balance(wallet_address)

# Convert Wei to Ether and cast to float for compatibility
balance_ether = float(web3.from_wei(balance_wei, 'ether'))

print(f"Balance of wallet {wallet_address}: {balance_ether} ETH")

# Function to convert Ether balance to USD
def convert_eth_to_usd(eth_balance):
    try:
        # Fetch current ETH to USD price
        response = requests.get("https://api.coingecko.com/api/v3/simple/price?ids=ethereum&vs_currencies=usd")
        data = response.json()
        eth_to_usd_rate = data['ethereum']['usd']
        
        # Calculate balance in USD
        balance_usd = eth_balance * eth_to_usd_rate
        return balance_usd
    except Exception as e:
        print("Error fetching ETH to USD rate:", e)
        return None

# Convert balance to USD
balance_usd = convert_eth_to_usd(balance_ether)

if balance_usd:
    print(f"Balance of wallet {wallet_address}: ${balance_usd:.2f} USD")
else:
    print("Failed to convert balance to USD.")
