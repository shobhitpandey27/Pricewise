import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="PriceWise | Smart Price Comparison",
    page_icon="🛍️",
    layout="wide"
)

ROOT = Path(__file__).parent
DATA_FILE = ROOT / "data" / "products.csv"

st.markdown("""
<style>
    .stApp { background: #f7f9fc; }
    .brand { font-size: 2.2rem; font-weight: 800; color: #173b70; margin-bottom: 0; }
    .tagline { color: #63738a; margin-top: 0; }
    .hero {
        padding: 1.6rem 1.8rem; border-radius: 18px;
        background: linear-gradient(115deg, #14213d, #2457a7);
        color: white; margin: .8rem 0 1.2rem 0;
    }
    .hero h2 { color: white; margin: 0 0 .35rem 0; }
    .hero p { color: #e6efff; margin: 0; }
    .product-card {
        background: white; border: 1px solid #e6ebf2; border-radius: 15px;
        padding: 1rem; min-height: 175px; margin-bottom: .6rem;
    }
    .product-icon { font-size: 2rem; }
    .product-name { font-size: 1.02rem; font-weight: 700; color: #172b4d; min-height: 2.5rem; }
    .muted { color: #68778d; font-size: .85rem; }
    .price { font-size: 1.35rem; font-weight: 800; color: #173b70; }
    div[data-testid="stMetric"] {
        background: white; border: 1px solid #e8edf5;
        padding: 14px; border-radius: 14px;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    if DATA_FILE.exists():
        return pd.read_csv(DATA_FILE)
    return pd.DataFrame(columns=[
        "product", "category", "platform", "price", "product_url", "availability"
    ])


df = load_data()

if not df.empty:
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df = df.dropna(subset=["price"]).copy()
    for col in ["product", "category", "platform"]:
        df[col] = df[col].fillna("").astype(str)


def category_icon(category):
    icons = {
        "smartphones": "📱", "headphones": "🎧", "earbuds": "🎧",
        "laptops": "💻", "fashion": "👕", "home appliances": "🏠",
        "beauty": "✨", "electronics": "🔌", "shoes": "👟"
    }
    return icons.get(str(category).lower(), "🛍️")


def show_offers(product_name, source_df):
    offers = source_df[source_df["product"] == product_name].sort_values("price")
    if offers.empty:
        st.info("No offers are available for this product in the current catalogue.")
        return

    best = offers.iloc[0]
    c1, c2, c3 = st.columns(3)
    c1.metric("Lowest listed price", f"₹{best['price']:,.0f}")
    c2.metric("Stores listed", str(offers["platform"].nunique()))
    c3.metric("Price difference", f"₹{offers['price'].max() - offers['price'].min():,.0f}")

    st.caption("Prices shown are catalogue/sample entries. Confirm the final price on the retailer's website.")
    for _, row in offers.iterrows():
        with st.container(border=True):
            left, middle, right = st.columns([3, 1.2, 1.3])
            left.markdown(f"**{row['platform']}**")
            left.caption(str(row.get("availability", "Availability not specified")))
            middle.markdown(f"### ₹{row['price']:,.0f}")
            url = row.get("product_url", "")
            if pd.notna(url) and str(url).startswith(("http://", "https://")):
                right.link_button("Visit store ↗", str(url), use_container_width=True)
            else:
                right.write("Store link unavailable")

    display = offers[["platform", "price", "availability"]].rename(columns={
        "platform": "Store", "price": "Price (₹)", "availability": "Availability"
    })
    st.dataframe(display, use_container_width=True, hide_index=True)


# Header
head_left, head_right = st.columns([3, 1])
with head_left:
    st.markdown('<div class="brand">🛍️ PriceWise</div><div class="tagline">Compare prices. Make smarter shopping decisions.</div>', unsafe_allow_html=True)
with head_right:
    st.markdown("<div style='text-align:right;padding-top:14px;color:#52647d;font-weight:600'>One search. Multiple stores.</div>", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <h2>Find the product. Compare the price. Shop smarter.</h2>
    <p>Explore popular products on the homepage, or search the catalogue to compare listed store offers.</p>
</div>
""", unsafe_allow_html=True)

if df.empty:
    st.error("No product data found. Check that data/products.csv exists.")
    st.stop()

# Main search
with st.form("main_search", clear_on_submit=False):
    search_col, category_col, button_col = st.columns([3, 1.4, 1])
    with search_col:
        search_query = st.text_input(
            "What are you looking for?",
            placeholder="Search phones, laptops, headphones..."
        )
    categories = ["All categories"] + sorted(df["category"].dropna().unique().tolist())
    with category_col:
        chosen_category = st.selectbox("Category", categories)
    with button_col:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        submitted = st.form_submit_button("Search products", use_container_width=True, type="primary")

if "selected_product" not in st.session_state:
    st.session_state.selected_product = None

# Search results take priority; otherwise show the homepage catalogue.
if submitted:
    matches = df.copy()
    if search_query.strip():
        matches = matches[matches["product"].str.contains(search_query.strip(), case=False, na=False)]
    if chosen_category != "All categories":
        matches = matches[matches["category"] == chosen_category]

    st.subheader("Search results")
    if matches.empty:
        st.warning("No matching products in the current catalogue. Try another search.")
    else:
        products = matches["product"].drop_duplicates().tolist()
        st.caption(f"{len(products)} matching product(s) found in the current catalogue.")
        for start in range(0, len(products), 3):
            cols = st.columns(3)
            for col, product_name in zip(cols, products[start:start + 3]):
                product_rows = matches[matches["product"] == product_name].sort_values("price")
                cheapest = product_rows.iloc[0]
                with col:
                    st.markdown(
                        f'<div class="product-card"><div class="product-icon">{category_icon(cheapest["category"])}</div>'
                        f'<div class="product-name">{product_name}</div>'
                        f'<div class="muted">{cheapest["category"]} · {product_rows["platform"].nunique()} store(s) listed</div>'
                        f'<div class="price">From ₹{cheapest["price"]:,.0f}</div></div>',
                        unsafe_allow_html=True
                    )
                    if st.button("Compare offers", key=f"search_{product_name}", use_container_width=True):
                        st.session_state.selected_product = product_name

else:
    st.subheader("Explore popular products")
    st.caption("A sample of products currently listed in the PriceWise catalogue.")
    products = df.groupby("product", sort=False)
    product_names = list(products.groups.keys())

    for start in range(0, len(product_names), 3):
        cols = st.columns(3)
        for col, product_name in zip(cols, product_names[start:start + 3]):
            product_rows = df[df["product"] == product_name].sort_values("price")
            cheapest = product_rows.iloc[0]
            with col:
                st.markdown(
                    f'<div class="product-card"><div class="product-icon">{category_icon(cheapest["category"])}</div>'
                    f'<div class="product-name">{product_name}</div>'
                    f'<div class="muted">{cheapest["category"]} · {product_rows["platform"].nunique()} store(s) listed</div>'
                    f'<div class="price">From ₹{cheapest["price"]:,.0f}</div></div>',
                    unsafe_allow_html=True
                )
                if st.button("Compare offers", key=f"home_{product_name}", use_container_width=True):
                    st.session_state.selected_product = product_name

# Product comparison appears after a customer chooses a product.
if st.session_state.selected_product:
    st.markdown("---")
    st.subheader(f"Compare offers: {st.session_state.selected_product}")
    if st.button("← Back to products", key="back_to_products"):
        st.session_state.selected_product = None
        st.rerun()
    show_offers(st.session_state.selected_product, df)

with st.expander("How PriceWise catalogue works"):
    st.write(
        "The homepage and search results are populated from data/products.csv. "
        "The current entries are sample catalogue data, not live retailer inventory or live price feeds. "
        "Add verified product offers to that file to expand the catalogue."
    )
    st.code("product,category,platform,price,product_url,availability", language="text")

st.markdown("---")
st.caption("PriceWise • Built with Python and Streamlit")
