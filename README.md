# PriceWise

PriceWise is a Streamlit shopping-search and price-comparison project for India. It accepts free-text product searches rather than depending on a small manually maintained catalogue.

## What this version does

- Accepts searches for products from any category.
- Builds direct search links for Indian marketplaces and specialist retailers.
- Retrieves consolidated Google Shopping results through SearchApi (recommended) or SerpApi when configured.
- Sorts returned offers with numeric prices first and highlights the lowest returned price.
- Shows seller links when the provider supplies them.
- Does not invent prices or present the old CSV demo catalogue as live inventory.

## Important coverage limitation

No single public integration can guarantee every product and every listing on every shopping app. Some retailers do not expose public search APIs or feeds; others require commercial agreements or restrict automated access. Retailer links are search shortcuts, not direct inventory integrations. Provider coverage varies by query and location. PriceWise must not claim complete market coverage.

## Enable consolidated shopping results

1. Create a SearchApi account at https://www.searchapi.io/ and review its current limits and pricing. Its Google Shopping page currently advertises 100 free requests with no credit card: https://www.searchapi.io/google-shopping.
2. Copy your SearchApi API key from your account dashboard.
3. In Streamlit Community Cloud, open the app's Settings → Secrets and add:

   SEARCHAPI_API_KEY = "your_api_key_here"

4. Save and reboot the app. SearchApi is preferred automatically if both provider keys are configured; SerpApi remains supported as a fallback.

For local testing, set the SEARCHAPI_API_KEY environment variable before running Streamlit. Do not commit API keys to GitHub.

Without either key, retailer search links still work, but automatic consolidated prices are unavailable.

## Run locally

Python 3.10 or newer:

~~~bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
streamlit run app.py
~~~

## Project files

- app.py — Streamlit search interface and optional live shopping results.
- retailers.py — retailer search destinations for future integrations.
- requirements.txt — Python dependencies.
- data/products.csv — legacy demo data; not used as live inventory.

## Next engineering stages

1. Integrate retailer-authorized APIs, affiliate feeds or approved product feeds individually.
2. Normalize product identity (brand, model, GTIN/EAN, variant, size, colour) before comparing offers.
3. Include delivery fees, pincode availability, coupons, seller reputation and final checkout price.
4. Add price history and price-drop alerts.
5. Add automated tests and monitoring for retailer link changes and provider failures.
