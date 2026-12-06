#!/usr/bin/env python3
"""Count whether EGSM graph edges are present in both directions.

EGSM graph files are expected to contain edge records like:

    e <src> <dst>

For every directed edge x -> y, this script checks whether y -> x also exists
in the same graph and counts bidirectional pairs.
"""

import argparse
from pathlib import Path
from typing import Iterable, Set, Tuple


DEFAULT_GRAPH_DIR = Path("/mnt/extra24g/frosa/dataset/EGSM_GRAPHS")


def iter_graph_files(root: Path, recursive: bool) -> Iterable[Path]:
    if root.is_file():
        yield root
        return

    pattern = "**/*" if recursive else "*"
    for path in sorted(root.glob(pattern)):
        if path.is_file():
            yield path


def parse_edges(path: Path) -> Set[Tuple[int, int]]:
    edges: Set[Tuple[int, int]] = set()

    with path.open("r", encoding="utf-8") as graph_file:
        for line_no, raw_line in enumerate(graph_file, start=1):
            line = raw_line.strip()
            if not line:
                continue

            parts = line.split()
            if parts[0] != "e":
                continue

            if len(parts) < 3:
                raise ValueError(f"{path}:{line_no}: invalid edge line: {line}")

            try:
                src = int(parts[1])
                dst = int(parts[2])
            except ValueError as exc:
                raise ValueError(f"{path}:{line_no}: invalid node id in: {line}") from exc

            edges.add((src, dst))

    return edges


def find_missing_reverse_edges(edges: Set[Tuple[int, int]]) -> Set[Tuple[int, int]]:
    return {
        (src, dst)
        for src, dst in edges
        if src != dst and (dst, src) not in edges
    }


def count_bidirectional_pairs(edges: Set[Tuple[int, int]]) -> int:
    pairs = {
        frozenset((src, dst))
        for src, dst in edges
        if src != dst and (dst, src) in edges
    }
    return len(pairs)


def check_graph(path: Path, show_missing: bool, sample_size: int) -> tuple[bool, int, int]:
    edges = parse_edges(path)
    missing_reverse = find_missing_reverse_edges(edges)
    bidirectional_pairs = count_bidirectional_pairs(edges)
    directed_edges_with_reverse = bidirectional_pairs * 2

    status = "OK" if not missing_reverse else "FAIL"
    print(
        f"{status} {path}: "
        f"bidirectional_pairs={bidirectional_pairs}, "
        f"directed_edges_with_reverse={directed_edges_with_reverse}, "
        f"total_directed_edges={len(edges)}, "
        f"missing_reverse_edges={len(missing_reverse)}"
    )

    if show_missing:
        for src, dst in sorted(missing_reverse)[:sample_size]:
            print(f"     missing reverse for {src}->{dst}: expected {dst}->{src}")

    return not missing_reverse, bidirectional_pairs, directed_edges_with_reverse


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Count EGSM edges that appear in both directions, x->y and y->x."
    )
    parser.add_argument(
        "--graph-dir",
        type=Path,
        default=DEFAULT_GRAPH_DIR,
        help=f"Graph folder or single graph file to check. Default: {DEFAULT_GRAPH_DIR}",
    )
    parser.add_argument(
        "--recursive",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Read graph files recursively. Default: true",
    )
    parser.add_argument(
        "--sample-size",
        type=int,
        default=10,
        help="Number of missing reverse-edge examples to print per graph when --show-missing is used.",
    )
    parser.add_argument(
        "--show-missing",
        action="store_true",
        help="Print examples of edges missing their reverse direction.",
    )
    args = parser.parse_args()

    if not args.graph_dir.exists():
        raise SystemExit(f"Path does not exist: {args.graph_dir}")

    graph_paths = list(iter_graph_files(args.graph_dir, args.recursive))
    if not graph_paths:
        raise SystemExit(f"No graph files found in: {args.graph_dir}")

    ok_count = 0
    fail_count = 0
    error_count = 0
    total_bidirectional_pairs = 0
    total_directed_edges_with_reverse = 0

    for graph_path in graph_paths:
        try:
            ok, bidirectional_pairs, directed_edges_with_reverse = check_graph(
                graph_path, args.show_missing, args.sample_size
            )
            total_bidirectional_pairs += bidirectional_pairs
            total_directed_edges_with_reverse += directed_edges_with_reverse
            if ok:
                ok_count += 1
            else:
                fail_count += 1
        except Exception as exc:
            error_count += 1
            print(f"ERROR {graph_path}: {exc}")

    print()
    print(
        "Summary: "
        f"{ok_count} OK, {fail_count} failed, {error_count} errors, "
        f"{len(graph_paths)} files checked"
    )
    print(f"Total bidirectional pairs: {total_bidirectional_pairs}")
    print(f"Total directed edge records with reverse: {total_directed_edges_with_reverse}")

    return 0 if fail_count == 0 and error_count == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
