import os
import re
from urllib.parse import quote_plus

import requests
import streamlit as st

st.set_page_config(page_title="PriceWise | Universal Product Search", page_icon="🛍️", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 2rem; max-width: 1250px;}
.hero {padding: 1.5rem 1.8rem; border-radius: 16px; background: linear-gradient(120deg,#14213d,#2457a7); color: white; margin-bottom: 1.2rem;}
.hero h1 {color:white; margin:0; font-size:2.3rem;}
.hero p {color:#e6efff; margin:.4rem 0 0 0;}
.note {color:#65748b; font-size:.9rem;}
</style>
<div class="hero"><h1>🛍️ PriceWise</h1><p>Search products across shopping websites and compare available offers.</p></div>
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
        })
    rows.sort(key=lambda row: row["price"] if row["price"] is not None else float("inf"))
    return rows

st.subheader("Search any product")
query = st.text_input("What are you looking for?", placeholder="Shoes, rice cooker, books, cosmetics, car parts, furniture...")
search_clicked = st.button("Search prices", type="primary", disabled=not query.strip())

if query.strip():
    st.markdown("#### Search this item on shopping websites")
    encoded = quote_plus(query.strip())
    categories = {}
    for name, pattern, category in RETAILERS:
        categories.setdefault(category, []).append((name, pattern.format(q=encoded)))
    tabs = st.tabs(list(categories.keys()))
    for tab, (_, links) in zip(tabs, categories.items()):
        with tab:
            columns = st.columns(3)
            for index, (name, url) in enumerate(links):
                with columns[index % 3]:
                    st.link_button(name + " ↗", url, use_container_width=True)
    st.caption("These links open each retailer's own search. Confirm final price, stock and delivery on the seller's website.")

    if search_clicked:
        provider, api_key = get_provider_credentials()
        if not api_key:
            st.warning("Automatic combined prices are not connected yet. Add SEARCHAPI_API_KEY in Streamlit app Secrets (recommended), or SERPAPI_API_KEY as an alternative. Retailer search links work without a key. No demo prices are presented as live.")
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
                        for item in results:
                            with st.container(border=True):
                                left, right = st.columns([4, 1.2])
                                left.markdown("**" + item["title"] + "**")
                                left.caption("{} · {} · {}".format(item["store"], item["display_price"], item["delivery"] or "Delivery details unavailable"))
                                if item["rating"] is not None:
                                    left.caption("Rating: {} ({})".format(item["rating"], item["reviews"] or "review count unavailable"))
                                if item["url"]:
                                    right.link_button("View offer ↗", item["url"], use_container_width=True)
                                else:
                                    right.write("Seller link unavailable")
                        st.caption("Results come from the connected search provider and are not independently verified by PriceWise. Prices and stock can change.")
                except requests.RequestException as exc:
                    st.error("Shopping provider request failed: {}".format(exc))
                except (ValueError, RuntimeError) as exc:
                    st.error("Shopping search failed: {}".format(exc))
else:
    st.info("Enter a product name to create retailer search links and, once configured, compare returned shopping offers.")

with st.expander("How coverage works"):
    st.write("PriceWise searches free-text queries instead of relying on a fixed catalogue. Retailer links are search shortcuts. Consolidated prices currently use SearchApi's Google Shopping results when configured, with SerpApi supported as a fallback. No service can guarantee every listing on every shopping app: coverage depends on retailer access, provider indexing, location and product availability. Direct retailer APIs and approved feeds can be added individually.")

st.markdown("---")
st.caption("PriceWise · Product search foundation · India")
