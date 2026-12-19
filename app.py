"""Plan a compatible allocation of inventory into bin slots."""

from collections import deque
import argparse
import json
from pathlib import Path


def positive_count(value):
    if type(value) is not int or value < 1:
        raise ValueError("Counts and capacities must be positive integers")
    return value


def indexed(rows):
    if not isinstance(rows, list):
        raise ValueError("Parts and bins must be lists")
    result = {}
    for row in rows:
        name = row["name"]
        if not isinstance(name, str) or not name.strip() or name in result:
            raise ValueError("Part and bin names must be nonblank and unique within their lists")
        result[name] = row
    return result


def allocate(data):
    parts = indexed(data["parts"])
    bins = indexed(data["bins"])
    counts = {name: positive_count(row["count"]) for name, row in parts.items()}
    capacities = {name: positive_count(row["capacity"]) for name, row in bins.items()}
    supply, demand = ("supply", ""), ("demand", "")
    graph = {node: {} for node in (supply, demand)}

    def edge(start, end, capacity):
        graph.setdefault(start, {})[end] = capacity
        graph.setdefault(end, {})[start] = 0

    for name, count in counts.items():
        edge(supply, ("part", name), count)
    for name, capacity in capacities.items():
        target = ("bin", name)
        edge(target, demand, capacity)
        allowed = bins[name]["accepts"]
        if not isinstance(allowed, list) or not allowed or any(item not in parts for item in allowed):
            raise ValueError("Every bin must list one or more known parts it accepts")
        for part in dict.fromkeys(allowed):
            edge(("part", part), target, min(counts[part], capacity))

    # Residual edges let a later placement reroute an earlier part to a different bin.
    placed = 0
    while True:
        parents = {supply: None}
        queue = deque([supply])
        while queue and demand not in parents:
            current = queue.popleft()
            for neighbor, remaining in graph[current].items():
                if remaining > 0 and neighbor not in parents:
                    parents[neighbor] = current
                    queue.append(neighbor)
        if demand not in parents:
            break
        path = []
        target = demand
        while target != supply:
            previous = parents[target]
            path.append((previous, target))
            target = previous
        quantity = min(graph[start][end] for start, end in path)
        for start, end in path:
            graph[start][end] -= quantity
            graph[end][start] += quantity
        placed += quantity

    allocation = {
        name: {part: amount for (kind, part), amount in graph[("bin", name)].items()
               if kind == "part" and amount > 0}
        for name in bins
    }
    return {
        "free_slots": sum(capacities.values()) - placed,
        "placed": placed,
        "unplaced": {
            name: missing for name in parts
            if (missing := graph[supply][("part", name)])
        },
        "bins": {
            name: {"parts": quantities, "free": graph[("bin", name)][demand]}
            for name, quantities in allocation.items()
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        report = allocate(json.loads(args.input.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
