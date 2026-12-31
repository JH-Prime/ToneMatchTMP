"""Local, playback-free guitar comparison. Only the separate NAM dialog can upload."""
from __future__ import annotations

import math
from pathlib import Path
import queue
import threading
import tkinter as tk
from tkinter import filedialog, ttk

from i18n import ui_font_family
import tone_match as tone


def open_tone_match(parent, language, path=None, start=0.0, end=0.0, features=None):
    """Open with a guitar-only file or with just a completed tone analysis."""
    return _ToneDialog(parent, language, path, start, end, features).window


def _times(start, end):
    start, end = float(start), float(end)
    if not math.isfinite(start) or not math.isfinite(end) or start < 0 or (end and end <= start):
        raise ValueError("Invalid excerpt")
    return start, end


def _analyze(path, start, end, library, language, cancel, messages):
    """Worker owns the decoder and IR reader. No Tk calls or playback."""
    failure = "audio_error"
    try:
        from engine import extract_features
        identity = tone.clip_identity(path)
        audio, rate = tone.read_guitar(path, start, end)
        if identity != tone.clip_identity(path):
            raise ValueError("Source changed")
        if cancel.is_set():
            return
        features = extract_features(audio, rate, language)
        messages.put(("knobs", tone.capture_adjustments(features)))
        if not library:
            messages.put(("done", None))
            return
        target = tone.guitar_profile(audio, rate)
        failure = "library_error"
        result = tone.compare_library(library, target, cancelled=cancel.is_set,
                                      progress=lambda count: messages.put(("progress", count)))
        messages.put(("identity", identity))
        messages.put(("done", result))
    except tone.ScanCancelled:
        return
    except Exception:
        # Do not put private filenames or decoder tracebacks in public diagnostics.
        messages.put((failure, None))


def _export(path, start, end, identity, library, match, target, cancel, messages):
    try:
        tone.apply_ir(path, start, end, identity, library, match, target, cancelled=cancel.is_set)
        messages.put(("saved", None))
    except tone.ScanCancelled:
        return
    except Exception:
        messages.put(("save_error", None))


class _Dial(tk.Canvas):
    """Manual scratch adjustment around the displayed recommendation in half dB steps."""

    def __init__(self, parent, name, font):
        super().__init__(parent, bg="#121b24", width=102, height=118, highlightthickness=1,
                         highlightcolor="#39d6a5", highlightbackground="#121b24",
                         takefocus=True, cursor="sb_v_double_arrow")
        self.name, self.font = name, font
        self.value = 0.0
        self.bind("<Configure>", lambda event: self.draw(self.value))
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<B1-Motion>", self._drag)
        for key, delta in (("Up", .5), ("Right", .5), ("Down", -.5), ("Left", -.5)):
            self.bind(f"<{key}>", lambda event, step=delta: self.draw(self.value + step))

    def _press(self, event):
        self.focus_set()
        self.drag_start = event.y_root, self.value

    def _drag(self, event):
        y, value = self.drag_start
        self.draw(value + round((y - event.y_root) / 8) * .5)

    def draw(self, value):
        self.value = max(-tone.MAX_TRIM, min(tone.MAX_TRIM, value))
        x, y = self.winfo_width() / 2, 56
        r = 28
        self.delete("all")
        self.create_text(x, 12, text=self.name, font=(self.font, 10, "bold"), fill="#edf4f7")
        self.create_oval(x-r+5, y-r+5, x+r-5, y+r-5, fill="#1e3041", width=0)
        angle = -135 * self.value / tone.MAX_TRIM
        for start, extent, color in ((225, -270, "#425569"), (90, angle, "#39d6a5")):
            self.create_arc(x-r, y-r, x+r, y+r, start=start, extent=extent,
                            width=4, style="arc", outline=color)
        rad = math.radians(90 + angle)
        self.create_line(x, y, x+20*math.cos(rad), y-20*math.sin(rad), width=3,
                         capstyle="round", fill="#edf4f7")
        label = f"{self.value:+.1f} dB" if self.value else "0.0 dB"
        self.create_text(x, 99, text=label, font=(self.font, 11, "bold"), fill="#5ff0c4")


class _ToneDialog:
    def __init__(self, parent, language, path, start, end, features):
        self.language = language
        self.path = Path(path) if path else None
        suggested = Path.home() / "ToneMatchTMP" / "IR" / "library.zip"
        self.library = suggested if suggested.is_file() else None
        self.matches = {}
        self.identity = None
        self.values = tone.capture_adjustments(features)
        self.cancel = threading.Event()
        self.pending = None
        self.thread = None
        self.window = win = tk.Toplevel(parent)
        win.title(self._t("기타 톤 비교", "Guitar tone matching"))
        win.configure(background="#121b24")
        win.transient(parent.winfo_toplevel())
        win.minsize(720, 565)
        win.protocol("WM_DELETE_WINDOW", self._close)
        win.bind("<Escape>", self._close)
        win.bind("<Destroy>", self._destroyed, add="+")
        self.font = ui_font_family(self.language)
        self.controls = []
        self.start = tk.StringVar(win, f"{start or 0:g}")
        self.end = tk.StringVar(win, f"{end or 0:g}")
        self.status = tk.StringVar(win)
        body = ttk.Frame(win, style="Panel.TFrame", padding=14)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)
        body.rowconfigure(6, weight=1)
        top = self._row(body, 0)
        self._heading(top, self._t("기타 단독 음원 · 최대 20초", "Isolated guitar · up to 20 s"))
        self._button(top, self._t("TONE3000 · NAM 검색", "TONE3000 · NAM search"), self._nam).pack(side="right")
        self._note(top, self._t("IR 비교는 내 PC에서만 실행", "IR matching stays local")).pack(side="right", padx=12)
        source = self._row(body, 1)
        self._button(source, self._t("파일 선택", "Choose file"), self._choose_audio).pack(side="left")
        for text, variable in reversed(((self._t("시작 (초)", "Start (s)"), self.start),
                                        (self._t("끝 (초)", "End (s)"), self.end))):
            field = ttk.Entry(source, width=7, textvariable=variable)
            field.pack(side="right")
            self.controls.append(field)
            self._note(source, text).pack(side="right", padx=6)
        self.audio_name = self._note(source, self.path.name if self.path else self._t("파일 미선택", "No file"))
        self.audio_name.configure(width=16, anchor="w")
        self.audio_name.pack(side="left", fill="x", expand=True, padx=8)
        header = self._row(body, 2)
        self._heading(header, "Quad Cortex  ·  Neural Capture")
        self._button(header, self._t("추천값 복원", "Reset suggestions"), self._reset).pack(side="right")
        self._note(header, self._t("위아래 드래그 또는 방향키", "Drag vertically or use arrows")).pack(side="right", padx=10)

        strip = self._row(body, 3)
        self.dials = {}
        for index, name in enumerate(self.values):
            strip.columnconfigure(index, weight=1, uniform="knobs")
            dial = _Dial(strip, name, self.font)
            dial.grid(row=0, column=index, sticky="ew")
            self.dials[name] = dial
        self._reset()
        self._note(body, self._t(
            "비슷한 캡처의 0 dB 기준 수동 조정 예시입니다. Volume은 직접 맞추세요. 기기로 전송하지 않습니다.",
            "Suggested trims from 0 dB on a similar capture. Match volume by ear. No hardware transfer."
        )).grid(row=4, column=0, sticky="w")

        ir = self._row(body, 5)
        self._heading(ir, self._t("캐비닛 IR", "Cabinet IR"))
        for label, command in ((self._t("해제", "Clear"), lambda: self._choose_library(None)),
                               (self._t("폴더", "Folder"), lambda: self._choose_library("folder")),
                               ("ZIP", lambda: self._choose_library("zip"))):
            self._button(ir, label, command).pack(side="right", padx=(4, 0))
        self.library_name = self._note(ir, self.library.name if self.library else self._t("선택 사항", "Optional"))
        self.library_name.configure(width=14, anchor="w")
        self.library_name.pack(side="left", fill="x", expand=True, padx=10)
        table = self._row(body, 6)
        table.columnconfigure(0, weight=1)
        table.rowconfigure(0, weight=1)
        self.tree = ttk.Treeview(table, show="headings", columns=("order", "name", "rate"), height=5,
                                 selectmode="browse")
        for key, label, width in (("order", "#", 42), ("name", self._t("IR 후보 · 상대 경로", "IR candidate · path"), 510),
                                  ("rate", self._t("샘플레이트", "Rate"), 112)):
            self.tree.heading(key, text=label)
            self.tree.column(key, width=width, stretch=key == "name", anchor="w" if key == "name" else "center")
        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.bind("<<TreeviewSelect>>", self._selection)
        self._note(body, self._t(
            "주파수 특성이 가까운 순서입니다. 연주와 이펙트에 따라 달라지며 원본 장비를 식별하지는 않습니다.",
            "Ranked by spectral shape. Playing and effects affect the results. These guesses cannot identify the rig."
        )).grid(row=7, column=0, sticky="w")
        footer = self._row(body, 8)
        self.run = ttk.Button(footer, text=self._t("로컬 분석", "Analyze locally"), style="Accent.TButton",
                              command=self._run_or_cancel)
        self.run.pack(side="right", padx=(10, 0))
        self.export = ttk.Button(footer, text=self._t("선택한 IR 적용 · WAV 저장", "Apply selected IR · Save WAV"),
                                 command=self._save, state="disabled")
        self.export.pack(side="right", padx=(5, 0))
        ttk.Label(footer, textvariable=self.status, style="Panel.TLabel", width=16,
                  font=(self.font, 9), wraplength=350).pack(side="left", fill="x", expand=True)
        self._ready(features is not None)
        for clock in (self.start, self.end):
            clock.trace_add("write", self._new_excerpt)

    def _t(self, ko, en):
        return en if self.language == "en" else ko

    def _row(self, parent, row):
        frame = ttk.Frame(parent, style="Panel.TFrame")
        frame.grid(row=row, column=0, sticky="nsew", pady=4)
        return frame

    def _heading(self, row, text):
        ttk.Label(row, text=text, style="CardTitle.TLabel", font=(self.font, 11, "bold")).pack(side="left")

    def _button(self, parent, text, command):
        button = ttk.Button(parent, text=text, command=command)
        self.controls.append(button)
        return button

    def _note(self, parent, text):
        return ttk.Label(parent, style="Muted.TLabel", text=text, font=(self.font, 9))

    def _ready(self, has_features=False):
        self.matches.clear()
        self.identity = None
        self.export.configure(state="disabled")
        self.tree.delete(*self.tree.get_children())
        if has_features:
            self.status.set(self._t("기존 분석의 추천값입니다. IR 비교는 파일과 폴더 또는 ZIP을 고르세요.",
                                    "Showing analysis suggestions. Choose guitar and a folder or ZIP for IR matching."))
        else:
            self.status.set(self._t("기타 구간을 2초 이상 고르세요. 끝이 0이면 시작부터 최대 20초를 분석합니다.",
                                    "Choose at least 2 seconds. End 0 uses up to 20 seconds from the start."))

    def _choose_audio(self):
        chosen = filedialog.askopenfilename(parent=self.window, filetypes=[
            (self._t("기타 음원", "Guitar audio"), "*.wav *.flac *.mp3 *.aiff *.aif *.ogg")])
        if chosen:
            self.path = Path(chosen)
            self.audio_name.configure(text=self.path.name)
            self.start.set("0")
            self.end.set("0")
            self._new_excerpt()

    def _new_excerpt(self, *_):
        self.values = tone.capture_adjustments(None)
        self._reset()
        self._ready()

    def _choose_library(self, kind):
        if kind:
            path = (filedialog.askdirectory(parent=self.window) if kind == "folder" else
                    filedialog.askopenfilename(parent=self.window, filetypes=[("ZIP", "*.zip")]))
            if not path:
                return
            self.library = Path(path)
        else:
            self.library = None
        self.library_name.configure(text=self.library.name if self.library else self._t("선택 사항", "Optional"))
        self._ready()

    def _reset(self):
        for name, dial in self.dials.items():
            dial.draw(self.values[name])

    def _selection(self, event):
        selection = self.tree.selection()
        enabled = bool(selection and selection[0] in self.matches and self.identity and not self.thread)
        self.export.configure(state="normal" if enabled else "disabled")
        if enabled and event is not None:
            path = self.tree.item(selection[0], "values")[1]
            self.status.set(path if len(path) <= 150 else "…" + path[-149:])

    def _save(self):
        selection = self.tree.selection()
        if self.thread or not self.identity or not selection or selection[0] not in self.matches:
            return
        match = self.matches[selection[0]]
        start, end = _times(self.start.get(), self.end.get())
        target = filedialog.asksaveasfilename(
            parent=self.window, defaultextension=".wav", filetypes=[("WAV", "*.wav")],
            initialfile=self.path.stem + "-IR.wav")
        if target and selection[0] in self.matches:
            self._start(_export, (self.path, start, end, self.identity, self.library, match, target),
                        self._t("선택한 IR을 적용하고 있습니다…", "Applying the selected IR…"))

    def _nam(self):
        from nam_ui import open_nam
        try:
            start, end = _times(self.start.get(), self.end.get())
        except ValueError:
            self.status.set(self._t("시작과 끝을 확인하세요.", "Check the start and end times."))
            return
        open_nam(self.window, self.language, self.path, start, end)

    def _run_or_cancel(self):
        if self.thread:
            self.cancel.set()
            self.run.configure(state="disabled")
            return
        try:
            start, end = _times(self.start.get(), self.end.get())
        except ValueError:
            self.status.set(self._t("시작과 끝을 확인하세요.", "Check the start and end times."))
            return
        if not self.path:
            self._choose_audio()
            if not self.path:
                return
            start = end = 0.0
        self._ready()
        self._start(_analyze, (self.path, start, end, self.library, self.language),
                    self._t("기타 음색을 분석하고 있습니다…", "Analyzing guitar…"))

    def _start(self, job, args, message):
        self.export.configure(state="disabled")
        self.cancel = threading.Event()
        self.messages = queue.SimpleQueue()
        self.thread = threading.Thread(
            target=job, args=(*args, self.cancel, self.messages),
            daemon=True,
        )
        for control in self.controls:
            control.configure(state="disabled")
        self.run.configure(text=self._t("취소", "Cancel"))
        self.status.set(message)
        try:
            self.thread.start()
        except RuntimeError:
            self._unlock()
            self.status.set(self._t("작업을 시작하지 못했습니다.", "Could not start the task."))
            return
        self.pending = self.window.after(100, self._poll)

    def _poll(self):
        self.pending = None
        while not self.messages.empty():
            kind, data = self.messages.get()
            if self.cancel.is_set():
                continue
            if kind == "identity":
                self.identity = data
            elif kind == "saved":
                self.status.set(self._t("IR을 적용한 구간을 새 WAV로 저장했습니다.", "Saved a new WAV with the selected IR."))
            elif kind == "save_error":
                self.status.set(self._t("저장 실패. 새 이름을 사용하거나 파일 변경 시 다시 분석하세요.",
                                        "Could not save. Choose a new name or rescan changed files."))
            elif kind == "knobs":
                self.values = data
                self._reset()
            elif kind == "progress":
                self.status.set(self._t(f"IR {data:,}개 비교 중…", f"Comparing {data:,} IRs…"))
            elif kind == "audio_error":
                self.status.set(self._t("음원과 구간을 확인하세요. 소리가 있는 기타 단독 구간이 2초 이상 필요합니다.",
                                        "Check the audio file and choose at least two seconds of audible guitar."))
            elif kind == "library_error":
                self.status.set(self._t("IR 파일을 열 수 없거나 한도(12,000개, 1GB)를 넘었습니다.",
                                        "Cannot open this IR library or it exceeds 12,000 entries or 1 GB."))
            elif kind == "done" and data is None:
                self.status.set(self._t("추천값을 표시했습니다. IR 비교는 ZIP 또는 폴더를 추가하세요.",
                                        "Suggested trims are ready. Add a ZIP or folder to compare IRs."))
            elif kind == "done" and not data.matches:
                self.status.set(self._t("사용 가능한 WAV 또는 AIFF 응답이 없습니다.",
                                        "No usable WAV or AIFF responses found."))
            elif kind == "done":
                for idx, match in enumerate(data.matches, 1):
                    row = self.tree.insert("", "end", values=(idx, match.name, f"{match.rate:,} Hz"))
                    self.matches[row] = match
                self.status.set(self._t(
                    f"IR {data.analyzed:,}개 비교 · {data.skipped:,}개 제외 · 후보를 선택해 WAV로 저장하세요.",
                    f"{data.analyzed:,} IRs compared · {data.skipped:,} skipped · Choose a row to save a WAV."))
        if self.thread.is_alive() or not self.messages.empty():
            self.pending = self.window.after(100, self._poll)
            return
        self._unlock()

    def _unlock(self):
        self.thread = None
        self._selection(None)
        if self.cancel.is_set():
            self.status.set(self._t("취소했습니다.", "Cancelled."))
        self.run.configure(state="normal", text=self._t("로컬 분석", "Analyze locally"))
        for control in self.controls:
            control.configure(state="normal")

    def _destroyed(self, event):
        if event.widget == self.window:
            self.cancel.set()
            if self.pending:
                self.window.after_cancel(self.pending)

    def _close(self, event=None):
        self.window.destroy()
