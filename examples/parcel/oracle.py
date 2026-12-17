"""Independent check of a committed pricing implementation in a trusted clone."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from pricing import extra_blocks

count = 0
for allowance in (0, 7, 500):
    for size in (1, 2, 3, 7, 250):
        for weight in (*range(1001), 10**30 + 1):
            full, tail = divmod(max(weight - allowance, 0), size)
            expected = full + bool(tail)
            actual = extra_blocks(weight, allowance, size)
            if type(actual) is not int or actual != expected:
                raise SystemExit(f"Wrong count at weight={weight}, allowance={allowance}, size={size}")
            count += 1
print(f"{count} independent cases passed")
