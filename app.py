"""Streamlit interface for exploring the Met collection."""
from collections import Counter
from html import escape
from time import perf_counter
from urllib.request import Request, urlopen
import json

import streamlit as st
import streamlit.components.v1 as components

from src.data_loader import load_artworks
from src.exhibition import Exhibition, compare_artworks
from src.search import ArtworkIndex, linear_search

GALLERY_HTML = r"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>
*{box-sizing:border-box}html,body{margin:0;background:#171715;color:#f5eee2;font-family:Arial,sans-serif}button,a{font:inherit}button{cursor:pointer;color:inherit;background:transparent;border:1px solid #6d675c;border-radius:4px;padding:12px 18px}button:disabled{opacity:.3;cursor:default}button:focus-visible,a:focus-visible{outline:2px solid #d9bc80;outline-offset:3px}a{color:#d9bc80}.gallery{min-height:780px;padding:28px 4%;display:flex;flex-direction:column;background:radial-gradient(ellipse at 35% 42%,#34312b 0%,#171715 65%)}header,footer{display:flex;justify-content:space-between;align-items:center;gap:16px}.eyebrow{font-size:11px;letter-spacing:3px;text-transform:uppercase;color:#c5ad80}header h1{font:normal 29px Georgia,serif;margin:8px 0}.stage{flex:1;display:grid;grid-template-columns:minmax(0,2.5fr) minmax(230px,1fr);align-items:center;gap:5%;padding:32px 0}.art{height:510px;display:flex;align-items:center;justify-content:center;min-width:0}.art img{max-width:100%;max-height:100%;object-fit:contain;box-shadow:0 12px 40px #0009;border:5px solid #b19a70}.missing{color:#bcb4a4;text-align:center}.info{border-left:1px solid #5b5549;padding-left:24px;min-width:0}.info h2{font:normal clamp(24px,3vw,40px)/1.15 Georgia,serif;margin:16px 0;overflow-wrap:anywhere}.artist{font-size:18px;color:#decba8}.meta{font-size:14px;line-height:1.65;color:#c6bfb3;white-space:pre-line;overflow-wrap:anywhere}.controls{display:flex;gap:10px;align-items:center}.progress{font-size:13px;color:#bdb4a4}.track{height:2px;background:#4f4a41;margin-top:18px}.bar{height:100%;background:#d9bc80;transition:width .2s}#gallery:fullscreen{height:100%;overflow:auto}.hint{font-size:12px;color:#a59d8f} @media(max-width:760px){.stage{grid-template-columns:1fr;gap:20px}.art{height:320px}.info{border-left:0;padding-left:0}footer{flex-wrap:wrap}.gallery{min-height:780px}}
.music-tools{display:flex;align-items:center;gap:10px;flex-wrap:wrap;justify-content:flex-end}.music-tools input{width:85px;accent-color:#d9bc80}.music-credit{font-size:11px;color:#a59d8f;line-height:1.5}.music-credit a{color:inherit} @media(max-width:760px){header{flex-wrap:wrap}}
</style></head><body><main class="gallery" id="gallery" tabindex="0"><header><div><div class="eyebrow">The Met · Open Access</div><h1>My Virtual Exhibition</h1></div><div><div class="music-tools"><button id="music-toggle" type="button" aria-pressed="false">♫ Play music</button><label class="hint" for="music-volume">Volume</label><input id="music-volume" type="range" min="0" max="100" value="25" aria-label="Music volume"><button id="fullscreen" type="button">Full screen ⛶</button></div><div class="music-credit">Clair de Lune — Claude Debussy · Piano: Laurens Goedhart (2011) · <a href="https://commons.wikimedia.org/wiki/File:Clair_de_lune_(Claude_Debussy)_Suite_bergamasque.ogg" target="_blank" rel="noopener noreferrer">Source</a> · <a href="https://creativecommons.org/licenses/by/3.0/" target="_blank" rel="noopener noreferrer">CC BY 3.0</a> · Unmodified recording</div><div id="music-status" class="hint" role="status"></div></div></header><audio id="bgm" loop preload="none" src="https://upload.wikimedia.org/wikipedia/commons/b/be/Clair_de_lune_%28Claude_Debussy%29_Suite_bergamasque.ogg"></audio><section class="stage"><div class="art"><img id="image" alt="" hidden><div id="missing" class="missing" hidden>Image unavailable<br><small>Artwork information is still available.</small></div></div><div class="info"><div class="eyebrow" id="category"></div><h2 id="title"></h2><div class="artist" id="artist"></div><p class="meta" id="meta"></p><a id="link" target="_blank" rel="noopener noreferrer">View at The Met ↗</a></div></section><footer><div><div class="progress" id="counter" aria-live="polite"></div><div class="hint" id="hint">Use ← and → to explore the exhibition</div></div><div class="controls"><button id="prev" type="button">← Previous</button><button id="next" type="button">Next →</button></div></footer><div class="track"><div class="bar" id="bar"></div></div></main><script>
const works=__ARTWORKS__;let position=0;const el=id=>document.getElementById(id);function render(){const w=works[position];el('title').textContent=w.title;el('artist').textContent=w.artist;el('category').textContent=w.category;el('meta').textContent=[w.date,w.medium,w.culture].filter(Boolean).join('\n');el('link').href=w.url;const img=el('image');img.hidden=true;el('missing').hidden=!!w.image;img.alt=w.title;img.onload=()=>{img.hidden=false;el('missing').hidden=true};img.onerror=()=>{img.hidden=true;el('missing').hidden=false};if(w.image){img.src=w.image;if(img.complete&&img.naturalWidth){img.hidden=false;el('missing').hidden=true}}else{img.removeAttribute('src')}el('counter').textContent=`Artwork ${position+1} / ${works.length}`;el('bar').style.width=`${(position+1)/works.length*100}%`;el('prev').disabled=position===0;el('next').disabled=position===works.length-1}function move(n){position=Math.max(0,Math.min(works.length-1,position+n));render()}el('prev').onclick=()=>move(-1);el('next').onclick=()=>move(1);document.addEventListener('keydown',e=>{if(e.target instanceof HTMLInputElement || e.target instanceof HTMLButtonElement || e.target instanceof HTMLAnchorElement)return;if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();move(e.key==='ArrowLeft'?-1:1)}});el('fullscreen').onclick=async()=>{try{if(document.fullscreenElement){await document.exitFullscreen()}else if(el('gallery').requestFullscreen){await el('gallery').requestFullscreen()}else{throw Error('Unavailable')}}catch(e){el('hint').textContent='Full screen is unavailable here. Use your browser’s full screen mode.'}};document.addEventListener('fullscreenchange',()=>{el('fullscreen').textContent=document.fullscreenElement?'Exit full screen':'Full screen ⛶'});render();
const bgm=el('bgm'), musicToggle=el('music-toggle'), volume=el('music-volume'), musicStatus=el('music-status');
bgm.volume=Number(volume.value)/100;
function updateMusic(){musicToggle.textContent=bgm.paused?'♫ Play music':'Ⅱ Pause music';musicToggle.setAttribute('aria-pressed',String(!bgm.paused));}
async function playMusic(){try{await bgm.play();musicStatus.textContent='';}catch(e){musicStatus.textContent=e.name==='NotAllowedError'?'Click Play music to start.':'Music unavailable. You can still browse the exhibition.';}updateMusic();}
musicToggle.onclick=()=>{if(bgm.paused){playMusic()}else{bgm.pause()}};
volume.oninput=()=>{bgm.volume=Number(volume.value)/100};
bgm.addEventListener('play',updateMusic);bgm.addEventListener('pause',updateMusic);bgm.addEventListener('error',()=>{musicStatus.textContent='Music unavailable. You can still browse the exhibition.';updateMusic()});
window.addEventListener('pagehide',()=>bgm.pause());
// Browsers may block playback until the visitor clicks the music button.
playMusic();
</script></body></html>"""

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
def image_url(object_id, full_size=False):
    """Fetch a public-domain thumbnail from the Met API, if available."""
    url = f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{object_id}"
    try:
        request = Request(url, headers={"User-Agent": "SI507-ArtCollectionExplorer/1.0"})
        with urlopen(request, timeout=2) as response:
            data = json.load(response)
        if data.get("isPublicDomain"):
            image = ((data.get("primaryImage") or data.get("primaryImageSmall"))
                     if full_size else (data.get("primaryImageSmall") or data.get("primaryImage"))) or ""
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
    selected = st.multiselect("Works to compare", ids,
                              key="comparison_selection", on_change=sync_comparison,
                              format_func=lambda i: artwork_label(by_id[i]))
    collected_ids = {a.object_id for a in exhibition.artworks()}
    if len(selected) >= 2:
        for offset in range(0, len(selected), 3):
            current = selected[offset:offset + 3]
            for column, object_id in zip(st.columns(len(current)), current):
                artwork = by_id[object_id]
                with column:
                    with st.container(border=True):
                        show_image(artwork)
                        show_card_heading(artwork, include_date=True)
                        st.caption(artwork.classification)
                        with st.expander("Artwork details"):
                            show_details(artwork)
                        collected = object_id in collected_ids
                        st.button("In your exhibition" if collected else "Add to exhibition",
                                  key=f"compare_exhibit_{object_id}", disabled=collected,
                                  on_click=exhibition.add, args=(artwork,), use_container_width=True)
        st.subheader("Artwork comparison")
        st.dataframe(compare_artworks([by_id[i] for i in selected]),
                     hide_index=True, use_container_width=True)
    else:
        st.info("Select at least two distinct artworks to compare.")
    st.button("Clear comparison list", on_click=clear_comparison)


def set_gallery(active):
    """Enter or leave the exhibition presentation without changing selections."""
    st.session_state.gallery_active = active


def virtual_exhibition(exhibition):
    """Present selected artworks in an immersive, keyboard-accessible gallery."""
    st.button("← Back to My Exhibition", on_click=set_gallery, args=(False,))
    works = exhibition.artworks()
    if not works:
        st.info("Your exhibition is empty.")
        return
    with st.spinner("Preparing your virtual exhibition..."):
        slides = [{"title": a.title, "artist": a.artist or "Unknown artist",
                   "date": a.object_date or "Date not recorded", "medium": a.medium,
                   "culture": a.culture, "category": a.classification,
                   "image": image_url(a.object_id, full_size=True),
                   "url": f"https://www.metmuseum.org/art/collection/search/{a.object_id}"}
                  for a in works]
    payload = json.dumps(slides, ensure_ascii=True).replace("<", "\\u003c")
    components.html(GALLERY_HTML.replace("__ARTWORKS__", payload), height=800, scrolling=True)


def show_exhibition(exhibition):
    """Display saved works and collection statistics."""
    st.header("My Exhibition")
    summary = exhibition.summary()
    st.metric("Artworks in your exhibition", summary["total"])
    if not summary["total"]:
        st.info("Add artworks from Explore Artworks to create your exhibition.")
        return
    st.button("Launch Virtual Exhibition →", type="primary", use_container_width=True,
              on_click=set_gallery, args=(True,))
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
    if st.session_state.get("gallery_active", False):
        st.markdown("<style>[data-testid='stSidebar'], [data-testid='stHeader'] {display:none;} .block-container {padding-top:1rem;max-width:100%;}</style>", unsafe_allow_html=True)
        virtual_exhibition(exhibition)
        return
    st.title("Art Collection Explorer")
    st.caption("The Metropolitan Museum of Art · Open Access collection")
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
