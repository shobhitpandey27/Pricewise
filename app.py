import os
import re
from urllib.parse import quote_plus

import requests
import streamlit as st

st.set_page_config(page_title="PriceWise | Universal Product Search", page_icon="🛍️", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: .7rem; padding-bottom: 1rem; max-width: 1250px;}
.hero {padding: 1rem 1.4rem; border-radius: 16px; background: linear-gradient(120deg,#14213d,#2457a7); color: white; margin-bottom: .6rem;}
.hero h1 {color:white; margin:0; font-size:1.8rem;}
.hero p {color:#e6efff; margin:.2rem 0 0 0;}
.note {color:#65748b; font-size:.9rem;}
.product-title {font-weight:700; min-height:3rem;}
</style>
<div class="hero"><h1>🛍️ PriceWise</h1><p>Discover products from shopping websites. Compare offers and shop smarter.</p></div>
""", unsafe_allow_html=True)

from retailers import RETAILERS


def get_provider_credentials():
    """Prefer SearchApi; keep SerpApi as a supported fallback."""
    try:
        searchapi_key = st.secrets.get("SEARCHAPI_API_KEY", "") or os.getenv("SEARCHAPI_API_KEY", "")
        serpapi_key = st.secrets.get("SERPAPI_API_KEY", "") or os.getenv("SERPAPI_API_KEY", "")
    except Exception:
        searchapi_key = os.getenv("SEARCHAPI_API_KEY", "")
        serpapi_key = os.getenv("SERPAPI_API_KEY", "")
    if searchapi_key:
        return "searchapi", searchapi_key
    if serpapi_key:
        return "serpapi", serpapi_key
    return "", ""


def numeric_price(item):
    value = item.get("extracted_price")
    if isinstance(value, (int, float)):
        return float(value)
    raw = str(item.get("price", ""))
    cleaned = re.sub(r"[^0-9.]", "", raw.replace(",", ""))
    try:
        return float(cleaned) if cleaned else None
    except ValueError:
        return None


@st.cache_data(ttl=600, show_spinner=False)
def fetch_shopping_results(query, api_key, provider):
    endpoint = "https://www.searchapi.io/api/v1/search" if provider == "searchapi" else "https://serpapi.com/search.json"
    response = requests.get(
        endpoint,
        params={"engine": "google_shopping", "q": query, "gl": "in", "hl": "en", "api_key": api_key},
        timeout=25,
    )
    response.raise_for_status()
    payload = response.json()
    if payload.get("error"):
        raise RuntimeError(payload["error"])
    rows = []
    for item in payload.get("shopping_results", []):
        rows.append({
            "title": item.get("title", "Product"),
            "store": item.get("source", "Unknown seller"),
            "price": numeric_price(item),
            "display_price": item.get("price", "Price unavailable"),
            "rating": item.get("rating"),
            "reviews": item.get("reviews"),
            "delivery": item.get("delivery", ""),
            "url": item.get("product_link") or item.get("link"),
            "thumbnail": item.get("thumbnail"),
        })
    rows.sort(key=lambda row: row["price"] if row["price"] is not None else float("inf"))
    return rows


def retailer_links(query):
    encoded = quote_plus(query.strip())
    return [(name, pattern.format(q=encoded), category) for name, pattern, category in RETAILERS]


def show_product_cards(items, key_prefix):
    cards = st.columns(3)
    for index, item in enumerate(items):
        with cards[index % 3]:
            with st.container(border=True):
                if item.get("thumbnail"):
                    st.image(item["thumbnail"], use_container_width=True)
                st.markdown("**" + item["title"] + "**")
                st.caption(item["store"])
                st.markdown("### " + str(item["display_price"]))
                if item.get("url"):
                    st.link_button("View product ↗", item["url"], use_container_width=True)


provider, api_key = get_provider_credentials()

left_col, right_col = st.columns([1, 1.6], gap="large")

with left_col:
    st.subheader("Search and compare prices")
    with st.form("product_search_form"):
        query = st.text_input(
            "What are you looking for?",
            placeholder="Search phones, laptops, shoes, rice cookers, books, cosmetics...",
            key="pricewise_query",
        )
        search_clicked = st.form_submit_button("Search prices", type="primary", use_container_width=True)

    if query.strip():
        st.markdown("#### Search this product across shopping websites")
        links = retailer_links(query)
        categories = {}
        for name, url, category in links:
            categories.setdefault(category, []).append((name, url))
        tabs = st.tabs(list(categories.keys()))
        for tab, (_, retailer_items) in zip(tabs, categories.items()):
            with tab:
                columns = st.columns(3)
                for index, (name, url) in enumerate(retailer_items):
                    with columns[index % 3]:
                        st.link_button(name + " ↗", url, use_container_width=True)
        st.caption("These links open each retailer's own search. Confirm final price, stock and delivery on the seller's website.")

        if search_clicked:
            if not api_key:
                st.warning("Automatic combined prices are not connected yet. Add SEARCHAPI_API_KEY in Streamlit app Secrets (recommended), or SERPAPI_API_KEY as an alternative. Retailer search links work without a key. PriceWise does not invent demo prices.")
            else:
                with st.spinner("Searching shopping results..."):
                    try:
                        results = fetch_shopping_results(query.strip(), api_key, provider)
                        if not results:
                            st.info("No results returned. Try another product name.")
                        else:
                            priced = [item for item in results if item["price"] is not None]
                            if priced:
                                best = priced[0]
                                st.success("Lowest returned price: ₹{:,.2f} at {}. Verify the seller page for shipping, stock and final checkout price.".format(best["price"], best["store"]))
                            st.subheader("Shopping results")
                            show_product_cards(results, "search")
                            st.caption("Results come from the connected search provider and are not independently verified by PriceWise. Prices and stock can change.")
                    except requests.RequestException as exc:
                        st.error("Shopping provider request failed: {}".format(exc))
                    except (ValueError, RuntimeError) as exc:
                        st.error("Shopping search failed: {}".format(exc))

with right_col:
    # Homepage discovery: use real returned shopping listings when the provider is configured.
    st.subheader("Explore products")

    if api_key:
        with st.spinner("Loading featured shopping products..."):
            try:
                featured = fetch_shopping_results("popular products India", api_key, provider)
                if featured:
                    show_product_cards(featured[:3], "featured")
                    st.caption("Featured listings are returned by the connected shopping search provider. Prices and stock may change; verify them on the seller's website.")
                else:
                    st.info("No featured listings were returned right now. Try searching for a product above.")
            except (requests.RequestException, ValueError, RuntimeError) as exc:
                st.warning("Featured products could not be loaded right now. You can still use product search below.")
    else:
        quick_searches = [
            ("📱", "Smartphones", "smartphones"),
            ("💻", "Laptops", "laptops"),
            ("🎧", "Headphones", "headphones"),
            ("👟", "Shoes", "shoes"),
            ("🏠", "Home appliances", "home appliances"),
            ("⌚", "Smartwatches", "smartwatches"),
        ]
        cols = st.columns(3)
        for i, (emoji, label, term) in enumerate(quick_searches):
            with cols[i % 3]:
                with st.container(border=True):
                    st.markdown("## " + emoji)
                    st.markdown("**" + label + "**")
                    if st.button("Explore " + label, key="quick_" + term, use_container_width=True):
                        st.session_state["pricewise_query"] = term
                        st.rerun()
        st.info("Connect your SearchApi or SerpApi key in Streamlit Secrets to show live featured product listings here. These category shortcuts work without an API key.")

with st.expander("How coverage works"):
    st.write("PriceWise uses SearchApi's Google Shopping results when configured, with SerpApi supported as a fallback. Retailer links are search shortcuts. Featured listings and combined prices depend on provider indexing, retailer access, location and availability. No service can guarantee every product on every shopping app. Direct retailer APIs and approved feeds can be added individually.")

st.markdown("---")
st.caption("PriceWise · Product discovery and price comparison · India")
