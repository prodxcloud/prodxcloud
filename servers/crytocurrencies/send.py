from web3 import Web3
import requests

# Connect to an Ethereum node provider (e.g., Infura or Alchemy)
infura_url = "https://mainnet.infura.io/v3/e7bceaac47a349b98caba8151b1f9a45"
web3 = Web3(Web3.HTTPProvider(infura_url))

# Check if connected to the network
if not web3.is_connected():
    print("Failed to connect to Ethereum network.")
else:
    print("Connected to Ethereum network.")

# Wallet and recipient addresses
wallet_address = ""
recipient_address = ""

# ERC-20 token contract address and ABI (example with USDT)
erc20_token_contract = ""  # USDT contract on Ethereum Mainnet
erc20_abi = [
    {
        "constant": True,
        "inputs": [{"name": "_owner", "type": "address"}],
        "name": "balanceOf",
        "outputs": [{"name": "balance", "type": "uint256"}],
        "type": "function"
    },
    {
        "constant": False,
        "inputs": [{"name": "_to", "type": "address"}, {"name": "_value", "type": "uint256"}],
        "name": "transfer",
        "outputs": [{"name": "success", "type": "bool"}],
        "type": "function"
    }
]

# Load the token contract
token_contract = web3.eth.contract(address=erc20_token_contract, abi=erc20_abi)

# Function to get token price in USD
def get_token_price_usd(token_id="tether"):
    try:
        response = requests.get(f"https://api.coingecko.com/api/v3/simple/price?ids={token_id}&vs_currencies=usd")
        data = response.json()
        return data[token_id]['usd']
    except Exception as e:
        print("Error fetching token price:", e)
        return None

# Function to send specified dollar amount in tokens
def send_token_in_usd(sender_private_key, amount_usd):
    try:
        # Get the current token price in USD
        token_price_usd = get_token_price_usd("tether")  # Replace "tether" with the token ID on CoinGecko
        if not token_price_usd:
            print("Failed to get token price.")
            return None

        # Calculate the amount of tokens equivalent to the target USD amount
        amount_in_tokens = int(amount_usd / token_price_usd * (10 ** 6))  # Assuming USDT has 6 decimals

        # Get the nonce
        nonce = web3.eth.get_transaction_count(wallet_address)

        # Build the transaction
        tx = token_contract.functions.transfer(
            recipient_address,
            amount_in_tokens
        ).build_transaction({
            'chainId': 1,  # Ethereum mainnet
            'gas': 100000,  # Estimated gas for ERC-20 transfer
            'gasPrice': web3.to_wei('50', 'gwei'),
            'nonce': nonce
        })

        # Sign the transaction
        signed_tx = web3.eth.account.sign_transaction(tx, sender_private_key)

        # Send the transaction
        tx_hash = web3.eth.send_raw_transaction(signed_tx.raw_transaction)
        print(f"Transaction sent! TX Hash: {tx_hash.hex()}")
        return tx_hash.hex()
    except Exception as e:
        print("Failed to send token:", e)
        return None

# Example usage (replace 'YOUR_PRIVATE_KEY' with the actual private key)
sender_private_key = ""
usd_amount_to_send = 2  # Send $10 in tokens

# Send tokens
send_token_in_usd(sender_private_key, usd_amount_to_send)
