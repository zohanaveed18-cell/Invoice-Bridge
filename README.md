# InvoiceBridge
A university Streamlit demo for invoice financing in Pakistan. Use fictional data only. All roles operate in one browser session. Reloading resets the records. No authentication, credit checks, actual payments or persistent storage are provided.

## Two-minute walkthrough
1. Choose Funder and open Funding Marketplace. On INV-1001 offer PKR 470,000 against PKR 500,000. The illustrative platform fee is 1% of face value (PKR 5,000), leaving PKR 25,000 profit if the buyer pays in full. The 5.32% return covers the invoice term.
2. Send the offer. A pending invoice cannot receive a second offer.
3. In the same tab choose Supplier / SME and open My Invoices. Accept to mark the invoice funded and record PKR 470,000 in Transactions. Decline to reopen the invoice.
4. To test your own example, submit an invoice as Supplier / SME, then simulate verification in My Invoices before switching to Funder.

## Run locally
Use Python 3.11 or 3.12. Run these commands from the project directory.

```sh
python -m pip install -r requirements.txt
python test_app.py
python -m streamlit run app.py
```

## Publish
Create a GitHub repository. Upload the extracted files with app.py and requirements.txt at the top level. Include .streamlit/config.toml for the light theme. In Streamlit Community Cloud, select Create app, choose the repository and branch, set app.py as entry point and Python 3.12 in advanced settings, then deploy. Check access to both links in a private window before sharing.
