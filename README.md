# Art Collection Explorer and Personal Exhibition Planner

SI 507 Capstone Project — Fall 2026

Explore paintings and prints from the Metropolitan Museum of Art's Open Access collection, compare works, and build a personal exhibition. The project compares linear scanning with a dictionary-and-set inverted index using the same search rules.

## Setup

Use Python 3.9 (the development environment) or a compatible newer Python version. Run the following commands from a terminal on macOS or Linux:

```bash
git clone https://github.com/ritaliu2005/art-collection-explorer.git
cd art-collection-explorer
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

On Windows PowerShell, activate the environment with `.\.venv\Scripts\Activate.ps1` instead of `source .venv/bin/activate`, and use `python` in place of `python3` if necessary.

## Download the data

The source is [The Met Open Access repository](https://github.com/metmuseum/openaccess). The CSV is not included in this repository because it is large. From the project root, run:

```bash
mkdir -p data
curl -L --fail --retry 3 \
  "https://media.githubusercontent.com/media/metmuseum/openaccess/master/MetObjects.csv" \
  -o data/MetObjects.csv
```

Alternatively, download `MetObjects.csv` from the source repository and place it in `data/MetObjects.csv`. The download requires internet access and may take several minutes. The dataset is updated periodically. The loader retains only records classified as Paintings or Prints.

Verify the data and run the search benchmark:

```bash
python3 -m src.data_loader
python3 -m src.benchmark
```

The local December 12, 2026 run loaded 101,553 artworks (9,448 paintings and 92,105 prints). All five benchmark queries produced identical ordered results. Exact counts and timings may differ on another dataset snapshot or machine.

## Run the tests

From the repository root with the virtual environment active:

```bash
python3 -m pytest -v
```

The test suite has 37 cases covering artwork validation, CSV cleaning and loading, search correctness, and exhibition management. Tests use small fixtures and temporary CSV files; the full museum dataset and network access are not needed for these tests.

## Start the application

```bash
python3 -m streamlit run app.py
```

Open the local URL shown in the terminal (normally http://localhost:8501). Use the sidebar to switch between the three sections:

- **Explore Artworks:** enter artist or title words, choose a classification or culture, optionally hide untitled works, and press Search. Browse results using Previous and Next. Expand artwork details and add items to comparison or exhibition. Search is case-insensitive and requires all entered words; it is not substring matching.
- **Compare Artworks:** select at least two distinct works from the comparison list and review their metadata side by side in a table. Clear the list to start again.
- **My Exhibition:** view saved works, remove items and inspect counts by classification and artist.

Images are optional and require access to The Met Collection API and image servers. Disable **Show artwork images** in the sidebar if the network is unavailable or slow. Search and exhibition functions use local metadata. Selections are kept only for the current browser session. Press Ctrl+C in the terminal to stop the app.

## Project structure

```text
art-collection-explorer/
├── app.py
├── requirements.txt
├── README.md
├── SPEC.md
├── AI_LOG.md
├── data/MetObjects.csv       # downloaded separately
├── src/
│   ├── inspect_data.py
│   ├── models.py
│   ├── data_loader.py
│   ├── search.py
│   ├── exhibition.py
│   └── benchmark.py
└── tests/
    ├── test_data_loader.py
    ├── test_search.py
    └── test_exhibition.py
```

See `SPEC.md` for the data contract, algorithm trade-offs and falsification condition. See `AI_LOG.md` for the AI assistance record.
