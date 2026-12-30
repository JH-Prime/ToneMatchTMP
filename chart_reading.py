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


def chart_text(chart, shift, language):
    """Copy all measures, retaining beat slots, playing pitch and concert pitch."""
    lines = []
    for page in chart.get("pages", []):
        for bar in page["bars"]:
            cells = []
            for indices in beat_cells(bar, chart["beats_per_bar"], 1):
                names = []
                for i in indices:
                    name, detail = playing_labels(bar["segments"][i], chart["priority"], language, shift)
                    names.append(f"{name} ({detail})" if detail and (shift or chart["priority"] == "root") else name)
                cells.append(" ".join(names))
            lines.append(str(bar["number"]) + " | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def draw_beat_grid(canvas, width, y, chart, bars, tonic, shift, language, family, fonts, labels):
    """One continuous row per measure. Keep exact seek targets for changes within a beat."""
    meter = chart["beats_per_bar"]
    pitch = max(40, width - 52) / meter
    inner = max(8, pitch - 16)
    priority = chart["priority"]
    seconds = chart["seconds_per_beat"]
    sizes = {}
    for bar in bars:
        number = bar["number"]
        tag = f"chart_bar_{number}"
        bottom = y + 62
        boxes = []
        for slot, indices in enumerate(beat_cells(bar, meter, 1)):
            x = 46 + slot * pitch
            onset = bar["grid_start_seconds"] + slot * seconds
            present = onset + seconds > bar["start_seconds"] + 1e-8 and onset < bar["end_seconds"] - 1e-8
            tags = ((tag, "chart_bar", f"cells_{number}", f"beat_{number}_{slot}", f"seek_{max(onset, bar['start_seconds'])}")
                    if present else ("outside",))
            box = canvas.create_rectangle(x, y, x + pitch - 4, bottom, tags=tags,
                                          outline="#54697e" if present else "", width=1 if present else 0,
                                          fill="#2b3b4f" if present else "#1d2b3b")
            boxes.append((box, x))
            top = y + 7
            for index in indices:
                seg = bar["segments"][index]
                name, detail = playing_labels(seg, priority, language, shift)
                if seg.get("manual_edit"):
                    name += " *"
                ink = "#bdcbd8" if seg["unknown"] else "#96ecd9" if seg.get("manual_edit") else "#ffebbf"
                if name not in sizes:
                    sizes[name] = symbol_size(inner, {pt: f.measure(name) for pt, f in fonts.items()})
                size = sizes[name]
                event_tags = (tag, f"{tag}_segment_{index}", f"seek_{seg['start_seconds']}")
                item = canvas.create_text(x + 6, top, text=name, anchor="nw", width=inner,
                                          font=(family, size, "bold"), fill=ink,
                                          tags=event_tags + ("chord_label",) + (("unknown_chord",) if seg["unknown"] else ()))
                labels[number, index] = item, size, ink
                top = canvas.bbox(item)[3] + 2
                degree = "" if seg["unknown"] else roman_degree(seg["label"], tonic)
                subtitle = " · ".join(t for t in (degree, detail if shift % 12 or priority == "root" else "") if t)
                if subtitle:
                    item = canvas.create_text(x + 6, top, text=subtitle, anchor="nw", width=inner,
                                              fill="#c7d7e6", font=(family, 10),
                                              tags=event_tags + ("chord_secondary",))
                    top = canvas.bbox(item)[3] + 3
            bottom = max(bottom, top + 5)
        for box, x in boxes:
            canvas.coords(box, x, y, x + pitch - 4, bottom)
        canvas.create_text(34, (y + bottom) / 2, text=str(number), anchor="e", fill="#e1e9f2",
                           font=(family, 11, "bold"), tags=(tag, "bar_number"))
        canvas.create_line(41, y, 41, bottom, fill="#a7b9ce", width=2, tags=(tag, "bar_rule"))
        y = bottom + 6
    return y
