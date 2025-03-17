# BackUp Users Data List
python manage.py dumpdata accounts.User --indent 4 > fixtures/accounts_fixture.json
# Restore Users Data List
# python manage.py loaddata fixtures/accounts_fixture.json

# NFT Data List
# python manage.py dumpdata payments.NFTProductPrice payments.NFTProduct payments.NFTProductImage payments.CheckoutSession --indent 4 > fixtures/nft_fixture.json
python manage.py loaddata fixtures/nft_fixture.json