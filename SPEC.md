# Art Collection Explorer and Personal Exhibition Planner

## 1. System Description

This project helps users explore paintings and prints from the Metropolitan Museum of Art (The Met). It takes a CSV collection and user-entered search criteria as input and returns matching artworks in their original collection order. The Streamlit interface has three sections:

- **Explore Artworks:** search by artist, title words and classification, with additional culture and untitled-work filters. Browse nine results per page, inspect metadata, view available images, and compare search times.
- **Compare Artworks:** select at least two distinct works and compare their metadata in a table.
- **My Exhibition:** add and remove works, prevent duplicate selections, and view counts by classification and artist.

Selections are stored for the current browser session, not permanently. The application does not recommend works or provide access to every object in the museum.

## 2. Data Contract

### Collection metadata

Source: [The Met Open Access repository](https://github.com/metmuseum/openaccess), `MetObjects.csv`, stored locally at `data/MetObjects.csv`. The loader expects a comma-separated file with a header, readable using UTF-8 (including an optional byte-order mark).

| CSV field | Artwork attribute | Processing |
|---|---|---|
| Object ID | object_id | Convert to a positive integer; skip invalid IDs. |
| Title | title | Strip surrounding whitespace; use `Untitled` if empty. |
| Artist Display Name | artist | Strip whitespace; retain missing values as empty strings. |
| Classification | classification | Strip whitespace; retain only exact `Paintings` and `Prints` values. |
| Object Date | object_date | Retain the cleaned text rather than guessing a numeric year. |
| Medium | medium | Strip whitespace; use an empty string if missing. |
| Culture | culture | Strip whitespace; use an empty string if missing. |
| Link Resource | object_url | Strip whitespace; use an empty string if missing. |

All eight column names must be present. Optional text values may be missing even though their columns are required. The loader keeps the first valid record for each ID and preserves source order. It does not modify the CSV, translate titles, infer missing metadata, or verify the historical accuracy of museum records. Unknown artists are labeled `Unknown artist` when displayed. Artwork objects are immutable and validate positive integer IDs, supported classifications, nonempty titles and trimmed text.

The December 12, 2026 local run loaded 101,553 eligible records: 9,448 paintings and 92,105 prints. The source is updated over time, so these counts are observations rather than guaranteed totals.

### Optional images

Source: [The Met Collection API](https://metmuseum.github.io/), object endpoint `/public/collection/v1/objects/{object_id}`. The application uses the CSV object ID to request JSON metadata. It checks `isPublicDomain` and uses `primaryImageSmall`, falling back to `primaryImage`, when an HTTPS image URL is available. Image URLs are cached for one hour (up to 2,048 entries). Missing images and handled request errors result in an unavailable-image message. Images can be disabled; metadata search does not require this API. Network availability and image completeness are not guaranteed.

## 3. DS&A Decision

I chose dictionary-based inverted indexes with sets of artwork IDs as posting lists. Separate dictionaries map artist words, title words and classifications to matching IDs. Additional dictionaries map IDs to artworks and original positions. The alternative is a linear scan of the artwork list for each query.

Both methods use the same matching rules: Unicode word tokens from `re.findall(r"\w+", text.casefold())`, all requested words required within their respective fields, and case-insensitive exact classification matching after trimming. Blank or tokenless queries impose no word constraint. This is not substring or phrase search. Indexed search sorts posting lists by size, copies the smallest set, intersects the remaining sets and sorts matching IDs by original position. Copying prevents a query from changing the stored index. Culture and untitled filters are applied identically to both methods after the core search.

### Complexity

Let n be the number of loaded artworks, L the total text length of indexed artist and title fields, P the total number of distinct per-record token postings (including classification), q the number of query tokens plus any classification constraint, Q the query text length, s the smallest posting size, and k the number of returned records. Hash operations are expected average-case; the bounds below assume ordinary hash behavior.

| Operation | Linear scan | Indexed search |
|---|---|---|
| Prepare search structure | O(1) beyond loaded list | O(n + L + P) expected time |
| Additional persistent storage | O(1) beyond loaded list | O(n + P + vocabulary text size) |
| Constrained query | O(Q + n + L + nq) conservative bound | O(Q + q log q + qs + k log k + k) expected upper bound |
| Query without constraints | O(n + Q) | O(n + Q) |
| Return results | O(k) list storage | O(k) list storage, plus temporary posting/intersection storage O(q + s) |
| Secondary UI filters | O(k) | O(k) |

With bounded field lengths and a fixed query, the linear scan is O(n). The indexed approach avoids scanning the full collection for selective queries, but sorting results and returning many matches still costs time. Index construction and storage are worthwhile for repeated searches, not necessarily for one query. The loader itself scans the CSV once and uses a set for expected constant-time duplicate checks. Exhibition add/remove are expected O(1); listing, summary and metadata comparison are O(e) for e selected works (assuming bounded metadata and ordinary hash operations).

### Measured performance

The benchmark (`python3 -m src.benchmark`) runs each query five times, reports median query times, and checks ordered ID equality on each repetition. The local December 12 run used 101,553 artworks and built the index in 394.15 ms.

| Query | Matches | Linear (ms) | Indexed (ms) | Speedup |
|---|---:|---:|---:|---:|
| Artist: Monet | 42 | 79.195 | 0.010 | 8122.61x |
| Title: landscape | 1,746 | 134.089 | 0.391 | 342.90x |
| Title: landscape; classification: Prints | 1,251 | 134.361 | 0.428 | 313.71x |
| Classification: Paintings | 9,448 | 4.726 | 0.727 | 6.50x |
| Title: zzzznomatchzzzz | 0 | 133.882 | 0.009 | 14945.55x |

All five queries returned identical ordered IDs. Ratios were calculated before rounding the displayed timings. The timings exclude index construction and image requests; they are machine- and dataset-specific. For one Monet query, scanning took about 79 ms versus roughly 394 ms to build the index alone. For repeated selective queries the construction cost can be amortized. A broad query such as Paintings has a smaller speedup because many records must be returned. The benchmark does not measure memory usage or establish correctness for every possible query.

## 4. Falsification Line

If any artist, title and classification query on a valid collection returns a different ordered list of artwork IDs from indexed search than from linear search, the system fails its search specification.

The parameterized `test_search_matches_expected` in `tests/test_search.py` checks both implementations against independently specified IDs as well as against each other. In particular, the combined Claude Monet / river landscape / Prints query must return only ID 10; using a union instead of an intersection would fail this case. The fixture also checks source order, whole-word matching and empty results. Run `python3 -m pytest -v tests/test_search.py` to see these checks. These finite tests do not prove correctness for all inputs, nor do they test external image availability or every browser interaction.
