import argparse
import concurrent.futures
import os
import signal
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from outputter.writer import merge_results, write_json
from parser.md_file import parse_md_file

BAR_WIDTH = 30
_executor = None


def _sigint_handler(signum, frame):
    procs = list(_executor._processes.values()) if _executor is not None else []
    sys.stderr.write(f"\n\n  \u26a0  Interrupted — killing {len(procs)} worker(s)...")
    sys.stderr.flush()
    for proc in procs:
        try:
            proc.terminate()
        except Exception:
            pass
    sys.stderr.write(" done.\n")
    sys.stderr.flush()
    os._exit(130)


def process_chunk(file_paths):
    """Process a chunk of md files. Returns dict keyed by function name."""
    results = {}
    for fp in file_paths:
        parsed = parse_md_file(fp)
        if parsed is None:
            continue
        func_name, data = parsed
        if func_name:
            results[func_name] = data
    return results


def chunk_list(lst, size):
    """Split list into chunks of given size."""
    for i in range(0, len(lst), size):
        yield lst[i : i + size]


def print_progress(done, total, entries, elapsed, failed=0):
    """Print a progress bar to stderr."""
    frac = done / total if total else 1
    filled = int(BAR_WIDTH * frac)
    bar = "\u2588" * filled + "\u2591" * (BAR_WIDTH - filled)
    pct = frac * 100
    fail_str = f"  \u2717 {failed} failed" if failed else ""
    sys.stderr.write(
        f"\r  [{bar}] {pct:5.1f}%  "
        f"{done}/{total} chunks  "
        f"{entries:,} entries  "
        f"{elapsed:.1f}s{fail_str}"
    )
    sys.stderr.flush()


def main():
    # NOTE(gabriela): so we can ctrl+c safely at any time, killing all 
    # child processes.
    signal.signal(signal.SIGINT, _sigint_handler)

    # ───────────────────────────────── Arguments ──────────────────────────────── #

    parser = argparse.ArgumentParser(
        description="Parse SDK-API Native Function .md files to JSON"
    )
    parser.add_argument(
        "input_dir", help="Root content directory to search for nf-*.md files"
    )
    parser.add_argument(
        "-o", "--output", default="output.json", help="Output JSON file path"
    )
    # NOTE(gabriela): From testing, it seems like 32/64 is around the best
    # split of data in chunks relative to performance.
    parser.add_argument(
        "--chunk-size", type=int, default=64, help="Files per worker chunk"
    )
    # NOTE(gabriela): 32 seems to be the best as it doesn't create too many
    # processes, meaning there isn't a long delay in the start of the app,
    # and it scales with our default chunk size really nicely.
    parser.add_argument(
        "--workers",
        default="32",
        help='Number of parallel workers, or "max" to use _MAX_WINDOWS_WORKERS',
    )
    parser.add_argument("--silent", action="store_true", help="Suppress all output")

    # ──────────────────────────────────────────────────────────────────────────── #

    args = parser.parse_args()

    # NOTE(gabriela): offer a way to use max workers count
    if args.workers == "max":
        args.workers = concurrent.futures.process._MAX_WINDOWS_WORKERS
    else:
        args.workers = int(args.workers)


    log = (lambda *a, **kw: None) if args.silent else lambda *a, **kw: print(*a, **kw)

    input_path = Path(args.input_dir)
    if not input_path.is_dir():
        print(f"Error: {args.input_dir} is not a directory", file=sys.stderr)
        sys.exit(1)

    # Glob all nf-*.md files
    all_files = sorted(str(p) for p in input_path.rglob("nf-*.md"))
    log(f"  Found {len(all_files):,} nf-*.md files")

    if not all_files:
        print("No files found, exiting.", file=sys.stderr)
        sys.exit(1)

    # Process in parallel chunks
    chunks = list(chunk_list(all_files, args.chunk_size))
    log(f"  Processing with {args.workers} workers...\n")

    chunk_results = []
    done = 0
    total_entries = 0
    failed = 0
    t0 = time.time()

    global _executor
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        _executor = executor
        futures = {
            executor.submit(process_chunk, chunk): i for i, chunk in enumerate(chunks)
        }
        for future in as_completed(futures):
            try:
                result = future.result()
                chunk_results.append(result)
                total_entries += len(result)
            except Exception:
                failed += 1
            done += 1
            if not args.silent:
                print_progress(
                    done, len(chunks), total_entries, time.time() - t0, failed
                )

    if not args.silent:
        sys.stderr.write("\n\n")
        sys.stderr.flush()

    # Merge and write
    merged = merge_results(chunk_results)
    write_json(merged, args.output)
    log(f"  {len(merged):,} entries -> {args.output}")


if __name__ == "__main__":
    main()
