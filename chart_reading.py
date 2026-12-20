"""Screen-only layout and excerpt-relative chord cues. No changes to analysis data."""
from bisect import bisect_right
import math
import re
from dataclasses import dataclass

from i18n import chord_display_labels


def chart_columns(width, longest):
    """Keep familiar four-beat groupings where text fits. Allow two or one bar on narrow panes."""
    minimum = max(144, longest + 22)
    return next(n for n in (4, 2, 1) if n == 1 or width >= n * minimum + (n - 1) * 6 + 24)


def symbol_size(available, widths):
    """Wrap at the minimum size instead of shrinking a long extension indefinitely."""
    return max((pt for pt, width in widths.items() if width <= available), default=min(widths))


_NOTES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
_FLATS = ("C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B")
_NOTE = re.compile(r"([A-G])([#b♯♭]?)")


def _pc(match):
    return (_NOTES.index(match[1]) + {"": 0, "b": -1, "♭": -1, "#": 1, "♯": 1}[match[2]]) % 12


def playing_shift(tuning=0, capo=0):
    """A shape sounds at shape + tuning + capo, so reverse both for display."""
    if type(tuning) is not int or type(capo) is not int or not -12 <= tuning <= 12 or not 0 <= capo <= 12:
        raise ValueError("Invalid tuning or capo fret")
    return -tuning - capo


def shape_label(symbol, shift):
    """Keep all quality suffixes, alterations, numeric slashes and unknowns as written."""
    match = _NOTE.match(symbol)
    if not match or shift % 12 == 0:
        return symbol
    names = _FLATS if shift < 0 else _NOTES
    tail = symbol[match.end():]
    before, slash, bass = tail.rpartition("/")
    bass_match = _NOTE.fullmatch(bass)
    if slash and bass_match:
        tail = before + "/" + names[(_pc(bass_match) + shift) % 12]
    return names[(_pc(match) + shift) % 12] + tail


def playing_labels(segment, priority, language, shift):
    sound, detail = chord_display_labels(segment, priority, language)
    shape = shape_label(sound, shift)
    if shape != sound:
        detail = ("실음 " if language == "ko" else "Sound ") + sound
        if priority == "root":
            detail += " · " + shape_label(chord_display_labels(segment, "chord", language)[0], shift)
    return shape, detail


def roman_degree(symbol, tonic):
    """Use only the user's selected concert tonic. Do not guess a key from one chord."""
    note, key = _NOTE.match(symbol), _NOTE.fullmatch(tonic.removesuffix("m"))
    if not note or not key:
        return ""
    intervals = (("I", "bII", "II", "III", "#III", "IV", "#IV", "V", "VI", "#VI", "VII", "#VII")
                 if tonic.endswith("m") else
                 ("I", "bII", "II", "bIII", "III", "IV", "#IV", "V", "bVI", "VI", "bVII", "VII"))
    degree = intervals[(_pc(note) - _pc(key)) % 12]
    suffix = symbol[note.end():]
    return degree.lower() if re.match(r"m(?!aj)|dim|ø|°", suffix) else degree


def beat_cells(bar, meter, subdivisions):
    """Index every change, including collisions. A blank cell continues the preceding label."""
    count = meter * subdivisions
    cells = [[] for _ in range(count)]
    for index, segment in enumerate(bar["segments"]):
        slot = math.floor((segment["start_beat"] - 1) * subdivisions + 1e-8)
        cells[max(0, min(count - 1, slot))].append(index)
    return cells


def primary(segment, priority, language, shift=0):
    name, _ = playing_labels(segment, priority, language, shift)
    return name + (' *' if segment.get('manual_edit') else '')


@dataclass(frozen=True)
class Cue:
    page: int
    bar: int
    index: int
    current: dict
    following: dict | None

    def caption(self, priority, language, shift=0):
        now = primary(self.current, priority, language, shift)
        after = primary(self.following, priority, language, shift) if self.following else '—'
        if language == 'ko':
            return f'현재   {now}      →      다음   {after}'
        return f'Now   {now}      →      Next   {after}'


class ChartReader:
    """Index once per analysis or edit, then seek without scanning all pages on each tick."""

    def __init__(self, chart):
        self.cues = []
        following = None
        for page in reversed(chart['pages']):
            for bar in reversed(page['bars']):
                for index in reversed(range(len(bar['segments']))):
                    segment = bar['segments'][index]
                    self.cues.append(Cue(page['page_index'], bar['number'], index, segment, following))
                    if not segment['continues_from_previous']:
                        following = segment
        self.cues.reverse()
        self.starts = [cue.current['start_seconds'] for cue in self.cues]

    def at(self, seconds):
        i = bisect_right(self.starts, seconds) - 1
        # A short overlapping event can end before an earlier one in an imported chart.
        while i >= 0:
            cue = self.cues[i]
            if seconds < cue.current['end_seconds']:
                return cue
            if i == 0 or self.cues[i - 1].bar != cue.bar:
                return None
            i -= 1
        return None


def draw_beat_grid(canvas, width, y, chart, bars, mode, tonic, shift, language, family, fonts, labels):
    """Draw editable events in beat slots, preserving fractional onsets and spillover."""
    meter = chart["beats_per_bar"]
    steps = 4 if mode == "fine" else 1
    compact = mode == "group"
    slots = meter * steps
    available = max(40, width - 52)
    columns = min(slots, 16 if available >= 1300 else 8 if available >= 650 else 4)
    pitch = available / columns
    inner = max(8, pitch - 14)
    priority = chart["priority"]
    seconds = chart["seconds_per_beat"] / steps
    for row, bar in enumerate(bars):
        number = bar["number"]
        tag = f"chart_bar_{number}"
        if compact and row % 4 == 0:
            end = bars[min(row + 3, len(bars) - 1)]["number"]
            text = f"{number} – {end} 마디" if language == "ko" else f"Bars {number} – {end}"
            item = canvas.create_text(12, y, text=text, anchor="nw", fill="#185e55",
                                      font=(family, 10, "bold"), tags=("bar_group", tag))
            y = canvas.bbox(item)[3] + 5
        cells = beat_cells(bar, meter, steps)
        for start in range(0, slots, columns):
            bottom = y + (44 if compact else 66)
            rectangles = []
            marker = str(number) if not start else "↳"
            canvas.create_text(36, y + 11, text=marker, anchor="ne", fill="#264445",
                               font=(family, 10, "bold"), tags=(tag, "bar_number"))
            for slot in range(start, min(start + columns, slots)):
                x = 42 + (slot - start) * pitch
                onset = bar["grid_start_seconds"] + slot * seconds
                present = onset + seconds > bar["start_seconds"] + 1e-8 and onset < bar["end_seconds"] - 1e-8
                beat = slot // steps + 1
                tick = str(beat) + ("", "e", "&", "a")[slot % steps]
                tags = (tag, "chart_bar", f"seek_{max(onset, bar['start_seconds'])}") if present else ("outside",)
                rectangles.append((x, tags, present))
                top = y + 5
                if (not compact or start or row % 4 == 0) and present:
                    mark = canvas.create_text(x + 5, top, text=tick, anchor="nw", fill="#4e6a69",
                                              font=(family, 8), tags=(tag, "chart_beat", tags[-1]))
                    top = canvas.bbox(mark)[3] + 1
                for index in cells[slot]:
                    seg = bar["segments"][index]
                    name, detail = playing_labels(seg, priority, language, shift)
                    if seg.get("manual_edit"):
                        name += " *"
                    ink = "#905407" if seg["unknown"] else "#122e33"
                    size = symbol_size(inner, {pt: f.measure(name) for pt, f in fonts.items()})
                    event_tags = (tag, f"{tag}_segment_{index}", f"seek_{seg['start_seconds']}")
                    item = canvas.create_text(x + 5, top, text=name, anchor="nw", width=inner,
                                              font=(family, size, "bold"), fill=ink,
                                              tags=event_tags + ("chord_label",))
                    labels[number, index] = item, size, ink
                    top = canvas.bbox(item)[3] + 2
                    degree = "" if seg["unknown"] else roman_degree(seg["label"], tonic)
                    subtitle = " · ".join(t for t in (degree, detail if shift % 12 or priority == "root" else "") if t)
                    if subtitle:
                        item = canvas.create_text(x + 5, top, text=subtitle, anchor="nw", width=inner,
                                                  fill="#405d5b", font=(family, 9),
                                                  tags=event_tags + ("chord_secondary",))
                        top = canvas.bbox(item)[3] + 3
                bottom = max(bottom, top + 4)
            for x, tags, present in rectangles:
                box = canvas.create_rectangle(x, y, x + pitch - 3, bottom, tags=tags,
                                              outline="#b8c8c3", fill="#fffefa" if present else "#dfddd5")
                canvas.tag_lower(box)
            y = bottom + 4
        if not compact or row % 4 == 3:
            y += 8
    return y + 10
