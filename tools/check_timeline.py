#!/usr/bin/env python3
"""Validate the edit tables from the repository or release archive."""
import csv
from pathlib import Path

EDIT = Path(__file__).resolve().parents[1] / "edit"


def rows(file):
    with (EDIT / file).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))[1:]


def frame(tc):
    h, m, s, f = map(int, tc.split(":"))
    if min(h,m,s,f) < 0 or max(m,s,f) >= 60:
        raise ValueError(tc)
    return ((h*60 + m)*60 + s)*60 + f


def check(ok, what):
    if not ok:
        raise ValueError(what)


def main():
    shots = rows("Shots.csv")
    memories = rows("Ending.csv")
    eras = rows("Finale.csv")
    check((len(shots),len(memories),len(eras)) == (134,12,5), "table sizes")
    cursor = 0
    for n, shot in enumerate(shots, 1):
        start, stop = map(frame, shot[1:3])
        check(int(shot[0]) == n and start == cursor and
              stop > start and stop - start == int(shot[3]), f"shot {n}")
        cursor = stop
    check(cursor == 15481, "runtime")
    check(len({s[1] for s in memories}) == 12, "duplicate character")
    for i, row in enumerate(memories):
        shot = shots[115 + i]
        check(row[2:4] == shot[1:3] and frame(row[2]) - 14441 == int(row[9]),
              f"ending shot {i+1}")
    for i, row in enumerate(eras):
        shot = shots[127 + i]
        check(row[5:7] == shot[1:3] and frame(row[5]) == 14987 + 16*i and
              frame(row[6]) - frame(row[5]) == int(row[10]) == 16 and
              int(row[9]) == 546 + 16*i, f"era {i+1}")
    check([frame(row[1]) for row in shots[-2:]] == [15067,15447], "poster/fade")
    print("OK: 134 shots, 12 companions, 5 eras, 15481 frames at 60 fps")


if __name__ == "__main__":
    main()
