"""Compare linear and indexed searches on the same artwork collection."""

from statistics import median
from time import perf_counter

from .data_loader import load_artworks
from .search import ArtworkIndex, linear_search
from .models import Artwork


def benchmark(artworks: list[Artwork], queries: list[dict], repeats: int = 5) -> dict:
    """Check result equality and report median query times in milliseconds."""
    if repeats < 1:
        raise ValueError("Repeats must be positive.")
    start = perf_counter()
    index = ArtworkIndex(artworks)
    build_ms = (perf_counter() - start) * 1000
    results = []
    for query in queries:
        linear_times = []
        indexed_times = []
        for _ in range(repeats):
            start = perf_counter()
            linear = linear_search(artworks, **query)
            linear_times.append((perf_counter() - start) * 1000)
            start = perf_counter()
            indexed = index.search(**query)
            indexed_times.append((perf_counter() - start) * 1000)
            if [a.object_id for a in linear] != [a.object_id for a in indexed]:
                raise AssertionError(f"Search results differ for {query!r}")
        scan_ms = median(linear_times)
        index_ms = median(indexed_times)
        results.append({"query": query.copy(), "matches": len(linear),
                        "linear_ms": scan_ms, "indexed_ms": index_ms,
                        "speedup": scan_ms / index_ms if index_ms else None})
    return {"records": len(artworks), "build_ms": build_ms, "results": results}


def main():
    """Run representative queries against the real collection."""
    artworks = load_artworks()
    queries = [{"artist": "Monet"}, {"title": "landscape"},
               {"title": "landscape", "classification": "Prints"},
               {"classification": "Paintings"}, {"title": "zzzznomatchzzzz"}]
    report = benchmark(artworks, queries)
    print(f"Artworks: {report['records']:,}")
    print(f"Index build: {report['build_ms']:.2f} ms")
    for row in report["results"]:
        speedup = row["speedup"]
        ratio = f"{speedup:.2f}x" if speedup is not None else "N/A"
        print(f"{row['query']}: {row['matches']:,} matches | "
              f"Scan: {row['linear_ms']:.3f} ms | "
              f"Index: {row['indexed_ms']:.3f} ms | Speedup: {ratio}")
    print("All search results matched.")


if __name__ == "__main__":
    main()
