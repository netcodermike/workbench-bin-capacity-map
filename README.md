# Workbench Bin Capacity Map

Plan where loose parts fit before labeling the bench bins. The report includes a compatible placement, remaining capacity, and any parts that need more space.

![Sample run](docs/demo.webp)

## Run

With Python 3.11 or newer, run:

```sh
python app.py sample.json
python check.py
```

The input contains a `parts` array with each part's name and count and a `bins` array with a name, capacity, and accepted part names. Counts and capacities are positive integers. Each item uses one slot, and a bin can hold multiple accepted part types in separate slots.

The allocator maximizes the total units placed. It can reassign earlier placements when a more restricted part needs the same space. The sample demonstrates this with fasteners and a special spacer. The report lists only unplaced quantities greater than zero.

## Report field `free_slots`

Total unused bin capacity after compatible parts are assigned. JSON input supports UTF-8 with or without a byte order mark.
