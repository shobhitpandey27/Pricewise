import os
import re
import html
from urllib.parse import quote_plus, urlparse

import requests
import streamlit as st

st.set_page_config(page_title="PriceWise | Universal Product Search", page_icon="🛍️", layout="wide")

if "pricewise_theme" not in st.session_state:
    st.session_state.pricewise_theme = "Light"

st.markdown("### Choose your preferred appearance")
theme_col, _ = st.columns([1, 4])
with theme_col:
    st.radio(
        "Theme",
        ["☀️ Light mode", "🌙 Dark mode"],
        horizontal=True,
        key="pricewise_theme_choice",
        label_visibility="visible",
    )

# Keep the selected theme in a simple, explicit session-state value.
st.session_state.pricewise_theme = (
    "Dark" if st.session_state.pricewise_theme_choice == "🌙 Dark mode" else "Light"
)

is_dark = st.session_state.pricewise_theme == "Dark"
page_bg = "#101827" if is_dark else "#ffffff"
panel_bg = "#1b2638" if is_dark else "#f8fafc"
text_color = "#f1f5f9" if is_dark else "#172033"
muted_color = "#b6c2d2" if is_dark else "#65748b"
border_color = "#35445b" if is_dark else "#e5e7eb"
button_bg = "#26364d" if is_dark else "#ffffff"
button_hover = "#344a67" if is_dark else "#f1f5f9"
success_bg = "#172f52" if is_dark else "#c7dafa"
success_text = "#e3efff" if is_dark else "#102b52"
success_border = "#315b8d" if is_dark else "#789bc9"

st.markdown("""
<style>
footer {visibility: hidden !important;}
#MainMenu {visibility: hidden !important;}
.block-container {padding-top: .7rem; padding-bottom: 1rem; max-width: 1250px;}
[data-testid="stAppViewContainer"] {background: __PAGE_BG__; color: __TEXT_COLOR__;}
[data-testid="stHeader"] {background: __PAGE_BG__;}
[data-testid="stMarkdownContainer"], [data-testid="stText"], label, p, h1, h2, h3, h4, li {color: __TEXT_COLOR__;}
[data-testid="stCaptionContainer"], .note {color: __MUTED_COLOR__ !important;}
/* Keep the lowest-price success message readable in dark and light themes. */
div[data-testid="stAlert"] {background: __SUCCESS_BG__ !important; border: 1px solid __SUCCESS_BORDER__ !important; border-radius: 12px;}
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"], div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] p {color: __SUCCESS_TEXT__ !important;}
div[data-testid="stAlert"] svg {fill: __SUCCESS_TEXT__ !important; color: __SUCCESS_TEXT__ !important;}
[data-testid="stVerticalBlockBorderWrapper"], [data-testid="stExpander"], [data-testid="stForm"] {background: __PANEL_BG__; border-color: __BORDER_COLOR__ !important;}
input, textarea, [data-baseweb="select"] > div {background: __PANEL_BG__ !important; color: __TEXT_COLOR__ !important;}
/* Keep every interactive button readable in both themes. */
div[data-testid="stButton"] button,
div[data-testid="stLinkButton"] a,
div[data-testid="stFormSubmitButton"] button {
    background: __BUTTON_BG__ !important;
    color: __TEXT_COLOR__ !important;
    border: 1px solid __BORDER_COLOR__ !important;
}
div[data-testid="stButton"] button:hover,
div[data-testid="stLinkButton"] a:hover,
div[data-testid="stFormSubmitButton"] button:hover {
    background: __BUTTON_HOVER__ !important;
    color: __TEXT_COLOR__ !important;
    border-color: __MUTED_COLOR__ !important;
}
div[data-testid="stButton"] button p,
div[data-testid="stLinkButton"] a p,
div[data-testid="stFormSubmitButton"] button p {
    color: __TEXT_COLOR__ !important;
}
.hero {padding: 1rem 1.4rem; border-radius: 16px; background: linear-gradient(120deg,#14213d,#2457a7); color: white; margin-bottom: .6rem;}
.hero h1 {color:white; margin:0; font-size:1.8rem;}
.hero p {color:#e6efff; margin:.2rem 0 0 0;}
.product-title {font-weight:700; min-height:3rem;}

/* Mobile-only layout polish: keep the desktop two-column design unchanged. */

/* The mobile navigation is a separate compact view; desktop layout remains intact. */
@media (min-width: 769px) { .st-key-mobile_layout { display: none !important; } }
@media (max-width: 768px) { .st-key-desktop_layout { display: none !important; } }

@media (max-width: 768px) {
    .block-container {
        padding-left: .75rem !important;
        padding-right: .75rem !important;
        padding-top: .45rem !important;
    }
    .hero {
        padding: .85rem 1rem;
        border-radius: 12px;
    }
    .hero h1 {font-size: 1.45rem;}
    .hero p {font-size: .88rem;}
    [data-testid="stVerticalBlock"] {gap: .4rem;}
    hr {margin: .2rem 0 !important;}
    [data-testid="stHorizontalBlock"] {gap: .55rem !important;}
    [data-testid="stImage"] img {
        max-height: 155px;
        object-fit: contain;
    }
    /* Keep featured categories side-by-side on narrow screens instead of
       Streamlit stacking each column into a long single-column list. */
    .st-key-featured_category_grid [data-testid="stHorizontalBlock"] {
        display: grid !important;
        grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
        gap: .5rem !important;
        align-items: stretch;
    }
    .st-key-featured_category_grid [data-testid="stHorizontalBlock"] > div {
        width: auto !important;
        min-width: 0 !important;
        max-width: none !important;
        flex: initial !important;
    }
    .st-key-featured_category_grid [data-testid="stVerticalBlockBorderWrapper"] {
        padding: .4rem !important;
    }
    .st-key-featured_category_grid [data-testid="stImage"] img {
        height: 105px !important;
        object-fit: cover !important;
    }
    .st-key-featured_category_grid [data-testid="stButton"] button {
        min-height: 2rem !important;
        padding: .2rem !important;
        font-size: .78rem !important;
    }
    /* Discover cards show category photos in a compact two-column mobile grid. */
    .st-key-mobile_discover_grid [data-testid="stHorizontalBlock"] {
        display: grid !important;
        grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
        gap: .6rem !important;
        align-items: stretch;
    }
    .st-key-mobile_discover_grid [data-testid="stHorizontalBlock"] > div {
        width: auto !important;
        min-width: 0 !important;
        max-width: none !important;
        flex: initial !important;
    }
    .st-key-mobile_discover_grid [data-testid="stVerticalBlockBorderWrapper"] {
        padding: .45rem !important;
    }
    .st-key-mobile_discover_grid [data-testid="stImage"] img {
        height: 112px !important;
        object-fit: cover !important;
        border-radius: 8px;
    }
    .st-key-mobile_discover_grid [data-testid="stMarkdownContainer"] p {
        font-size: .88rem !important;
        margin: .2rem 0 .35rem !important;
    }
    .st-key-mobile_discover_grid [data-testid="stButton"] button {
        min-height: 2.1rem !important;
        font-size: .76rem !important;
        padding: .2rem !important;
    }
    /* Product results become a compact two-column grid on phones only. */
    .st-key-product_cards_grid [data-testid="stHorizontalBlock"] {
        display: grid !important;
        grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
        gap: .55rem !important;
        align-items: stretch;
    }
    .st-key-product_cards_grid [data-testid="stHorizontalBlock"] > div {
        width: auto !important;
        min-width: 0 !important;
        max-width: none !important;
        flex: initial !important;
    }
    .st-key-product_cards_grid [data-testid="stVerticalBlockBorderWrapper"] {
        padding: .55rem !important;
    }
    .st-key-product_cards_grid h3 {
        font-size: 1.05rem !important;
        margin: .25rem 0 !important;
    }
    .st-key-product_cards_grid [data-testid="stCaptionContainer"] {
        font-size: .76rem !important;
        line-height: 1.25 !important;
    }
    .st-key-product_cards_grid [data-testid="stImage"] img {
        max-height: 125px !important;
        object-fit: contain !important;
    }
    .st-key-product_cards_grid [data-testid="stButton"] button,
    .st-key-product_cards_grid [data-testid="stLinkButton"] a {
        font-size: .78rem !important;
        min-height: 2.2rem !important;
        padding: .25rem !important;
    }
    [data-testid="stButton"] button,
    [data-testid="stLinkButton"] a,
    [data-testid="stFormSubmitButton"] button {
        min-height: 2.45rem;
        padding: .35rem .55rem;
        white-space: normal;
    }
    h1, h2, h3 {line-height: 1.2 !important;}
    [data-testid="stExpander"] summary {font-size: .95rem;}
}
</style>
<div class="hero"><h1>🛍️ PriceWise</h1><p>Discover products from shopping websites. Compare offers and shop smarter.</p></div>
""".replace("__PAGE_BG__", page_bg).replace("__TEXT_COLOR__", text_color).replace("__PANEL_BG__", panel_bg).replace("__MUTED_COLOR__", muted_color).replace("__BORDER_COLOR__", border_color).replace("__BUTTON_BG__", button_bg).replace("__BUTTON_HOVER__", button_hover).replace("__SUCCESS_BG__", success_bg).replace("__SUCCESS_TEXT__", success_text).replace("__SUCCESS_BORDER__", success_border), unsafe_allow_html=True)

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


def numeric_value(value):
    """Parse a numeric rating/review count supplied by the shopping provider."""
    if isinstance(value, (int, float)):
        return float(value)
    cleaned = re.sub(r"[^0-9.]", "", str(value or "").replace(",", ""))
    try:
        return float(cleaned) if cleaned else None
    except ValueError:
        return None


def is_electronics_query(query):
    terms = (
        "phone", "iphone", "smartphone", "mobile", "laptop", "computer",
        "tablet", "ipad", "headphone", "earbud", "earphone", "watch",
        "tv", "television", "monitor", "camera", "speaker", "processor",
        "gpu", "graphics card", "keyboard", "mouse", "ssd", "electronics",
    )
    lowered = str(query or "").lower()
    return any(term in lowered for term in terms)


def title_similarity(left, right):
    left_words = set(re.findall(r"[a-z0-9]+", str(left or "").lower()))
    right_words = set(re.findall(r"[a-z0-9]+", str(right or "").lower()))
    if not left_words or not right_words:
        return 0.0
    return len(left_words & right_words) / max(1, len(left_words | right_words))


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


TRUSTED_STORE_DOMAINS = {
    "amazon.in": "Amazon India", "flipkart.com": "Flipkart",
    "croma.com": "Croma", "reliancedigital.in": "Reliance Digital",
    "vijaysales.com": "Vijay Sales", "apple.com": "Apple",
    "tatacliq.com": "Tata CLiQ", "myntra.com": "Myntra",
    "ajio.com": "AJIO", "nykaa.com": "Nykaa",
    "bigbasket.com": "BigBasket", "jiomart.com": "JioMart",
    "blinkit.com": "Blinkit", "zepto.com": "Zepto",
    "decathlon.in": "Decathlon", "firstcry.com": "FirstCry",
    "meesho.com": "Meesho", "snapdeal.com": "Snapdeal",
    "pepperfry.com": "Pepperfry", "ikea.com": "IKEA",
    "boat-lifestyle.com": "boAt", "samsung.com": "Samsung",
    "mi.com": "Xiaomi", "oneplus.in": "OnePlus",
}


def identify_store(source, url, domain=None):
    """Match known retailers using SearchApi's seller/domain fields or URL host."""
    source_lower = re.sub(r"[^a-z0-9]", "", str(source or "").lower())
    domain_lower = re.sub(r"[^a-z0-9.]", "", str(domain or "").lower()).removeprefix("www.")
    host = (urlparse(str(url)).hostname or "").lower().removeprefix("www.")

    for retailer_domain, display_name in TRUSTED_STORE_DOMAINS.items():
        domain_name = retailer_domain.split(".")[0].lower()
        display_key = re.sub(r"[^a-z0-9]", "", display_name.lower())
        retailer_key = re.sub(r"[^a-z0-9]", "", retailer_domain.lower())
        if source_lower and (
            display_key in source_lower
            or domain_name in source_lower
            or retailer_key in source_lower
        ):
            return display_name
        if domain_lower and (domain_lower == retailer_domain or domain_lower.endswith("." + retailer_domain)):
            return display_name
        if host and (host == retailer_domain or host.endswith("." + retailer_domain)):
            return display_name
    return None


def seller_display_name(item):
    """Return seller details when supplied; never invent a verification claim."""
    seller = item.get("seller")
    name = (
        seller.get("name") if isinstance(seller, dict)
        else seller or item.get("seller_name") or item.get("merchant_name")
    )
    return str(name).strip() if name and str(name).strip() else "Seller details unavailable"


def is_suspicious_offer(query, title, price):
    if price is None or price <= 0:
        return True
    text = (str(query) + " " + str(title)).lower()
    # Conservative minimums for listings presented as complete phones.
    # These intentionally reject implausibly cheap offers like ₹699 or ₹7,999
    # for an iPhone 16 Pro; accessories should not be treated as the phone.
    if "iphone" in text and price < 25000:
        return True
    if any(term in text for term in ("galaxy s", "pixel", "oneplus")) and price < 10000:
        return True
    if any(term in text for term in ("smartphone", "mobile phone")) and price < 3000:
        return True
    return False


@st.cache_data(ttl=600, show_spinner=False)
def fetch_shopping_results(query, api_key, provider, page=1):
    # Normalize common brand/model spacing so "i phone 16" searches as "iPhone 16".
    search_query = re.sub(r"\bi\s+phone\b", "iphone", str(query), flags=re.IGNORECASE)
    endpoint = "https://www.searchapi.io/api/v1/search" if provider == "searchapi" else "https://serpapi.com/search.json"
    request_params = {
        "engine": "google_shopping",
        "q": search_query,
        "gl": "in",
        "hl": "en",
        "api_key": api_key,
    }
    if provider == "searchapi":
        request_params["page"] = page
    response = requests.get(
        endpoint,
        params=request_params,
        timeout=25,
    )
    response.raise_for_status()
    payload = response.json()
    if payload.get("error"):
        raise RuntimeError(payload["error"])
    rows = []
    shopping_items = payload.get("shopping_results", [])
    rejected_unknown_store = 0
    rejected_missing_link = 0
    rejected_suspicious_price = 0
    for item in shopping_items:
        # Include offers from recognised shopping platforms even when the
        # aggregator does not expose the marketplace's individual seller-verification
        # flag. Unknown platforms remain excluded; never label these sellers verified.
        # SearchApi's current Google Shopping schema uses 'seller' and
        # 'domain' for the merchant. 'source' is not consistently present.
        # Standard shopping_results often provide Google product/offer links,
        # while shopping_ads may provide direct merchant links.
        candidate_urls = (
            item.get("link"),
            item.get("offers_link"),
            item.get("product_link"),
        )
        url = next(
            (candidate for candidate in candidate_urls
             if candidate and str(candidate).startswith(("https://", "http://"))),
            None,
        )
        store = identify_store(
            item.get("seller") or item.get("source"),
            url,
            item.get("domain"),
        )
        if not store:
            rejected_unknown_store += 1
            continue
        if not url:
            rejected_missing_link += 1
            continue
        price = numeric_price(item)
        title = item.get("title", "Product")

        # SearchApi can return Google Shopping/product-page URLs rather than
        # merchant URLs. Never send a "View product" click back to Google:
        # route that offer to the matching retailer's own search page instead.
        link_host = (urlparse(url).hostname or "").lower().removeprefix("www.")
        if link_host == "google.com" or link_host.endswith(".google.com") or link_host.startswith("google."):
            merchant_url = retailer_product_url(store, title)
            if merchant_url:
                url = merchant_url
        # Keep a valid marketplace listing even if the aggregator omits a
        # parseable price; display it as unavailable rather than dropping it.
        # Still reject zero/negative prices and implausibly cheap phone offers.
        if price is not None and is_suspicious_offer(query, title, price):
            rejected_suspicious_price += 1
            continue
        rows.append({
            "title": title,
            "store": store,
            "seller": seller_display_name(item),
            "price": price,
            "display_price": item.get("price", "Price unavailable"),
            "rating": item.get("rating"),
            "reviews": item.get("reviews"),
            "delivery": item.get("delivery", ""),
            "url": url,
            "thumbnail": item.get("thumbnail") or item.get("image"),
        })
    rows.sort(key=lambda row: row["price"] if row["price"] is not None else float("inf"))
    return rows


@st.cache_data(ttl=600, show_spinner=False)
def fetch_smart_alternatives(query, api_key, provider, budget, baseline_rating, original_titles):
    """Find lower/equal-priced alternatives for any product category using provider-supplied ratings."""
    candidates = fetch_shopping_results("best alternatives to " + query + " India", api_key, provider)
    picked = []
    for item in candidates:
        price = item.get("price")
        rating = numeric_value(item.get("rating"))
        if price is None or price > budget or rating is None:
            continue
        if any(title_similarity(item.get("title"), title) >= 0.60 for title in original_titles):
            continue
        if baseline_rating is not None and rating <= baseline_rating:
            continue
        picked.append(item)
    picked.sort(
        key=lambda item: (
            numeric_value(item.get("rating")) or 0,
            numeric_value(item.get("reviews")) or 0,
            -(item.get("price") or 0),
        ),
        reverse=True,
    )
    return picked[:6]


def show_alternative_value(item, baseline_price, baseline_rating=None):
    """Explain value using only facts actually returned by the shopping provider."""
    price = item.get("price")
    rating = numeric_value(item.get("rating"))
    reviews = numeric_value(item.get("reviews"))
    title = str(item.get("title", "This product"))
    savings = (baseline_price - price) if price is not None and baseline_price is not None else None

    with st.expander("💡 Why this alternative is worth considering"):
        st.markdown("**What the listing tells us**")
        if savings is not None and savings > 0:
            st.write("• Costs ₹{:,.0f} less than the lowest listed price of the searched product ({:.1f}% lower).".format(savings, (savings / baseline_price) * 100))
        elif price is not None:
            st.write("• Listed at ₹{:,.0f}; compare its specifications and included features with the original.".format(price))
        if rating is not None:
            rating_note = "higher than the searched listings' available rating benchmark" if baseline_rating is not None and rating > baseline_rating else "provider-supplied customer rating"
            st.write("• Customer rating: {:.1f}/5 ({})".format(rating, rating_note))
        else:
            st.write("• No usable customer rating was supplied for this listing.")
        if reviews is not None:
            st.write("• Review count shown by the shopping provider: {:,.0f}.".format(reviews))
        if item.get("delivery"):
            st.write("• Delivery information: {}.".format(item["delivery"]))
        st.markdown("**Check before buying**")
        st.write("Confirm the exact model, size/variant, technical specifications, warranty, return policy and seller details on the retailer's page. PriceWise only shows qualities supported by the listing data; it does not infer unlisted features from the product name.")


def fetch_multiple_shopping_pages(query, api_key, provider, page_count):
    """Fetch real provider pages and remove duplicate listings without weakening quality checks."""
    combined = []
    seen = set()
    # SearchApi documents Google Shopping page pagination. SerpApi currently
    # documents that Google Shopping offset pagination is ignored, so do not
    # pretend that repeated SerpApi requests provide additional pages.
    if provider != "searchapi":
        page_count = 1
    for page_number in range(1, page_count + 1):
        try:
            page_items = fetch_shopping_results(query, api_key, provider, page=page_number)
        except RuntimeError as exc:
            # SearchApi may return an empty-page error even when later pages exist.
            if "didn't return any results" in str(exc).lower() or "no results" in str(exc).lower():
                continue
            raise
        for item in page_items:
            identity = (
                re.sub(r"[^a-z0-9]+", " ", str(item.get("title", "")).lower()).strip(),
                str(item.get("store", "")).lower(),
                str(item.get("url", "")).lower(),
            )
            if identity not in seen:
                seen.add(identity)
                combined.append(item)
    combined.sort(key=lambda row: row["price"] if row["price"] is not None else float("inf"))
    return combined


def retailer_links(query):
    encoded = quote_plus(query.strip())
    return [(name, pattern.format(q=encoded), category) for name, pattern, category in RETAILERS]


def retailer_product_url(store, title):
    """Build a retailer-specific search URL when Google only supplies a Google link."""
    wanted = re.sub(r"[^a-z0-9]", "", str(store or "").lower())
    for name, pattern, _category in RETAILERS:
        candidate = re.sub(r"[^a-z0-9]", "", name.lower())
        if wanted == candidate:
            return pattern.format(q=quote_plus(str(title or "").strip()))
    return ""


def show_category_images(image_urls, height=120):
    """Render one category image or a small gallery for categories with multiple photos."""
    urls = image_urls if isinstance(image_urls, (list, tuple)) else [image_urls]
    urls = [url for url in urls if url]
    if not urls:
        return
    image_columns = st.columns(len(urls), gap="small")
    for image_column, image_url in zip(image_columns, urls):
        with image_column:
            st.image(image_url, use_container_width=True)



def show_product_value(item):
    """Show a transparent buying assessment for every product card."""
    title = str(item.get("title") or "Product")
    rating = numeric_value(item.get("rating"))
    reviews = numeric_value(item.get("reviews"))
    price = item.get("price")
    # Only repeat feature/specification phrases explicitly present in the listing title.
    title_details = re.split(r"\\s*[|·•]\\s*|,\\s*", title)
    title_details = [part.strip(" -") for part in title_details[1:] if part.strip(" -")]
    with st.expander("💡 Why this product may be worth buying"):
        st.markdown("**What we can verify from this listing**")
        if title_details:
            st.write("• Details stated in the product title: " + "; ".join(title_details[:6]) + ".")
        else:
            st.write("• The provider returned the product name but no usable feature/specification details. We cannot confirm its build quality or performance from this listing alone.")
        if price is not None:
            st.write("• Listed price: ₹{:,.0f}.".format(price))
        if rating is not None:
            st.write("• Customer rating: {:.1f}/5.".format(rating))
        else:
            st.write("• No usable customer rating was supplied.")
        if reviews is not None:
            st.write("• Review count supplied by the shopping provider: {:,.0f}.".format(reviews))
        if item.get("delivery"):
            st.write("• Delivery information: {}.".format(item["delivery"]))
        st.markdown("**Before you buy**")
        st.write("Check the exact model/variant, full specifications, warranty, return policy and seller details on the retailer's page. Ratings and listing titles alone do not prove product quality.")

def show_product_cards(items, key_prefix):
    # A scoped wrapper lets mobile CSS create a compact two-column product grid
    # without changing the desktop three-column layout.
    grid_key = "product_cards_grid_" + re.sub(r"[^a-z0-9_]+", "_", str(key_prefix).lower())
    with st.container(key=grid_key):
        cards = st.columns(3)
        for index, item in enumerate(items):
            with cards[index % 3]:
                with st.container(border=True):
                    if item.get("thumbnail"):
                        st.image(item["thumbnail"], use_container_width=True)
                    st.markdown("**" + item["title"] + "**")
                    st.caption(item["store"] + " · Seller: " + item.get("seller", "Seller details unavailable"))
                    st.markdown("### " + str(item["display_price"]))
                    show_product_value(item)
                    if item.get("url"):
                        st.link_button("View product ↗", item["url"], use_container_width=True)
                    if st.button("＋ Add to cart", key="cart_" + key_prefix + "_" + str(index), use_container_width=True):
                        cart_item = {
                            "title": item.get("title", "Product"),
                            "store": item.get("store", "Marketplace"),
                            "seller": item.get("seller", "Seller details unavailable"),
                            "display_price": item.get("display_price", "Price unavailable"),
                            "url": item.get("url", ""),
                        }
                        if not any(x.get("url") == cart_item["url"] and x.get("title") == cart_item["title"] for x in st.session_state.cart):
                            st.session_state.cart.append(cart_item)
                            st.toast("Added to cart!")
                        else:
                            st.info("This product is already in your cart.")


provider, api_key = get_provider_credentials()

featured_categories = [
    ("Clothing", "trending men's women's clothing fashion India", "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=500&auto=format&fit=crop"),
    ("Food & groceries", "popular grocery food staples fruits vegetables India", "https://images.unsplash.com/photo-1542838132-92c53300491e?w=500&auto=format&fit=crop"),
    ("Electronics", "popular electronics gadgets India", "https://images.unsplash.com/photo-1498049794561-7780e7231661?w=500&auto=format&fit=crop"),
    ("Sports", "popular sports fitness equipment India", "https://images.unsplash.com/photo-1579952363873-27f3bade9f55?w=500&auto=format&fit=crop"),
    ("Mobile phones", "popular smartphones mobile phones India", "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=500&auto=format&fit=crop"),
    ("Computers", "popular laptops computers accessories India", "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=500&auto=format&fit=crop"),
    ("Shoes & accessories", "popular shoes bags accessories India", "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=500&auto=format&fit=crop"),
    ("Home & kitchen", "popular home kitchen appliances products India", "https://images.unsplash.com/photo-1556911220-e15b29be8c8f?w=500&auto=format&fit=crop"),
    ("Beauty & personal care", "popular beauty skincare personal care products India", "https://images.unsplash.com/photo-1596462502278-27bfdc403348?w=500&auto=format&fit=crop"),
    ("Toy for baby", "popular baby toys educational toys soft toys baby products India", "https://images.unsplash.com/photo-1725297951080-47e72ef3f788?auto=format&fit=crop&w=500"),
]

if "selected_category" not in st.session_state:
    st.session_state.selected_category = ""
if "pricewise_search_submitted" not in st.session_state:
    st.session_state.pricewise_search_submitted = False
if "pricewise_active_query" not in st.session_state:
    st.session_state.pricewise_active_query = ""
if "cart" not in st.session_state:
    st.session_state.cart = []
if "pricewise_pages_loaded" not in st.session_state:
    st.session_state.pricewise_pages_loaded = 1

# Mobile navigation: separate the long page into four focused screens.
with st.container(key="mobile_layout"):
    mobile_search, mobile_browse, mobile_discover, mobile_cart = st.tabs(
        ["🔎 Search", "🛍️ Browse", "✨ Discover", "🛒 Cart"]
    )

    with mobile_search:
        st.subheader("Search and compare prices")
        with st.form("mobile_product_search_form"):
            mobile_query = st.text_input(
                "What are you looking for?",
                placeholder="Phones, clothes, groceries...",
                key="mobile_pricewise_query",
            )
            mobile_search_clicked = st.form_submit_button(
                "Search prices", type="primary", use_container_width=True
            )
        if mobile_search_clicked:
            st.session_state.pricewise_active_query = mobile_query.strip()
            st.session_state.pricewise_search_submitted = bool(mobile_query.strip())
            st.session_state.pricewise_pages_loaded = 1
            st.session_state.selected_category = ""
        if st.session_state.pricewise_search_submitted and st.session_state.pricewise_active_query.strip():
            mobile_active_query = st.session_state.pricewise_active_query.strip()
            st.markdown("#### Results for: " + mobile_active_query)
            if not api_key:
                st.warning("Add your SearchApi or SerpApi key in Streamlit Secrets to load combined prices.")
            else:
                with st.spinner("Searching shopping results..."):
                    try:
                        mobile_results = fetch_multiple_shopping_pages(
                            mobile_active_query, api_key, provider, st.session_state.pricewise_pages_loaded
                        )
                        if mobile_results:
                            mobile_priced = [item for item in mobile_results if item.get("price") is not None]
                            if mobile_priced:
                                mobile_best = mobile_priced[0]
                                st.info("Lowest returned price: ₹{:,.2f} at {}. Check delivery and checkout price.".format(mobile_best["price"], mobile_best["store"]))
                            show_product_cards(mobile_results, "mobile_search")
                            if mobile_priced:
                                st.markdown("### ✨ Smart alternatives")
                                mobile_baseline_rating_values = [numeric_value(item.get("rating")) for item in mobile_results if numeric_value(item.get("rating")) is not None]
                                mobile_baseline_rating = max(mobile_baseline_rating_values) if mobile_baseline_rating_values else None
                                mobile_original_titles = [item.get("title", "") for item in mobile_results]
                                with st.spinner("Finding alternatives worth considering..."):
                                    mobile_alternatives = fetch_smart_alternatives(mobile_active_query, api_key, provider, mobile_priced[0]["price"], mobile_baseline_rating, mobile_original_titles)
                                if mobile_alternatives:
                                    st.caption("Alternative choices at or below the lowest listed price. Open each explanation to see its evidence-based value points.")
                                    show_product_cards(mobile_alternatives, "mobile_smart_alternatives")
                                    for mobile_alternative in mobile_alternatives:
                                        show_alternative_value(mobile_alternative, mobile_priced[0]["price"], mobile_baseline_rating)
                                else:
                                    st.info("No suitable rated alternative was found in the current shopping results.")
                            st.caption("Showing real listings returned by the shopping provider. More pages may contain additional offers.")
                            if provider == "searchapi" and st.session_state.pricewise_pages_loaded < 5:
                                if st.button("Load more real offers", key="mobile_load_more_offers", use_container_width=True):
                                    st.session_state.pricewise_pages_loaded += 1
                                    st.rerun()
                        else:
                            st.info("No matching listings found. Try a shorter product name.")
                    except (requests.RequestException, ValueError, RuntimeError) as exc:
                        st.error("Could not load results: {}".format(exc))
            st.markdown("#### Search directly on shopping websites")
            for retailer_name, retailer_url, _category in retailer_links(mobile_active_query):
                st.link_button(retailer_name + " ↗", retailer_url, use_container_width=True)
        else:
            st.caption("Enter a product name above to compare current offers.")

    with mobile_browse:
        st.subheader("Browse categories")
        if st.session_state.selected_category:
            selected_mobile = next((x for x in featured_categories if x[0] == st.session_state.selected_category), None)
            if st.button("← All categories", key="mobile_back_categories"):
                st.session_state.selected_category = ""
                st.rerun()
            if selected_mobile:
                st.markdown("#### " + selected_mobile[0])
                if api_key:
                    with st.spinner("Finding products..."):
                        try:
                            mobile_category_items = fetch_shopping_results(selected_mobile[1], api_key, provider)
                            if mobile_category_items:
                                show_product_cards(mobile_category_items, "mobile_category")
                            else:
                                st.info("No products found right now.")
                        except (requests.RequestException, ValueError, RuntimeError) as exc:
                            st.error("Could not load this category: {}".format(exc))
                else:
                    st.warning("Add your shopping search API key in Streamlit Secrets to load products.")
        else:
            for mobile_category_name, _mobile_category_query, mobile_image in featured_categories:
                with st.container(border=True):
                    mobile_category_col, mobile_action_col = st.columns([1, 1.4])
                    with mobile_category_col:
                        show_category_images(mobile_image)
                    with mobile_action_col:
                        st.markdown("**" + mobile_category_name + "**")
                        if st.button("Explore →", key="mobile_category_" + re.sub(r"[^a-z0-9]+", "_", mobile_category_name.lower()), use_container_width=True):
                            st.session_state.selected_category = mobile_category_name
                            st.rerun()

    with mobile_discover:
        st.subheader("Discover product ideas")
        st.caption("Choose a category to see current shopping offers.")
        with st.container(key="mobile_discover_grid"):
            discover_columns = st.columns(2)
            for discover_index, (mobile_discover_name, mobile_discover_query, mobile_discover_image) in enumerate(featured_categories):
                with discover_columns[discover_index % 2]:
                    with st.container(border=True):
                        show_category_images(mobile_discover_image)
                        st.markdown("**" + mobile_discover_name + "**")
                        if st.button("Explore ideas →", key="mobile_discover_" + re.sub(r"[^a-z0-9]+", "_", mobile_discover_name.lower()), use_container_width=True):
                            st.session_state.pricewise_active_query = mobile_discover_query
                            st.session_state.pricewise_search_submitted = True
                            st.session_state.selected_category = ""
                            st.rerun()

    with mobile_cart:
        st.subheader("My cart (" + str(len(st.session_state.cart)) + ")")
        if st.session_state.cart:
            for mobile_cart_index, mobile_cart_item in enumerate(st.session_state.cart):
                with st.container(border=True):
                    st.markdown("**" + mobile_cart_item["title"] + "**")
                    st.caption(mobile_cart_item["store"] + " · " + mobile_cart_item.get("display_price", ""))
                    if mobile_cart_item.get("url"):
                        st.link_button("View seller ↗", mobile_cart_item["url"], key="mobile_cart_view_" + str(mobile_cart_index), use_container_width=True)
                    if st.button("Remove", key="mobile_cart_remove_" + str(mobile_cart_index), use_container_width=True):
                        st.session_state.cart.pop(mobile_cart_index)
                        st.rerun()
            if st.button("Clear cart", key="mobile_clear_cart", use_container_width=True):
                st.session_state.cart = []
                st.rerun()
        else:
            st.caption("Your cart is empty. Add products from search results.")


with st.container(key="desktop_layout"):
    left_col, right_col = st.columns([1, 1.65], gap="large")
    
    with left_col:
        st.subheader("Search and compare prices")
        with st.form("product_search_form"):
            query = st.text_input(
                "What are you looking for?",
                placeholder="Phones, clothes, groceries...",
                key="pricewise_query",
            )
            search_clicked = st.form_submit_button("Search prices", type="primary", use_container_width=True)
    
        if search_clicked:
            st.session_state.pricewise_search_submitted = True
            st.session_state.selected_category = ""
            st.session_state.pricewise_active_query = query.strip()
            st.session_state.pricewise_pages_loaded = 1
    
        st.divider()
        st.markdown("#### You might find what you’re looking for here")
        st.caption("Choose a category to explore.")
    
        with st.container(key="featured_category_grid"):
            category_columns = st.columns(2)
            for index, (category_name, category_query, image_url) in enumerate(featured_categories):
                with category_columns[index % 2]:
                    with st.container(border=True):
                        st.image(image_url, use_container_width=True)
                        st.caption("**" + category_name + "**")
                        if st.button("Explore →", key="open_category_" + str(index), use_container_width=True):
                            st.session_state.selected_category = category_name
                            st.session_state.pricewise_search_submitted = False
                            st.rerun()
    
        st.divider()
        st.markdown("#### Custom product")
        st.caption("Can't find it in a category? Search for any product by name.")
        with st.form("custom_product_form"):
            custom_query = st.text_input("Enter a custom product", placeholder="e.g. Samsung Galaxy S26, school bag...")
            custom_clicked = st.form_submit_button("Find this product", use_container_width=True)
        if custom_clicked and custom_query.strip():
            st.session_state.pricewise_active_query = custom_query.strip()
            st.session_state.pricewise_search_submitted = True
            st.session_state.pricewise_pages_loaded = 1
            st.session_state.selected_category = ""
            st.rerun()
    
        with st.expander("🛒 My cart (" + str(len(st.session_state.cart)) + ")"):
            if st.session_state.cart:
                for cart_index, cart_item in enumerate(st.session_state.cart):
                    st.markdown("**" + cart_item["title"] + "**")
                    st.caption(cart_item["store"] + " · " + cart_item.get("seller", "Seller details unavailable") + " · " + cart_item["display_price"])
                    if cart_item.get("url"):
                        st.link_button("View seller ↗", cart_item["url"], key="cart_view_" + str(cart_index))
                    if st.button("Remove", key="cart_remove_" + str(cart_index)):
                        st.session_state.cart.pop(cart_index)
                        st.rerun()
                if st.button("Clear cart", key="clear_pricewise_cart"):
                    st.session_state.cart = []
                    st.rerun()
            else:
                st.caption("Your cart is empty. Add products from the results.")
    
    with right_col:
        if st.session_state.selected_category:
            selected = next((item for item in featured_categories if item[0] == st.session_state.selected_category), None)
            if selected:
                if st.button("← All categories", key="back_to_categories"):
                    st.session_state.selected_category = ""
                    st.rerun()
                st.subheader(selected[0] + " products")
                if not api_key:
                    st.warning("Live products need your SearchApi or SerpApi key in Streamlit Secrets. You can still use the search box to open retailer search links.")
                else:
                    with st.spinner("Finding products in " + selected[0].lower() + "..."):
                        try:
                            category_items = fetch_shopping_results(selected[1], api_key, provider)
                            if category_items:
                                st.caption("{} products found. Prices and availability may change.".format(len(category_items)))
                                show_product_cards(category_items, "category_" + re.sub(r"[^a-z0-9]+", "_", selected[0].lower()))
                            else:
                                st.info("No products found in this category right now. Try again later.")
                        except (requests.RequestException, ValueError, RuntimeError) as exc:
                            st.error("Could not load this category right now: {}".format(exc))
        elif st.session_state.pricewise_search_submitted and st.session_state.pricewise_active_query.strip():
            active_query = st.session_state.pricewise_active_query.strip()
            st.subheader("Results for: " + active_query)
            if not api_key:
                st.warning("Automatic combined prices need your SearchApi or SerpApi key in Streamlit Secrets. Retailer search links are available below.")
            else:
                with st.spinner("Searching shopping results..."):
                    try:
                        results = fetch_multiple_shopping_pages(
                            active_query, api_key, provider, st.session_state.pricewise_pages_loaded
                        )
                        if results:
                            priced = [item for item in results if item["price"] is not None]
                            if priced:
                                best = priced[0]
                                st.markdown(
                                    '<div style="background: ' + success_bg + '; color: ' + success_text + '; border: 2px solid ' + success_border + '; border-radius: 12px; padding: 14px 16px; font-weight: 700; line-height: 1.5;">'
                                    + 'Lowest returned price: ₹{:,.2f} at {}. Verify shipping, stock and final checkout price.'.format(best["price"], html.escape(str(best["store"])))
                                    + '</div>',
                                    unsafe_allow_html=True,
                                )
                            show_product_cards(results, "search")
                            st.caption("Showing real listings returned by the shopping provider. More pages may contain additional offers.")
                            if provider == "searchapi" and st.session_state.pricewise_pages_loaded < 5:
                                if st.button("Load more real offers", key="desktop_load_more_offers", use_container_width=True):
                                    st.session_state.pricewise_pages_loaded += 1
                                    st.rerun()
                            if priced:
                                st.markdown("### ✨ Smart alternatives")
                                st.caption("Available for electronics, clothing, groceries, sports, home products, toys and other searches. PriceWise prioritises alternatives at or below the lowest listed price with stronger provider-supplied ratings. Compare the exact variant, specifications, quality details and seller before buying.")
                                baseline_rating_values = [
                                    numeric_value(item.get("rating")) for item in results
                                    if numeric_value(item.get("rating")) is not None
                                ]
                                baseline_rating = max(baseline_rating_values) if baseline_rating_values else None
                                original_titles = [item.get("title", "") for item in results]
                                with st.spinner("Looking for better-rated alternatives in your budget..."):
                                    alternatives = fetch_smart_alternatives(
                                        active_query,
                                        api_key,
                                        provider,
                                        best["price"],
                                        baseline_rating,
                                        original_titles,
                                    )
                                if alternatives:
                                    if baseline_rating is None:
                                        st.info("The searched listings did not include usable ratings, so these are lower-priced alternatives with available ratings—not confirmed better-rated choices.")
                                    else:
                                        st.caption("Alternatives are at or below ₹{:,.2f} and have a higher provider-supplied rating than the searched listings.".format(best["price"]))
                                    show_product_cards(alternatives, "smart_alternatives")
                                    for alternative_index, alternative in enumerate(alternatives):
                                        show_alternative_value(alternative, best["price"], baseline_rating)
                                else:
                                    st.info("No suitable lower/equal-priced alternative with a usable rating was found in the current shopping results. This does not mean no alternatives exist.")
                        else:
                            st.info("The shopping provider returned no listings that PriceWise could match to a supported store and product link. Try a shorter product name, or use the retailer search links below.")
                    except requests.RequestException as exc:
                        st.error("Shopping provider request failed: {}".format(exc))
                    except (ValueError, RuntimeError) as exc:
                        st.error("Shopping search failed: {}".format(exc))
    
            st.markdown("#### Search this product on shopping websites")
            links = retailer_links(active_query)
            retailer_categories = {}
            for name, url, category in links:
                retailer_categories.setdefault(category, []).append((name, url))
            if retailer_categories:
                tabs = st.tabs(list(retailer_categories.keys()))
                for tab, (_, retailer_items) in zip(tabs, retailer_categories.items()):
                    with tab:
                        columns = st.columns(3)
                        for index, (name, url) in enumerate(retailer_items):
                            with columns[index % 3]:
                                st.link_button(name + " ↗", url, use_container_width=True)
            st.caption("Results are limited to recognised shopping platforms. Individual seller details are shown when the provider supplies them; otherwise they are marked unavailable. PriceWise does not claim a seller is verified unless the marketplace provides reliable verification data. Check seller details and return terms on the marketplace before buying.")
        else:
            st.subheader("Explore PriceWise")
            st.write("Search for a product on the left, or choose a category to see available products here.")
            st.markdown("#### A few things you can discover")
            st.caption("Explore 100 popular product ideas. Select any item to search current shopping offers.")
            discovery_groups = {
                "Electronics": [
                    "Apple iPhone 16", "Samsung Galaxy S25", "OnePlus 13", "Google Pixel 9", "iPad 10th Gen",
                    "Samsung Galaxy Tab S10", "Sony WH-1000XM5", "boAt Airdopes 141", "JBL Flip 6 Speaker", "Apple Watch Series 10",
                ],
                "Computers & accessories": [
                    "HP Pavilion Laptop", "Dell Inspiron 15", "Lenovo IdeaPad Slim 5", "MacBook Air M3", "ASUS TUF Gaming Laptop",
                    "Logitech Wireless Mouse", "Mechanical Gaming Keyboard", "Samsung  monitor", "Portable SSD 1TB", "USB-C Fast Charger",
                ],
                "Men": [
                    "Men's Casual T-Shirt", "Men's Slim Fit Jeans", "Men's Formal Shirt", "Men's Hoodie",
                    "Men's Kurta", "Men's Casual Shirt", "Men's Track Pants", "Men's Shorts",
                    "Men's Sports Jacket", "Men's Ethnic Wear", "Men's Sneakers", "Men's Formal Shoes",
                ],
                "Ladies": [
                    "Women's Kurti", "Women's Denim Jeans", "Women's Summer Dress", "Cotton Saree",
                    "Women's Leggings", "Women's Tops", "Women's Ethnic Suit", "Women's Palazzo Pants",
                    "Women's Handbag", "Women's Sandals", "Women's Sneakers", "Women's Nightwear",
                ],
                "Shoes & accessories": [
                    "Nike Running Shoes", "Adidas Sneakers", "Puma Sports Shoes", "Men's Formal Shoes", "Women's Sandals",
                    "Casual Backpack", "Laptop Backpack", "Leather Wallet", "Sunglasses", "Smart Watch Strap",
                ],
                "Food & groceries": [
                    "Basmati Rice 5kg", "Aashirvaad Atta 5kg", "Fortune Sunflower Oil 1L", "Tata Salt 1kg", "Amul Butter 500g",
                    "Almonds 500g", "Cashew Nuts 500g", "Green Tea Bags", "Peanut Butter 1kg", "Protein Oats 1kg",
                ],
                "Home & kitchen": [
                    "Prestige Pressure Cooker", "Philips Air Fryer", "Mixer Grinder 750W", "Electric Kettle", "Non-stick Cookware Set",
                    "Bedsheet Double Bed", "Memory Foam Pillow", "LED Desk Lamp", "Water Purifier", "Robot Vacuum Cleaner",
                ],
                "Beauty & personal care": [
                    "Sunscreen SPF 50", "Face Moisturizer", "Vitamin C Face Serum", "Shampoo  sachet pack", "Hair Dryer",
                    "Electric Trimmer", "Beard Grooming Kit", "Body Lotion", "Perfume for Men", "Makeup Kit",
                ],
                "Sports": [
                    "Yonex Badminton Racket", "Cricket Bat", "Cricket Kit with Pads and Gloves", "Football Size 5",
                    "Cosco Basketball", "Volleyball", "Tennis Racket", "Table Tennis Bat Set", "Yoga Mat",
                    "Adjustable Dumbbells", "Resistance Bands Set", "Treadmill for Home", "Cycling Helmet",
                    "Skipping Rope", "Sports Shoes", "Gym Gloves", "Sports Water Bottle", "Football Goalkeeper Gloves",
                ],
                "Books & stationery": [
                    "NCERT Class 10 Science", "Competitive Exam Books", "Oxford English Dictionary", "A4 Notebook Pack", "Gel Pen Set",
                    "Scientific Calculator", "School Backpack", "Drawing Colour Pencils", "Sticky Notes Pack", "Desk Organizer",
                ],
                "Toy for baby": [
                    "Baby Activity Play Gym", "Soft Toy Teddy Bear", "Stacking Rings for Babies", "Baby Rattle Set",
                    "Musical Crib Mobile", "Baby Teether Toys", "Sensory Play Mat", "Baby Bath Toys",
                    "Shape Sorter for Toddlers", "Push and Pull Learning Toy",
                ],
            }
            discovery_images = {
                "Electronics": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=900&auto=format&fit=crop",
                "Computers & accessories": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=900&auto=format&fit=crop",
                "Men": "https://images.unsplash.com/photo-1617114919297-3c8ddb01f599?w=900&auto=format&fit=crop",
                "Ladies": "https://images.unsplash.com/photo-1490481651871-ab68de25d43d?w=900&auto=format&fit=crop",
                "Shoes & accessories": "https://images.unsplash.com/photo-1543163521-1bf539c55dd2?w=900&auto=format&fit=crop",
                "Food & groceries": "https://images.unsplash.com/photo-1540420773420-3366772f4999?w=900&auto=format&fit=crop",
                "Home & kitchen": "https://images.unsplash.com/photo-1556911220-bff31c812dba?w=900&auto=format&fit=crop",
                "Beauty & personal care": "https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?w=900&auto=format&fit=crop",
                "Sports": "https://images.unsplash.com/photo-1531415074968-036ba1b575da?w=900&auto=format&fit=crop",
                "Books & stationery": "https://images.unsplash.com/photo-1507842217343-583bb7270b66?w=900&auto=format&fit=crop",
                "Toy for baby": "https://images.unsplash.com/photo-1596461404969-9ae70f2830c1?w=900&auto=format&fit=crop",
            }
            discovery_columns = st.columns(2)
            for group_index, (group_name, group_items) in enumerate(discovery_groups.items()):
                with discovery_columns[group_index % 2]:
                    with st.container(border=True):
                        show_category_images(discovery_images[group_name])
                        st.markdown("**" + group_name + "**")
                        with st.expander(str(len(group_items)) + " product ideas", expanded=False):
                            for item_index, product_idea in enumerate(group_items):
                                if st.button(product_idea, key="discover_" + str(len(group_name)) + "_" + str(item_index) + "_" + product_idea, use_container_width=True):
                                    st.session_state.pricewise_active_query = product_idea
                                    st.session_state.pricewise_search_submitted = True
                                    st.session_state.selected_category = ""
                                    st.rerun()
            st.caption("These are product search suggestions, not preloaded stock or guaranteed prices. Select one to fetch current shopping results.");


with st.expander("How coverage works"):
    st.write("PriceWise uses SearchApi's Google Shopping results when configured, with SerpApi supported as a fallback. Retailer links are search shortcuts. Featured listings and combined prices depend on provider indexing, retailer access, location and availability. No service can guarantee every product on every shopping app. Direct retailer APIs and approved feeds can be added individually.")

st.markdown("---")
st.caption("PriceWise · Product discovery and price comparison · India")
