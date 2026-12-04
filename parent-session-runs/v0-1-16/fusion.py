"""Candidate combinations fixed before checking the external comparison scores."""
from collections import Counter


def keep_compatible_detail(primary, external, parse):
    if external == "?":
        return primary
    if primary == "?":
        return external
    a, b = parse(primary), parse(external)
    if a[0] == b[0] and b[1].issubset(a[1]) and (b[2] == b[0] or a[2] == b[2]):
        return primary
    return external


def four_way(fft, chordino, madmom, fmp, parse):
    # A unique root supported by at least two readings. Correlated votes are not posterior probabilities.
    choices = (fft, chordino, madmom, fmp)
    roots = [parse(item)[0] if item != "?" else None for item in choices]
    votes = Counter(root for root in roots if root is not None)
    winners = votes.most_common(2)
    if not winners or winners[0][1] < 2 or (len(winners) == 2 and winners[0][1] == winners[1][1]):
        return "?"
    root = winners[0][0]
    anchor = next(item for item, r in zip(choices[1:], roots[1:]) if r == root)
    return keep_compatible_detail(fft, anchor, parse)


def combine(streams, duration, rule):
    boundaries = sorted({0., duration} | {min(duration, max(0., float(t))) for seq in streams for a,b,_ in seq for t in (a,b)})
    cursors = [0] * len(streams)
    result = []
    for start, end in zip(boundaries, boundaries[1:]):
        values = []
        for i, stream in enumerate(streams):
            j = cursors[i]
            while j < len(stream) and stream[j][1] <= start:
                j += 1
            cursors[i] = j
            values.append(stream[j][2] if j < len(stream) and stream[j][0] <= start else "?")
        label = rule(*values)
        if result and result[-1][2] == label:
            result[-1][1] = end
        else:
            result.append([start, end, label])
    return result
