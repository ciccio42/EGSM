#!/usr/bin/env python3
"""Compare two EGSM-format graph files.

Rules:
- Header line: t <num_vertices> <num_edges>
- Vertex lines: v <vertex_id> <vertex_label> <vertex_degree>
- Edge lines: e <src> <dst>

For vertex comparison, only <vertex_id> and <vertex_degree> are considered.
"""

import argparse
from typing import Dict, Set, Tuple


def parse_graph(path: str) -> tuple[int, int, Dict[int, int], Set[Tuple[int, int]]]:
    num_vertices_header = None
    num_edges_header = None
    vertices: Dict[int, int] = {}
    edges: Set[Tuple[int, int]] = set()

    with open(path, "r", encoding="utf-8") as f:
        for line_no, raw_line in enumerate(f, start=1):
            line = raw_line.strip()
            if not line:
                continue

            parts = line.split()
            record_type = parts[0]

            if record_type == "t":
                if len(parts) != 3:
                    raise ValueError(f"{path}:{line_no} invalid t line: {line}")
                num_vertices_header = int(parts[1])
                num_edges_header = int(parts[2])

            elif record_type == "v":
                if len(parts) != 4:
                    raise ValueError(f"{path}:{line_no} invalid v line: {line}")
                vertex_id = int(parts[1])
                vertex_degree = int(parts[3])
                vertices[vertex_id] = vertex_degree

            elif record_type == "e":
                if len(parts) != 3:
                    raise ValueError(f"{path}:{line_no} invalid e line: {line}")
                src = int(parts[1])
                dst = int(parts[2])
                edges.add((src, dst))

            else:
                raise ValueError(f"{path}:{line_no} unknown record type: {record_type}")

    if num_vertices_header is None or num_edges_header is None:
        raise ValueError(f"{path}: missing header line 't <N> <M>'")

    return num_vertices_header, num_edges_header, vertices, edges


def compare_graphs(path_a: str, path_b: str) -> int:
    n_a, m_a, vertices_a, edges_a = parse_graph(path_a)
    n_b, m_b, vertices_b, edges_b = parse_graph(path_b)

    same = True

    if n_a != n_b or m_a != m_b:
        same = False
        print("Header mismatch:")
        print(f"  A: t {n_a} {m_a}")
        print(f"  B: t {n_b} {m_b}")

    if len(vertices_a) != len(vertices_b):
        same = False
        print("Vertex count mismatch from parsed v-lines:")
        print(f"  A: {len(vertices_a)}")
        print(f"  B: {len(vertices_b)}")

    if len(edges_a) != len(edges_b):
        same = False
        print("Edge count mismatch from parsed e-lines:")
        print(f"  A: {len(edges_a)}")
        print(f"  B: {len(edges_b)}")

    vertex_ids_a = set(vertices_a.keys())
    vertex_ids_b = set(vertices_b.keys())

    only_a_vertices = vertex_ids_a - vertex_ids_b
    only_b_vertices = vertex_ids_b - vertex_ids_a

    if only_a_vertices or only_b_vertices:
        same = False
        print("Vertex id set mismatch:")
        if only_a_vertices:
            sample = sorted(only_a_vertices)[:10]
            print(f"  ids only in A (sample): {sample}")
        if only_b_vertices:
            sample = sorted(only_b_vertices)[:10]
            print(f"  ids only in B (sample): {sample}")

    common_vertex_ids = vertex_ids_a & vertex_ids_b
    degree_mismatches = [
        vid for vid in common_vertex_ids if vertices_a[vid] != vertices_b[vid]
    ]
    if degree_mismatches:
        same = False
        print(f"Vertex degree mismatches: {len(degree_mismatches)}")
        for vid in sorted(degree_mismatches)[:10]:
            print(
                f"  v {vid}: degree A={vertices_a[vid]} vs B={vertices_b[vid]}"
            )

    only_a_edges = edges_a - edges_b
    only_b_edges = edges_b - edges_a

    if only_a_edges or only_b_edges:
        same = False
        print("Edge set mismatch:")
        if only_a_edges:
            sample = sorted(only_a_edges)[:10]
            print(f"  edges only in A (sample): {sample}")
        if only_b_edges:
            sample = sorted(only_b_edges)[:10]
            print(f"  edges only in B (sample): {sample}")

    if same:
        print("Graphs are the same under the requested comparison rule.")
        print("Compared vertices by: (vertex_id, vertex_degree)")
        print("Compared edges by exact pair equality: (src, dst)")
        return 0

    print("Graphs are different.")
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Compare two graph files and report whether they are the same. "
            "For vertices, only vertex id and degree are compared."
        )
    )
    parser.add_argument("--graph_a", help="Path to first graph file")
    parser.add_argument("--graph_b", help="Path to second graph file")
    args = parser.parse_args()

    return compare_graphs(args.graph_a, args.graph_b)


if __name__ == "__main__":
    raise SystemExit(main())
