"""마디별 가사 편집과 단일 코드의 이론상 연주 예시."""
import re
import tkinter as tk
from tkinter import messagebox, ttk

from chart_reading import playing_shift, shape_label
from chord_edits import parse_symbol, validated_lyrics
from chord_positions import POSITIONS
from guitar_shapes import STANDARD_TUNING_MIDI, candidate_shapes


def example(symbol, tuning=0, capo=0):
    """연주 코드의 구성음과 베이스를 모두 만족하는 후보 중 더 많은 줄을 쓰는 운지를 고른다."""
    shift = playing_shift(tuning, capo)
    name = shape_label(symbol, shift)
    try:
        chord = parse_symbol(name)
    except ValueError:
        return None
    root = chord["root_pc"]
    if root is None:
        return None
    bass = root if chord["bass_pc"] is None else chord["bass_pc"]
    required = set(chord["pitch_classes"]) | {bass}
    generated = candidate_shapes(bass, chord["chord_type"], [(pc - bass) % 12 for pc in sorted(required)])
    candidates = []
    if generated:
        candidates.append(tuple(-1 if f == "x" else f for f in generated[0]["frets_low_e_to_high_e"]))
    suffix = re.sub(r"^[A-G][b#]?", "", name)
    if suffix in POSITIONS:
        candidates.append(tuple(-1 if f == "x" else int(f, 16) for f in POSITIONS[suffix][root]))
    best = None
    for frets in candidates:
        notes = [m + f for m, f in zip(STANDARD_TUNING_MIDI, frets) if f >= 0]
        if (not notes or min(notes) % 12 != bass or {m % 12 for m in notes} != required
                or max(frets) + capo > 24):
            continue
        if best is None or len(notes) > len(best["midi"]):
            best = dict(name=name, sound=symbol, frets=frets, midi=tuple(sorted(m - shift for m in notes)))
    return best


def draw_example(canvas, data, font, ko, *, symbol="?"):
    """실제 기타보다 한 옥타브 높게 기보하는 높은음자리표와 여섯 줄 TAB을 그린다."""
    canvas.delete("all")
    ink, accent, line = "#eff6ff", "#85e5ce", "#7e92a7"
    # Align the chord heading with the notes and the fret column, as on a guitar score.
    name = data["name"] if data else symbol
    canvas.create_text(207, 19, text=name, fill="#ffebbf", font=(font, -22, "bold"))
    if data and name != data["sound"]:
        canvas.create_text(207, 42, text=("실음 " if ko else "Sound ") + data["sound"],
                           fill="#bfcede", font=(font, -13))
    if not data:
        canvas.configure(height=293)
        canvas.create_text(206, 137, text="표시할 운지 예시가 없습니다." if ko else "No matching shape.",
                           fill=ink, font=(font, 11))
        return
    # E4 on the bottom line is MIDI 52 in the sounding guitar register.
    # Both extremes must include the actual notes, even for octave shifts.
    pitches = []
    for midi in sorted(set(data["midi"])):
        octave, pc = divmod(midi, 12)
        step = (octave - 4)*7 + (0, 0, 1, 1, 2, 3, 3, 4, 4, 5, 5, 6)[pc] - 2
        pitches.append((step, pc in (1, 3, 6, 8, 10)))
    scale = 6
    baseline = max(126, 66 + pitches[-1][0]*scale)
    lowest = baseline - pitches[0][0]*scale
    first_string = max(baseline + 60, lowest + 30)
    canvas.configure(height=first_string + 5*18 + 17)
    for j in range(5):
        y = baseline - 2*scale*j
        canvas.create_line(42, y, 370, y, fill=line)
    canvas.create_text(70, baseline-4*scale, text="𝄞", font=("Segoe UI Symbol", -50), fill=ink)
    canvas.create_text(70, baseline+24, text="8", font=(font, -12), fill=ink)
    last, displaced = -100, False
    accidental_rows = []
    for step, sharp in pitches:
        displaced = step - last < 2 and not displaced
        last = step
        x, y = (223 if displaced else 207), baseline - step*scale
        for i in (range(10, step+1, 2) if step >= 10 else range(-2, step-1, -2)):
            canvas.create_line(x-12, baseline-i*scale, x+12, baseline-i*scale, fill=ink)
        if sharp:
            # Reuse a column once two sharp signs have room between them.
            column = next((i for i, row in enumerate(accidental_rows) if row-y >= 20), len(accidental_rows))
            if column == len(accidental_rows):
                accidental_rows.append(y)
            else:
                accidental_rows[column] = y
            canvas.create_text(184-18*column, y, text="♯", fill=ink, font=("Segoe UI Symbol", -15))
        canvas.create_oval(x-6, y-4, x+6, y+4, fill="#162433", outline=accent, width=2)
    for j, fret in enumerate(reversed(data["frets"])):
        y = first_string + j*18
        canvas.create_text(28, y, text=str(j+1), font=(font, -12), fill=line)
        canvas.create_line(42, y, 370, y, fill=line)
        canvas.create_rectangle(192, y-8, 222, y+8, fill="#162433", outline="")
        canvas.create_text(207, y, text="×" if fret < 0 else str(fret), fill=line if fret < 0 else accent,
                           font=(font, -14, "bold"))

def open_notes(app):
    """마디를 이동하며 가사를 작성하고 선택한 코드 한 개의 운지만 미리 본다."""
    bars = list(app.chart_bars.values())
    ko = app.language == "ko"
    if not bars or not app.result:
        messagebox.showinfo("ToneMatch TMP", "먼저 코드를 분석하세요." if ko else "Analyze chords first.")
        return
    current = next((i for i, bar in enumerate(bars) if bar == app.selected_chart_bar), 0)
    lyrics = dict(app.result.get("bar_lyrics", {}))
    window = tk.Toplevel(app.root)
    window.title("가사 · 연주 예시" if ko else "Lyrics and example")
    window.transient(app.root)
    window.configure(bg="#162433")
    panel = ttk.Frame(window, style="Alt.TFrame", padding=12)
    panel.pack(fill="both", expand=True)
    panel.columnconfigure(1, weight=1)
    title = tk.StringVar(window)
    entry = ttk.Entry(panel)
    selector = ttk.Combobox(panel, state="readonly")
    canvas = tk.Canvas(panel, bg="#162433", width=412, height=293, highlightthickness=0)

    def label(text, row):
        """긴 안내 문구는 대화창 폭 안에서 줄바꿈한다."""
        ttk.Label(panel, text=text, background="#162433", foreground="#c6d6e5", wraplength=405,
                  font=(app.ui_font, 9)).grid(row=row, column=0, columnspan=3, sticky="ew", pady=5)

    def draw(_event=None):
        """현재 선택과 튜닝으로 단일 예시를 그린다."""
        segment = bars[current]["segments"][selector.current()]
        draw_example(canvas, example(segment["label"], app.chart_tuning, app.chart_capo), app.ui_font, ko,
                     symbol=shape_label(segment["label"], app._shape_shift()))

    def show():
        """직접 고친 코드와 해당 마디에 입력한 가사를 읽는다."""
        bar = bars[current]
        key = str(bar["number"])
        title.set(f"{key} 마디" if ko else f"Bar {key}")
        entry.delete(0, "end")
        entry.insert(0, lyrics.get(key, ""))
        prev.configure(state="normal" if current else "disabled")
        nxt.configure(state="normal" if current+1 < len(bars) else "disabled")
        selector.configure(values=[f'{s["start_beat"]:g}  ·  {shape_label(s["label"], app._shape_shift())}'
                                   for s in bar["segments"]])
        cue = app.active_cue
        if bar == app.selected_chart_bar:
            selector.current(app.selected_segment)
        else:
            selector.current(cue.index if cue and cue.bar == bar["number"] else 0)
        draw()

    def move(step):
        """비어 있는 줄은 지우고 적용할 때에만 원래 결과에 변경을 반영한다."""
        nonlocal current, lyrics
        key = str(bars[current]["number"])
        try:
            lyrics = validated_lyrics({**lyrics, key: entry.get()})
        except ValueError as exc:
            messagebox.showwarning("ToneMatch TMP", str(exc), parent=window)
            return
        if step:
            current += step
            show()
        else:
            app.result["bar_lyrics"] = lyrics
            app._save_recent_edits()
            window.destroy()

    prev = ttk.Button(panel, text="‹", width=4, command=lambda: move(-1))
    nxt = ttk.Button(panel, text="›", width=4, command=lambda: move(1))
    prev.grid(row=0, column=0)
    nxt.grid(row=0, column=2)
    ttk.Label(panel, textvariable=title, anchor="center", background="#162433",
              foreground="#85e5ce", font=(app.ui_font, 13, "bold")).grid(row=0, column=1)
    label("마디별 가사  ·  오래 보관하려면 적용 후 JSON으로 저장하세요." if ko else
          "Lyrics by bar number. For long-term use, apply and save as JSON.", 1)
    entry.grid(row=2, column=0, columnspan=3, sticky="ew")
    label("박 · 연주 코드   /   오선보와 TAB은 이론상 운지 예시입니다. 실제 연주와 다를 수 있습니다."
          if ko else "Beat · Shape   /   Staff and TAB show a suggested fingering. The performance may differ.", 3)
    selector.grid(row=4, column=0, columnspan=3, sticky="ew")
    selector.bind("<<ComboboxSelected>>", draw)
    canvas.grid(row=5, column=0, columnspan=3)
    label((f"튜닝 {app.chart_tuning:+d}  ·  카포 {app.chart_capo}  ·  1번 줄이 위, ×는 뮤트" if ko else
           f"Tuning {app.chart_tuning:+d}  ·  Capo {app.chart_capo}  ·  String 1 on top, × muted"), 6)
    ttk.Button(panel, text="가사 적용" if ko else "Apply lyrics", style="Accent.TButton",
               command=lambda: move(0)).grid(row=7, column=0, columnspan=3, sticky="ew")
    show()
    window.grab_set()
    entry.focus_set()
