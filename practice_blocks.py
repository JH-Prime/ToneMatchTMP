"""Beat slots for the practice editor. None sustains, '-' starts a rest."""
from dataclasses import dataclass, replace
import sys
import tkinter as tk
from tkinter import ttk

from practice_chart import Bar, CADENCE_TONICS, MAX_BARS, meter_slots
from voicing import CHORD_SUFFIX


BASIC_LABELS = {
    "major": ("메이저", "Major"), "minor": ("마이너", "Minor"),
    "dim": ("디미니시", "Diminished"), "aug": ("어그먼트", "Augmented"),
    "sus2": ("서스2", "Sus 2"), "sus4": ("서스4", "Sus 4"),
    "7": ("세븐", "Seventh"), "maj7": ("메이저7", "Major 7"), "min7": ("마이너7", "Minor 7"),
    "min7b5": ("하프 디미니시", "Half dim."), "dim7": ("디미니시7", "Dim 7"), "power5": ("파워", "Power"),
}

# Every quality is a selectable block, even when two qualities share the same root.
GROUPS = (
    ("기본", "Basic", ("major", "minor", "dim", "aug", "sus2", "sus4", "7", "maj7", "min7",
                      "min7b5", "dim7", "power5")),
    ("확장", "Extended", ("6", "min6", "add9", "minadd9", "9", "maj9", "min9", "11", "maj11",
                        "min11", "13", "maj13", "min13", "6add9", "min6add9", "add11", "minadd11")),
    ("변형", "Color", ("7sus4", "7sus2", "minmaj7", "minmaj9", "7b5", "7sharp5", "7b9",
                     "7sharp9", "7sharp11", "7b13", "maj7sharp5", "maj7sharp11")),
)


def chord_block(root, quality, bass=""):
    suffix = CHORD_SUFFIX[quality].replace("♯", "#").replace("♭", "b")
    return root + suffix + ("/" + bass if bass and bass != root else "")


@dataclass(frozen=True)
class Row:
    section: str | None
    slots: tuple[str | None, ...]


@dataclass(frozen=True)
class Grid:
    meter: str
    rows: tuple[Row, ...]

    @classmethod
    def blank(cls, meter="4/4"):
        return cls(meter, (Row(None, (None,) * meter_slots(meter)),) * 4)

    @classmethod
    def from_project(cls, project):
        rows = []
        for i, bar in enumerate(project.bars, 1):
            slots = []
            for symbol, beats in zip(bar.chords, bar.beats):
                slots.extend([symbol] + [None] * (beats - 1))
            if i in project.held_bars:
                slots[0] = None
            rows.append(Row(bar.section, tuple(slots)))
        return cls(project.meter, tuple(rows))

    def timed(self):
        bars, held = [], []
        last = "-"
        for i, row in enumerate(self.rows, 1):
            chords, beats = [], []
            if row.slots[0] is None:
                held.append(i)
            for pos, symbol in enumerate(row.slots):
                if pos and symbol is None:
                    beats[-1] += 1
                else:
                    last = symbol or last
                    chords.append(last)
                    beats.append(1)
            bars.append(Bar(row.section, tuple(chords), tuple(beats)))
        return tuple(bars), tuple(held)

    def place(self, bar, beat, symbol):
        rows = list(self.rows)
        slots = list(rows[bar].slots)
        slots[beat] = symbol
        rows[bar] = replace(rows[bar], slots=tuple(slots))
        return replace(self, rows=tuple(rows))

    def append(self):
        if len(self.rows) >= MAX_BARS:
            raise ValueError(f"최대 {MAX_BARS}마디 / Maximum {MAX_BARS} bars")
        return replace(self, rows=self.rows + (Row(None, (None,) * meter_slots(self.meter)),))

    def remove(self, i):
        if len(self.rows) == 1:
            return replace(self, rows=(Row(None, (None,) * meter_slots(self.meter)),))
        return replace(self, rows=self.rows[:i] + self.rows[i+1:])

    def with_meter(self, meter):
        old, new = meter_slots(self.meter), meter_slots(meter)
        converted = []
        for i, row in enumerate(self.rows, 1):
            starts = [(j, s) for j, s in enumerate(row.slots) if s is not None]
            reserve = int(row.slots[0] is None)
            if len(starts) + reserve > new:
                raise ValueError(f"{i}마디의 블록을 줄이세요. / Too many blocks in bar {i}.")
            slots = [None] * new
            cursor = reserve
            for k, (j, symbol) in enumerate(starts):
                # Reserve one slot for each following block, preserving order and all symbols.
                pos = min(max(cursor, round(j * new / old)), new - len(starts) + k)
                slots[pos] = symbol
                cursor = pos + 1
            converted.append(replace(row, slots=tuple(slots)))
        return Grid(meter, tuple(converted))


def beat_at(frame, start, end, slots):
    return min(slots - 1, max(0, int((frame - start) * slots / max(1, end - start))))


class BlockEditor(ttk.Frame):
    """A fixed palette and a scrollable canvas. Only visible bars have canvas items."""

    def __init__(self, parent, owner):
        super().__init__(parent, style="Alt.TFrame")
        self.owner = owner
        self.grid_data = Grid.blank()
        self.history = []
        self.cursor, self.playing = (0, 0), None
        self._drag = None
        self._group = 0
        self._text, self.font = owner._text, owner.font
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)
        self.root_name = tk.StringVar(self, "C")
        self.bass = tk.StringVar(self, "—")
        self.meter = tk.StringVar(self, "4/4")
        self.symbol, self.quality = "C", "major"
        options = ttk.Frame(self, style="Alt.TFrame")
        options.grid(row=0, sticky="ew")
        for col, (label, variable, choices, action) in enumerate((
            (self._text("근음", "Root"), self.root_name, CADENCE_TONICS, self._choose_note),
            (self._text("베이스", "Bass"), self.bass, ("—",) + CADENCE_TONICS, self._choose_note),
            (self._text("박자", "Meter"), self.meter, ("4/4", "3/4", "6/8"), self._change_meter),
        )):
            owner._label(options, label).grid(row=0, column=col*2, padx=(6 if col else 0, 4))
            box = ttk.Combobox(options, textvariable=variable, values=choices, state="readonly",
                               font=(self.font, 10), width=5)
            box.grid(row=0, column=col*2+1)
            box.bind("<<ComboboxSelected>>", action)
        options.columnconfigure(6, weight=1)
        self.chosen = owner._label(options, foreground="#70ebcf")
        self.chosen.grid(row=0, column=6, sticky="e")
        tools = ttk.Frame(self, style="Alt.TFrame")
        tools.grid(row=1, pady=5, sticky="ew")
        self.groups = []
        for i, (ko, en, _) in enumerate(GROUPS):
            self.groups.append(self._button(tools, self._text(ko, en), lambda i=i: self._category(i)))
        self._button(tools, self._text("쉼", "Rest"), lambda: self._tool("-"))
        self._button(tools, self._text("지우개", "Erase"), lambda: self._tool(None))
        self.undo_button = self._button(tools, self._text("되돌리기", "Undo"), self.undo)
        self.palette = tk.Canvas(self, height=77, width=1, background="#182430", highlightthickness=0)
        self.palette.grid(row=2, sticky="ew", pady=(0, 4))
        self.palette.bind("<Configure>", self._draw_palette)
        self.palette.bind("<ButtonPress-1>", self._pick)
        self.palette.bind("<B1-Motion>", self._drag_to)
        self.palette.bind("<ButtonRelease-1>", self._drop)
        self.board = tk.Canvas(self, height=100, width=1, background="#111c28", highlightthickness=0,
                               takefocus=True, yscrollincrement=1)
        self.board.grid(row=3, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(self, command=self.board.yview)
        scroll.grid(row=3, column=1, sticky="ns")
        self.board.configure(yscrollcommand=lambda a,b: self._scrolled(scroll, a, b))
        self.board.bind("<Configure>", self._redraw)
        self.board.bind("<MouseWheel>", lambda e: self.board.yview_scroll(-self.line if e.delta > 0 else self.line, "units"))
        self.board.bind("<Button-1>", self._click)
        self.board.bind("<Button-3>", lambda e: self._click(e, erase=True))
        self.board.bind("<space>", lambda e: self._place(self.cursor, self.symbol))
        self.board.bind("<Return>", lambda e: self._place(self.cursor, self.symbol))
        self.board.bind("<Delete>", lambda e: self._place(self.cursor, None))
        self.board.bind("<Control-z>", lambda e: self.undo())
        if sys.platform == "darwin":
            self.board.bind("<Button-2>", lambda e: self._click(e, erase=True))
            self.board.bind("<Control-Button-1>", lambda e: self._click(e, erase=True))
            self.board.bind("<Command-z>", lambda e: self.undo())
        for key, dx, dy in (("Left",-1,0),("Right",1,0),("Up",0,-1),("Down",0,1)):
            self.board.bind("<" + key + ">", lambda e, x=dx, y=dy: self._step(x,y))
        self.hint = owner._label(self)
        self.hint.grid(row=4, sticky="w", pady=(4, 0))
        self.scale = max(1, self.winfo_fpixels("1i") / 96)
        self.line = round(52 * self.scale)
        self.gutter = round(60 * self.scale)
        self._refresh()

    @staticmethod
    def _button(parent, label, command):
        button = ttk.Button(parent, style="Chart.TButton", text=label, command=command, width=0)
        button.pack(side="left", padx=(0, 4))
        return button

    def _category(self, index):
        self._group = index
        self.quality = GROUPS[index][2][0]
        self._choose_note()

    def _symbol(self, quality):
        bass = self.bass.get()
        return chord_block(self.root_name.get(), quality, "" if bass == "—" else bass)

    def _choose_note(self, _event=None):
        self._tool(self._symbol(self.quality))

    def _tool(self, value):
        self.symbol = value
        self._draw_palette()

    def _draw_palette(self, _event=None):
        c = self.palette
        c.delete("all")
        for i, button in enumerate(self.groups):
            button.configure(state="disabled" if self._group == i else "normal")
        label = {"-": self._text("쉼", "Rest"), None: self._text("지우개", "Eraser")}.get(self.symbol, self.symbol)
        self.chosen.configure(text=self._text("선택  ", "Selected  ") + label)
        types = GROUPS[self._group][2]
        self.tiles = []
        step = max(1, c.winfo_width() / 6)
        height = round((52 if self._group == 0 else 38) * self.scale)
        c.configure(height=height * ((len(types) + 5) // 6))
        for i, quality in enumerate(types):
            x, y = i % 6 * step, i // 6 * height
            symbol = self._symbol(quality)
            self.tiles.append((x, y, x+step-4, y+height-4, quality))
            chosen = symbol == self.symbol
            c.create_rectangle(x+1, y+1, x+step-4, y+height-4, fill="#136059" if chosen else "#26394b",
                               outline="#61f2cf" if chosen else "#4b6479", width=2 if chosen else 1)
            offset = 8 * self.scale if quality in BASIC_LABELS else 0
            if offset:
                sub = self._text(*BASIC_LABELS[quality])
                c.create_text(x+step/2-2, y+height*.72, text=sub,
                              font=(self.font, 8), fill="#abdbd7" if chosen else "#b6c9dc")
            c.create_text(x+step/2-2, y+height/2-2-offset, text=symbol, fill="#eafffb",
                          font=(self.font, self._size(symbol, step), "bold"))

    def _size(self, symbol, width):
        return max(8, min(13, int((width-9) / max(1, len(symbol)) / self.scale)))

    def _pick(self, event):
        self._drag = None
        for x, y, right, bottom, quality in self.tiles:
            if x <= event.x <= right and y <= event.y <= bottom:
                self.quality = quality
                self._tool(self._symbol(quality))
                self._drag = self.symbol
                return

    def _target(self, event):
        x = event.x_root - self.board.winfo_rootx()
        y = event.y_root - self.board.winfo_rooty()
        if not (self.gutter <= x < self.board.winfo_width() and 0 <= y < self.board.winfo_height()):
            return None
        row = int(self.board.canvasy(y) // self.line)
        if 0 <= row < len(self.grid_data.rows):
            return row, int((x-self.gutter) / self._pitch())
        return None

    def _drag_to(self, event):
        if self._drag:
            self.board.delete("drop")
            target = self._target(event)
            if target is not None:
                self.board.create_rectangle(*self._rect(*target), outline="#85ffdb", width=3, tags="drop")

    def _drop(self, event):
        self.board.delete("drop")
        target, symbol = self._target(event), self._drag
        self._drag = None
        if target is not None and symbol:
            self._place(target, symbol)

    def _click(self, event, erase=False):
        self.board.focus_set()
        target = self._target(event)
        if target is not None:
            self._place(target, None if erase else self.symbol)
        elif event.x < self.gutter:
            row = int(self.board.canvasy(event.y) // self.line)
            if 0 <= row < len(self.grid_data.rows):
                self.cursor = row, 0
                self.owner._seek_bar(row)
                self._redraw()

    def _place(self, target, symbol):
        self.cursor = target
        self.change(self.grid_data.place(*target, symbol))

    def _step(self, dx, dy):
        i, j = self.cursor
        self.cursor = (min(len(self.grid_data.rows)-1, max(0,i+dy)), min(self.slots-1, max(0,j+dx)))
        self._show_row(self.cursor[0])
        self._redraw()

    def _change_meter(self, _event):
        try:
            self.change(self.grid_data.with_meter(self.meter.get()))
        except ValueError as exc:
            self.meter.set(self.grid_data.meter)
            self.owner._message = str(exc)

    def append(self):
        self.owner._report(lambda: self.change(self.grid_data.append()))
        self.cursor = len(self.grid_data.rows)-1, 0
        self._show_row(self.cursor[0])
        self._redraw()

    def remove(self):
        self.change(self.grid_data.remove(self.cursor[0]))

    def undo(self):
        if self.history:
            self.change(self.history.pop(), remember=False)

    def change(self, data, *, remember=True):
        if self.grid_data != data:
            if remember:
                self.history = (self.history + [self.grid_data])[-64:]
            self.grid_data = data
            self.owner._changed()
        self._refresh()

    def _refresh(self):
        self.slots = meter_slots(self.grid_data.meter)
        self.meter.set(self.grid_data.meter)
        self.cursor = (min(self.cursor[0],len(self.grid_data.rows)-1), min(self.cursor[1],self.slots-1))
        self.undo_button.configure(state="normal" if self.history else "disabled")
        self.hint.configure(text=self._text(
            "블록을 끌거나 선택 후 칸을 클릭하세요. 빈 칸은 유지 · 우클릭은 지우기",
            "Drag a block or select it and click a beat. Blank holds · Right-click clears."))
        self._draw_palette()
        self.board.configure(scrollregion=(0,0,1,len(self.grid_data.rows)*self.line))
        self._redraw()

    def _pitch(self):
        return max(1, (self.board.winfo_width()-self.gutter) / self.slots)

    def _rect(self, i, j):
        x, y = self.gutter + self._pitch()*j, self.line*i
        return x+2, y+3, x+self._pitch()-3, y+self.line-3

    def _scrolled(self, scroll, a, b):
        scroll.set(a,b)
        self._redraw()

    def _redraw(self, _event=None):
        canvas = self.board
        if canvas.winfo_width() <= self.gutter:
            return
        canvas.delete("all")
        first = max(0, int(canvas.canvasy(0) // self.line))
        last = min(len(self.grid_data.rows), first + canvas.winfo_height() // self.line + 2)
        for i in range(first, last):
            row = self.grid_data.rows[i]
            y = i*self.line
            canvas.create_text(self.gutter/2, y+self.line/2, text=str(i+1),
                               fill="#a7c9e1", font=(self.font, 11, "bold"))
            if row.section:
                canvas.create_text(self.gutter/2, y+7*self.scale, text=row.section[:6],
                                   fill="#77e6c9", font=(self.font, 8))
            for j, symbol in enumerate(row.slots):
                playing = (i,j) == self.playing
                focus = self.cursor == (i,j)
                x1,y1,x2,y2 = self._rect(i,j)
                accent = j == 0 or self.slots == 6 and j == 3
                fill = "#14675d" if playing else "#274359" if symbol else "#192a3b"
                canvas.create_rectangle(x1,y1,x2,y2, fill=fill, width=2 if playing or focus else 1,
                                        outline="#71f6d0" if playing else "#a3cbea" if focus else "#43576c")
                if accent:
                    canvas.create_line(x1+1,y1+3,x1+1,y2-3,fill="#65cab8",width=2)
                text = self._text("쉼", "Rest") if symbol == "-" else symbol or "·"
                canvas.create_text((x1+x2)/2,(y1+y2)/2, text=text, fill="#fff0cc" if symbol else "#8297aa",
                                   font=(self.font,self._size(text,x2-x1),"bold"))

    def _show_row(self, row):
        top = self.board.canvasy(0)
        if row*self.line < top or (row+1)*self.line > top+self.board.winfo_height():
            self.board.yview_moveto(max(0,row-1)/len(self.grid_data.rows))

    def follow(self, playing):
        if self.playing != playing:
            self.playing = playing
            if playing:
                self._show_row(playing[0])
            self._redraw()
