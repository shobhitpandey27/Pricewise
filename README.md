# PriceWise 🛍️

A Python + Streamlit product price comparison dashboard. Search the included catalogue, compare store offers, and identify the lowest listed price.

## Features
- Search products by name
- Filter products by category
- Compare prices across stores
- Highlight the lowest listed price and potential savings
- Open retailer websites
- Update the catalogue using a CSV file

## Important data note
The included catalogue contains **sample/demo prices** for demonstrating the application. They are not live prices, verified offers, or retailer feeds. Do not present them as current market prices. Live price collection requires permitted retailer APIs/feeds or another source that allows automated access.

## Setup (Windows)
1. Install Python 3.10 or newer.
2. Extract the `PriceWise` folder.
3. Open the folder in VS Code.
4. Open Terminal in VS Code and run:

```bash
python -m venv .venv
.venv\\Scripts\\activate
python -m pip install -r requirements.txt
streamlit run app.py
```

If `python` does not work, try `py` in its place.

The app should open in your browser at `http://localhost:8501`.

## Update product data
Edit `data/products.csv`. Use one row per product/store offer and preserve these columns:

- `product`
- `category`
- `platform`
- `price`
- `product_url`
- `availability`

After saving, refresh the Streamlit page.

## Project structure

```text
PriceWise/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── data/
    └── products.csv
```

## Next development milestones
1. Add more products and verified price sources.
2. Build retailer-specific API/feed integrations where permitted.
3. Add price history and charts.
4. Add user watchlists and price-drop alerts.
5. Add tests and deploy the app.
