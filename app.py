
import streamlit as st
import pandas as pd
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="PriceWise | Smart Price Comparison",
    page_icon="🛍️",
    layout="wide"
)

# Project paths
ROOT = Path(__file__).parent
DATA_FILE = ROOT / "data" / "products.csv"

# Custom styling
st.markdown("""
<style>
    .main {
        background: #f7f9fc;
    }

    .hero {
        padding: 1.5rem 1.8rem;
        border-radius: 18px;
        background: linear-gradient(120deg, #14213d, #2457a7);
        color: white;
        margin-bottom: 1.2rem;
    }

    .hero h1 {
        color: white;
        margin: 0;
        font-size: 2.35rem;
    }

    .hero p {
        color: #e6efff;
        margin: .4rem 0 0 0;
    }

    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #e8edf5;
        padding: 14px;
        border-radius: 14px;
    }

    .small-note {
        color: #65748b;
        font-size: .88rem;
    }
</style>

<div class="hero">
    <h1>🛍️ PriceWise</h1>
    <p>Compare prices. Make smarter shopping decisions.</p>
</div>
""", unsafe_allow_html=True)


# Load product data
@st.cache_data
def load_data():
    if DATA_FILE.exists():
        return pd.read_csv(DATA_FILE)

    return pd.DataFrame(
        columns=[
            "product",
            "category",
            "platform",
            "price",
            "product_url",
            "availability"
        ]
    )


df = load_data()

# Clean product data
if not df.empty:
    df["price"] = pd.to_numeric(
        df["price"], errors="coerce"
    )

    df = df.dropna(subset=["price"])

    df["product"] = df["product"].astype(str)
    df["platform"] = df["platform"].astype(str)


# Sidebar
with st.sidebar:
    st.header("🔎 Find a product")

    query = st.text_input(
        "Product name",
        placeholder="e.g. wireless headphones"
    )

    categories = (
        ["All"] +
        sorted(df["category"].dropna().astype(str).unique().tolist())
        if not df.empty else ["All"]
    )

    category = st.selectbox("Category", categories)

    st.divider()

    st.caption(
        "PriceWise currently uses the included sample catalogue. "
        "You can add your own verified prices in data/products.csv."
    )


# Check product availability
if df.empty:
    st.error(
        "No product data found. Check that data/products.csv exists."
    )
    st.stop()


# Search and filter products
filtered = df.copy()

if query.strip():
    filtered = filtered[
        filtered["product"].str.contains(
            query.strip(),
            case=False,
            na=False
        )
    ]

if category != "All":
    filtered = filtered[
        filtered["category"] == category
    ]


# Product exploration
st.subheader("Explore products")

st.markdown(
    '<p class="small-note">'
    'Search the catalogue or choose a product below '
    'to compare available offers.'
    '</p>',
    unsafe_allow_html=True
)

if filtered.empty:
    st.info(
        "No matching products. Try a broader search "
        "or select another category."
    )
    st.stop()


# Product selection
product_names = sorted(
    filtered["product"].unique().tolist()
)

selected = st.selectbox(
    "Choose a product",
    product_names
)

offers = (
    filtered[filtered["product"] == selected]
    .sort_values("price")
    .reset_index(drop=True)
)


# Price calculations
best = offers.iloc[0]

c1, c2, c3 = st.columns(3)

c1.metric(
    "Lowest listed price",
    f"₹{best['price']:,.0f}"
)

c2.metric(
    "Stores compared",
    f"{offers['platform'].nunique()}"
)

c3.metric(
    "Potential saving",
    f"₹{max(0, offers['price'].max() - offers['price'].min()):,.0f}"
)


# Price comparison
st.subheader(f"Price comparison: {selected}")

st.caption(
    "Offers are sample/demo data, not live retailer quotes."
)


for _, row in offers.iterrows():

    with st.container(border=True):

        left, middle, right = st.columns([3, 1.2, 1.2])

        left.markdown(f"**{row['platform']}**")

        left.caption(
            str(row.get("availability", "Availability not specified"))
        )

        middle.markdown(
            f"### ₹{row['price']:,.0f}"
        )

        product_url = row.get("product_url")

        if (
            pd.notna(product_url)
            and str(product_url).startswith(("http://", "https://"))
        ):
            right.link_button(
                "Visit store ↗",
                str(product_url),
                use_container_width=True
            )
        else:
            right.write("No store link")


# Offers table
st.subheader("All offers")

display = offers[
    ["platform", "price", "availability"]
].rename(
    columns={
        "platform": "Store",
        "price": "Price (₹)",
        "availability": "Availability"
    }
)

st.dataframe(
    display,
    use_container_width=True,
    hide_index=True
)


# Instructions for updating prices
with st.expander("How to add or update prices"):

    st.write(
        "Open data/products.csv in Excel or a text editor. "
        "Add one row per store offer. Keep the same column names:"
    )

    st.code(
        "product,category,platform,price,product_url,availability",
        language="text"
    )

    st.write("Save the file and refresh the app.")


# Footer
st.markdown("---")

st.caption(
    "PriceWise • Student portfolio project • "
    "Built with Python and Streamlit"
)
