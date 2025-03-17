##### Python

**:warning: As `python2` has reached its end of life, only `python3` is supported.**

```bash
cd ./python

# If you use virtualenv
# virtualenv venv
# source venv/bin/activate

pip3 install -r requirements.txt
./start.sh
```

username: user_good

password: pass_good

If prompted to enter a 2FA code: 1234


Plaid Development Details ( testing only)

joelotepawembo@gmail.com

Michael@5151

5UHM76-SWLRROU-3VIXPOO-43IDWA

username: user_good
password: pass_good

client_id : 60fa04baf3e02c0011f02313

sandbox: 07c844c914c0991bd55ad9a2229849
production: 88d5025813ecc377d6a6fc76589e37


item_id: bnvW8kD14XUqMGD3NbqNiEm8mBABGyHVgWdaB
access_token: access-sandbox-0ea649d6-227e-4cec-b7f0-7be0014b4ee6

Test accounts

"accounts": [
    {
      "account_id": "WnvDKjXdEMUpekwEVvpVTRJMkMpGPni6AaGAy",
      "balances": {
        "available": 100.0,
        "current": 110.0,
        "iso_currency_code": "USD",
        "limit": null,
        "unofficial_currency_code": null
      },
      "mask": "0000",
      "name": "Plaid Checking",
      "official_name": "Plaid Gold Standard 0% Interest Checking",
      "persistent_account_id": "8cfb8beb89b774ee43b090625f0d61d0814322b43bff984eaf60386e",
      "subtype": "checking",
      "type": "depository"
    }
  ],


  ✅ Step 1: Verify Transfer API Access
🔹 Check API Access in Plaid Dashboard

    Go to Plaid Dashboard.
    Navigate to "API Access" → Check if transfer is enabled.
    If transfer is not enabled, click "Request Access".

⏳ Approval Time: Can take a few hours or days.

✅ Step 2: Add Transfer API to Your Flask App
1️⃣ Create an ACH Transfer Authorization

Before creating a transfer, you must authorize it.
📌 Add This Endpoint to server.py

```
from plaid.model.transfer_authorization_create_request import TransferAuthorizationCreateRequest
from plaid.model.transfer_create_request import TransferCreateRequest
from plaid.model.transfer_network import TransferNetwork
from plaid.model.transfer_type import TransferType
from plaid.model.transfer_authorization_user_in_request import TransferAuthorizationUserInRequest
from plaid.model.ach_class import ACHClass
from plaid.model.transfer_user_address_in_request import TransferUserAddressInRequest

@app.route('/api/transfer_authorize', methods=['POST'])
def authorize_transfer():
    """Authorize an ACH Transfer"""
    global access_token
    if not access_token:
        return jsonify({"error": "Missing access_token. Call /api/set_access_token first."}), 400

    try:
        data = request.get_json()
        account_id = data.get("account_id")
        amount = data.get("amount", "10.00")  # Default $10

        if not account_id:
            return jsonify({"error": "Missing account_id"}), 400

        request_data = TransferAuthorizationCreateRequest(
            access_token=access_token,
            account_id=account_id,
            type=TransferType('credit'),  # Credit = Receiving Payment
            network=TransferNetwork('ach'),
            amount=amount,
            ach_class=ACHClass('ppd'),
            user=TransferAuthorizationUserInRequest(
                legal_name="John Doe",
                email_address="johndoe@example.com",
                address=TransferUserAddressInRequest(
                    street="123 Main St",
                    city="New York",
                    region="NY",
                    postal_code="10001",
                    country="US"
                ),
            ),
        )
        response = client.transfer_authorization_create(request_data)
        return jsonify(response.to_dict())

    except plaid.ApiException as e:
        return handle_plaid_error(e)

```

✅ Step 3: Test the Payment Flow
1️⃣ Get the account_id of the Recipient

Run:

✅ Step 3: Test the Payment Flow
1️⃣ Get the account_id of the Recipient

Run:

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/accounts" `
    -Method GET `
    -UseBasicParsing

✅ Step 4: Check Transfer Status

Once the transfer is initiated, check the status:

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/transfer_status" `
    -Method POST `
    -Headers @{"Content-Type"="application/json"} `
    -Body '{"transfer_id": "transfer_789xyz"}'

Plaid does not process payments; it only authenticates bank accounts and initiates transfers.

For real-world payments, use Plaid + Stripe or Dwolla:

    Plaid + Stripe ACH Payments:
        Authenticate Bank Account with Plaid.
        Process ACH payments using Stripe.
        Stripe ACH Guide

    Plaid + Dwolla for Bank Transfers:
        Verify Bank Accounts with Plaid.
        Send/Receive ACH Payments with Dwolla.
        Dwolla API Guide    