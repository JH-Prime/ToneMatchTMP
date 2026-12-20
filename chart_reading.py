"""Screen-only layout and excerpt-relative chord cues. No changes to analysis data."""
from bisect import bisect_right
from dataclasses import dataclass

from i18n import chord_display_labels


def chart_columns(width, longest):
    """Keep familiar four-beat groupings where text fits. Allow two or one bar on narrow panes."""
    minimum = max(144, longest + 22)
    return next(n for n in (4, 2, 1) if n == 1 or width >= n * minimum + (n - 1) * 6 + 24)


def symbol_size(available, widths):
    """Wrap at the minimum size instead of shrinking a long extension indefinitely."""
    return max((pt for pt, width in widths.items() if width <= available), default=min(widths))


def primary(segment, priority, language):
    name, _ = chord_display_labels(segment, priority, language)
    return name + (' *' if segment.get('manual_edit') else '')


@dataclass(frozen=True)
class Cue:
    page: int
    bar: int
    index: int
    current: dict
    following: dict | None

    def caption(self, priority, language):
        now = primary(self.current, priority, language)
        after = primary(self.following, priority, language) if self.following else '—'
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
