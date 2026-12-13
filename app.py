"""Streamlit interface for exploring the Met collection."""
from collections import Counter
from html import escape
from time import perf_counter
from urllib.request import Request, urlopen
import json

import streamlit as st

from src.data_loader import load_artworks
from src.exhibition import Exhibition, compare_artworks
from src.search import ArtworkIndex, linear_search

PAGE_SIZE = 9
PAGES = ("Explore Artworks", "Compare Artworks", "My Exhibition")


@st.cache_resource(show_spinner="Loading the Met collection...")
def get_collection():
    """Load the data, search index and filter options once."""
    artworks = load_artworks()
    return (artworks, ArtworkIndex(artworks), {a.object_id: a for a in artworks},
            Counter(a.classification for a in artworks),
            sorted({a.culture for a in artworks if a.culture}))


@st.cache_data(ttl=3600, max_entries=2048, show_spinner=False)
def image_url(object_id):
    """Fetch a public-domain thumbnail from the Met API, if available."""
    url = f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{object_id}"
    try:
        request = Request(url, headers={"User-Agent": "SI507-ArtCollectionExplorer/1.0"})
        with urlopen(request, timeout=2) as response:
            data = json.load(response)
        if data.get("isPublicDomain"):
            image = data.get("primaryImageSmall") or data.get("primaryImage") or ""
            if isinstance(image, str) and image.startswith("https://"):
                return image
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    return ""


def artwork_label(artwork):
    """Distinguish artworks with identical titles."""
    return f"{artwork.title} — {artwork.artist or 'Unknown artist'} (ID {artwork.object_id})"


def show_image(artwork):
    """Display a centered, cropped thumbnail in a consistent 4:3 frame."""
    if not st.session_state.get("show_images", True):
        return
    url = image_url(artwork.object_id)
    frame = (
        "position:relative;width:100%;aspect-ratio:4 / 3;overflow:hidden;"
        "border-radius:6px;background:#e9e9e9;display:flex;"
        "align-items:center;justify-content:center;color:#555;"
    )
    if url:
        image = (
            f'<img src="{escape(url, quote=True)}" alt="Artwork image unavailable" '
            'style="position:absolute;inset:0;width:100%;height:100%;'
            'object-fit:cover;object-position:center;display:block;">'
        )
    else:
        image = '<span>Image unavailable</span>'
    st.markdown(f'<div style="{frame}">{image}</div>', unsafe_allow_html=True)


def show_card_heading(artwork, include_date=False):
    """Keep card titles and metadata aligned while retaining full text in details."""
    title = escape(artwork.title, quote=True)
    artist = artwork.artist or "Unknown artist"
    if include_date:
        artist += f" · {artwork.object_date or 'Unknown date'}"
    artist = escape(artist, quote=True)
    st.markdown(
        f'<div title="{title}" style="font-weight:600;line-height:1.4;'
        'height:2.8em;overflow:hidden;display:-webkit-box;'
        f'-webkit-box-orient:vertical;-webkit-line-clamp:2;">{title}</div>'
        f'<div title="{artist}" style="font-size:0.875rem;opacity:0.7;'
        'line-height:1.4;height:1.4em;white-space:nowrap;overflow:hidden;'
        f'text-overflow:ellipsis;margin-top:0.35rem;">{artist}</div>',
        unsafe_allow_html=True,
    )


def show_details(artwork):
    """Display available artwork metadata."""
    st.write(f"**Title:** {artwork.title}")
    st.write(f"**Artist:** {artwork.artist or 'Unknown artist'}")
    st.write(f"**Classification:** {artwork.classification}")
    st.write(f"**Date:** {artwork.object_date or 'Unknown'}")
    st.write(f"**Medium:** {artwork.medium or 'Not available'}")
    st.write(f"**Culture:** {artwork.culture or 'Not available'}")
    st.caption(f"Object ID: {artwork.object_id}")
    if artwork.object_url.startswith(("https://", "http://")):
        st.link_button("View on The Met", artwork.object_url)


def add_comparison(object_id):
    """Add a unique ID to the comparison selection."""
    if object_id not in st.session_state.comparison_ids:
        st.session_state.comparison_ids.append(object_id)


def set_page(page):
    """Switch between application sections."""
    st.session_state.navigation = page


def change_result_page(delta, pages):
    """Move to an adjacent valid results page."""
    st.session_state.result_page = max(1, min(pages, st.session_state.result_page + delta))


def apply_filters(results, culture, hide_untitled):
    """Apply identical secondary filters to either search algorithm's results."""
    return [a for a in results
            if (culture is None or a.culture == culture)
            and (not hide_untitled or a.title.casefold() != "untitled")]


def explore(artworks, index, by_id, counts, cultures, exhibition):
    """Search, browse and select artworks."""
    st.header("Explore Artworks")
    a, b, c = st.columns(3)
    a.metric("Collection", f"{len(artworks):,}")
    b.metric("Paintings", f"{counts['Paintings']:,}")
    c.metric("Prints", f"{counts['Prints']:,}")
    st.caption("Search by whole words, ignoring case. All entered words must match.")
    saved = st.session_state.get("saved_query", ("", "", "", None, False))
    categories = [""] + sorted(counts)
    culture_options = [None, ""] + cultures
    with st.form("search_form"):
        left, middle, right = st.columns(3)
        artist = left.text_input("Artist", value=saved[0], placeholder="e.g. Monet")
        title = middle.text_input("Title keywords", value=saved[1], placeholder="e.g. landscape")
        category = right.selectbox("Classification", categories, index=categories.index(saved[2]),
                                   format_func=lambda v: v or "All classifications")
        left, right = st.columns(2)
        culture = left.selectbox("Culture", culture_options, index=culture_options.index(saved[3]),
                                 format_func=lambda v: "All cultures" if v is None else v or "Not recorded")
        hide = right.checkbox("Hide untitled artworks", value=saved[4])
        submitted = st.form_submit_button("Search", type="primary", use_container_width=True)
    if submitted or "result_ids" not in st.session_state:
        query = dict(artist=artist, title=title, classification=category)
        start = perf_counter()
        results = apply_filters(index.search(**query), culture, hide)
        indexed_ms = (perf_counter() - start) * 1000
        start = perf_counter()
        scanned = apply_filters(linear_search(artworks, **query), culture, hide)
        scan_ms = (perf_counter() - start) * 1000
        ids = [a.object_id for a in results]
        st.session_state.result_ids = ids
        st.session_state.search_stats = (scan_ms, indexed_ms, ids == [a.object_id for a in scanned])
        st.session_state.saved_query = (artist, title, category, culture, hide)
        st.session_state.result_page = 1
    ids = st.session_state.result_ids
    scan_ms, indexed_ms, matched = st.session_state.search_stats
    st.subheader(f"{len(ids):,} artworks found")
    left, middle, right = st.columns(3)
    left.metric("Linear scan", f"{scan_ms:.3f} ms")
    middle.metric("Indexed search", f"{indexed_ms:.3f} ms")
    right.metric("Speedup", f"{scan_ms / indexed_ms:.1f}x" if indexed_ms else "N/A")
    if matched:
        st.caption("Identical results · Single-query timings exclude index construction and image loading; include secondary filters.")
    else:
        st.error("Search methods returned different results.")
    if not ids:
        st.info("No matching artworks. Try different keywords or filters.")
        return
    pages = (len(ids) + PAGE_SIZE - 1) // PAGE_SIZE
    page = st.session_state.result_page
    start = (page - 1) * PAGE_SIZE
    st.caption(f"Showing {start + 1:,}–{min(start + PAGE_SIZE, len(ids)):,} of {len(ids):,}")
    current = ids[start:start + PAGE_SIZE]
    for offset in range(0, len(current), 3):
        for column, object_id in zip(st.columns(3), current[offset:offset + 3]):
            artwork = by_id[object_id]
            with column:
                with st.container(border=True):
                    show_image(artwork)
                    show_card_heading(artwork, include_date=True)
                    st.caption(artwork.classification)
                    with st.expander("Artwork details"):
                        show_details(artwork)
                    selected = object_id in st.session_state.comparison_ids
                    st.button("Added to comparison" if selected else "Add to comparison",
                              key=f"compare_{object_id}", disabled=selected,
                              on_click=add_comparison, args=(object_id,), use_container_width=True)
                    collected = object_id in {a.object_id for a in exhibition.artworks()}
                    st.button("In your exhibition" if collected else "Add to exhibition",
                              key=f"exhibit_{object_id}", disabled=collected,
                              on_click=exhibition.add, args=(artwork,), use_container_width=True)
    st.divider()
    left, middle, right = st.columns([1, 2, 1])
    left.button("← Previous", disabled=page == 1, on_click=change_result_page,
                args=(-1, pages), use_container_width=True)
    middle.markdown(f"<div style='text-align:center;padding:8px'>Page {page:,} of {pages:,}</div>", unsafe_allow_html=True)
    right.button("Next →", disabled=page == pages, on_click=change_result_page,
                 args=(1, pages), use_container_width=True)


def sync_comparison():
    """Persist changes to the comparison widget across navigation."""
    st.session_state.comparison_ids = list(st.session_state.comparison_selection)


def clear_comparison():
    """Clear both the saved list and its widget state."""
    st.session_state.comparison_ids = []
    st.session_state.comparison_selection = []


def comparison(by_id, exhibition):
    """Compare selected works and add them to the exhibition."""
    st.header("Compare Artworks")
    ids = st.session_state.comparison_ids

    if not ids:
        st.info("Select works on the Explore Artworks page.")
        return

    st.session_state.comparison_selection = list(ids)

    selected = st.multiselect(
        "Works to compare",
        ids,
        key="comparison_selection",
        on_change=sync_comparison,
        format_func=lambda i: artwork_label(by_id[i])
    )

    collected_ids = {
        artwork.object_id for artwork in exhibition.artworks()
    }

    if len(selected) >= 2:
        for offset in range(0, len(selected), 3):
            current = selected[offset:offset + 3]

            for column, object_id in zip(
                st.columns(len(current)), current
            ):
                artwork = by_id[object_id]

                with column:
                    with st.container(border=True):
                        show_image(artwork)
                        show_card_heading(artwork, include_date=True)
                        st.caption(artwork.classification)

                        with st.expander("Artwork details"):
                            show_details(artwork)

                        collected = object_id in collected_ids

                        st.button(
                            "In your exhibition"
                            if collected else "Add to exhibition",
                            key=f"compare_exhibit_{object_id}",
                            disabled=collected,
                            on_click=exhibition.add,
                            args=(artwork,),
                            use_container_width=True
                        )

        st.subheader("Artwork comparison")

        st.dataframe(
            compare_artworks([by_id[i] for i in selected]),
            hide_index=True,
            use_container_width=True
        )

    else:
        st.info("Select at least two distinct artworks to compare.")

    st.button(
        "Clear comparison list",
        on_click=clear_comparison
    )


def show_exhibition(exhibition):
    """Display saved works and collection statistics."""
    st.header("My Exhibition")
    summary = exhibition.summary()
    st.metric("Artworks in your exhibition", summary["total"])
    if not summary["total"]:
        st.info("Add artworks from Explore Artworks to create your exhibition.")
        return
    left, right = st.columns(2)
    with left:
        st.subheader("By classification")
        st.bar_chart([{"Classification": k, "Count": v} for k, v in summary["classifications"].items()], x="Classification", y="Count")
    with right:
        st.subheader("By artist")
        st.dataframe([{"Artist": k, "Count": v} for k, v in sorted(summary["artists"].items(), key=lambda item: (-item[1], item[0]))], hide_index=True, use_container_width=True)
    st.subheader("Selected artworks")
    works = exhibition.artworks()
    for offset in range(0, len(works), 3):
        for column, artwork in zip(st.columns(3), works[offset:offset+3]):
            with column:
                with st.container(border=True):
                    show_image(artwork)
                    show_card_heading(artwork)
                    with st.expander("Artwork details"):
                        show_details(artwork)
                    st.button("Remove from exhibition", key=f"remove_{artwork.object_id}", on_click=exhibition.remove, args=(artwork.object_id,), use_container_width=True)


def main():
    """Run the three-page application."""
    st.set_page_config(page_title="Art Collection Explorer", layout="wide")
    st.title("Art Collection Explorer")
    st.caption("The Metropolitan Museum of Art · Open Access collection")
    try:
        artworks, index, by_id, counts, cultures = get_collection()
    except (OSError, ValueError) as error:
        st.error(f"Could not load the dataset: {error}")
        st.info("Check data/MetObjects.csv and the instructions in README.md.")
        st.stop()
    if "exhibition" not in st.session_state:
        st.session_state.exhibition = Exhibition()
    if "comparison_ids" not in st.session_state:
        st.session_state.comparison_ids = []
    if "navigation" not in st.session_state:
        st.session_state.navigation = PAGES[0]
    exhibition = st.session_state.exhibition
    st.sidebar.header("Navigation")
    for page in PAGES:
        st.sidebar.button(page, key=f"nav_{page}", type="primary" if page == st.session_state.navigation else "secondary", use_container_width=True, on_click=set_page, args=(page,))
    st.sidebar.divider()
    st.sidebar.caption(f"Collection: {len(artworks):,} artworks")
    st.sidebar.caption(f"Comparison: {len(st.session_state.comparison_ids)} selected")
    st.sidebar.caption(f"Exhibition: {exhibition.summary()['total']} selected")
    st.sidebar.checkbox("Show artwork images", value=True, key="show_images")
    st.sidebar.caption("Images require internet access. Selections are kept for this browser session.")
    if st.session_state.navigation == PAGES[0]:
        explore(artworks, index, by_id, counts, cultures, exhibition)
    elif st.session_state.navigation == PAGES[1]:
        comparison(by_id, exhibition)
    else:
        show_exhibition(exhibition)


if __name__ == "__main__":
    main()
