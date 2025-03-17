import requests

# Bitcoin wallet address
wallet_address = ""

# Function to get the BTC balance
def get_btc_balance(wallet_address):
    try:
        # Fetch balance data from Blockchain.info API
        response = requests.get(f"https://blockchain.info/q/addressbalance/{wallet_address}")
        response.raise_for_status()  # Raise an error for any failed requests
        balance_satoshi = int(response.text)
        
        # Convert satoshi to BTC (1 BTC = 100,000,000 satoshi)
        balance_btc = balance_satoshi / 1e8
        return balance_btc
    except Exception as e:
        print("Failed to fetch Bitcoin balance:", e)
        return None

# Function to get the current BTC price in USD
def get_btc_price_usd():
    try:
        response = requests.get("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd")
        data = response.json()
        return data['bitcoin']['usd']
    except Exception as e:
        print("Error fetching BTC price:", e)
        return None

# Retrieve BTC balance
btc_balance = get_btc_balance(wallet_address)
btc_price_usd = get_btc_price_usd()

if btc_balance is not None and btc_price_usd is not None:
    # Calculate balance in USD
    balance_usd = btc_balance * btc_price_usd
    print(f"Balance of wallet {wallet_address}: {btc_balance:.8f} BTC (${balance_usd:.2f} USD)")
else:
    print("Failed to retrieve wallet balance or BTC price.")
