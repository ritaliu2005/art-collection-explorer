# AI Assistance Log

## December 6, 2026 — Project setup and data inspection

**Tool:** ChatGPT

**Requested assistance:** Help writing a data inspection script, and drafting the README.

**Kept:** The CSV inspection script, and README draft. The script uses Python's csv module to display field names, count records, and summarize artwork classifications.

**Changes and verification:** I ran the script locally and checked its output. It read 503,480 records, including 92,105 classified as Prints and 9,448 as Paintings. I used the repository's existing name for the local folder. The README distinguishes completed work from planned features.

**Reason:** This establishes a working data-loading step for the check-in and documents how to reproduce it.

## December 12, 2026 — Core implementation, interface, testing and documentation

**Tool:** ChatGPT (same development conversation; stages recorded separately below).

### Artwork model and CSV loader

**Requested assistance:** Propose a development plan, and write `models.py` and `data_loader.py`.

**Kept:** The immutable Artwork dataclass, validation rules, CSV loading, text cleaning, category filtering and ID deduplication. I kept the original inspection script and the paintings/prints scope from the proposal-stage README.

**Changes and verification:** The first run failed because my environment uses Python 3.9 and the generated loader used newer union annotations. I followed the suggested annotation compatibility fix. A second run found that `Object URL` was not a CSV column, so I changed the required field and lookup to `Link Resource`. The next run loaded 101,553 records (9,448 paintings and 92,105 prints).

**Reason:** These corrections make the loader work with my actual Python environment and source schema.

### Search, exhibition and benchmark

**Requested assistance:** Debug `search.py`, `exhibition.py` and `benchmark.py`, and explain the algorithms and benchmark output.

**Kept:** Linear search, the dictionary/set index, whole-word matching, ordered results, exhibition management, metadata comparison and the five-query benchmark.

**Changes and verification:** I ran the benchmark on the real dataset. Index construction took 394.15 ms and all five queries returned matching results. I retained the existing collection scope rather than expanding to all classifications. I did not request a database or a recommendation system.

**Reason:** The two implementations make the data structure trade-off measurable while keeping the project focused.

### Streamlit interface and revision

**Requested assistance:** Build a Streamlit interface and dependency file. After seeing the initial interface, I asked for navigation without radio buttons and Previous/Next arrows at the bottom of the results. I also accepted the suggested image cards, culture filter, untitled filter and visible performance metrics.

**Kept:** The three-page layout, cached collection, session-based selections, search metrics, comparison table and exhibition statistics. The revised interface uses three-column cards, optional images from The Met API and bottom pagination.

**Changes and verification:** I installed the dependencies, started Streamlit locally and inspected the initial search page. I replaced the original interface with the revised `app.py` and reported that the revision was ready. I also pushed the implementation to GitHub and removed an accidentally tracked `.DS_Store` file, adding it to `.gitignore`. A complete browser and image-API regression test has not been documented yet.

**Reason:** The interface makes browsing and navigation easier while keeping metadata search independent of image availability.

### Automated tests

**Requested assistance:** Debug three pytest files for the loader, search algorithms and exhibition functions.

**Kept:** The fixture-based tests, independently expected search results, combination queries, duplicate-ID checks, validation checks and exhibition statistics tests.

**Changes and verification:** I ran the suite locally and confirmed that all 37 tests passed. No additional test-code edits were reported. The tests do not cover every browser interaction or the external image service.

**Reason:** Expected IDs check more than agreement between two algorithms; a plausible incorrect implementation such as union instead of intersection would fail the combined-query test.

### Final documentation

**Requested assistance:** Draft `SPEC.md`, update `README.md` and extend this AI log using the code, assignment requirements and local results.

**Draft content:** The four specification sections, data-field mapping, algorithm complexity and benchmark table, setup and test commands, interface instructions and development history.

**Review and verification:** The documentation is an AI-assisted draft. Final review against the submitted repository and a fresh-clone run remain to be recorded. I will update this entry with any edits I make and the results of that verification before submission.

**Reason:** The documentation should describe the actual implementation rather than claim features or verification that have not been completed.
