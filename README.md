# Art Collection Explorer and Personal Exhibition Planner

SI 507 Capstone Project — Fall 2026

## Overview

This project will help users explore artworks and create a personal exhibition using The Metropolitan Museum of Art's Open Access dataset. The planned scope focuses on paintings and prints.

Planned features:
- Search and filter artworks by artist, title keywords, and classification.
- View artwork details and compare selected works.
- Add and remove artworks from a personal exhibition list.

The project will compare scanning all records with dictionary-based indexes that map search terms to sets of artwork IDs. Both approaches will use the same matching rules, with correctness and performance evaluated separately.

## Current Progress

The data inspection script currently:
- Reads the downloaded CSV.
- Displays the available fields.
- Counts all records.
- Lists the 20 most common classifications, including missing values.

The local run on December 6, 2026 read 503,480 records, including 92,105 records classified exactly as `Prints` and 9,448 classified exactly as `Paintings`. Counts may change as the source dataset is updated.

Search, comparison, and exhibition planning are not yet implemented.

## Data Source

The Metropolitan Museum of Art's official Open Access repository:
https://github.com/metmuseum/openaccess

Dataset: `MetObjects.csv`

The dataset is downloaded separately and is excluded from this repository through `.gitignore`.

## Setup

Run these commands in a macOS terminal:

```bash
git clone https://github.com/ritaliu2005/art-collection-explorer.git
cd art-collection-explorer
python3 -m venv .venv
source .venv/bin/activate
```

The current inspection script uses only the Python standard library.

## Download the Data

From the repository root:

```bash
mkdir -p data
curl -L --fail --retry 3 \
  "https://media.githubusercontent.com/media/metmuseum/openaccess/master/MetObjects.csv" \
  -o data/MetObjects.csv
```

The CSV is several hundred megabytes, so the download may take some time.

## Run the Data Inspection

With the virtual environment activated, run:

```bash
python src/inspect_data.py
```

The script prints the field names, total record count, and classification counts. It reads the full dataset without modifying it.

When opening a new terminal, activate the environment again:

```bash
source .venv/bin/activate
```

## Tests and Interface

The test suite and user interface are planned for the next development stage. Commands for running them will be added when they are implemented.