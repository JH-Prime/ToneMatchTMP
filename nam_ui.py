"""Manual TONE3000 search. Only the confirm button may authorize a single upload."""
from pathlib import Path
import queue
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import webbrowser

import nam_match as nam


_MESSAGES = {
    "range": ("시작·끝을 확인하세요. 기타나 베이스 단독 연주 2~30초를 선택하세요.",
              "Choose 2–30 seconds of isolated guitar or bass."),
    "audio": ("파일을 읽을 수 없거나 선택한 구간에 소리가 없습니다.",
              "Cannot read this recording or the selected section is silent."),
    "configuration": ("이 빌드에는 앱 연결 설정이 없습니다. 검색용 WAV를 저장한 뒤 웹에서 검색하세요.",
                      "App sign-in is not configured. Save a WAV and search on the website."),
    "busy": ("TONE3000이 혼잡합니다. 잠시 뒤에 다시 시도하세요.", "TONE3000 is busy. Try again later."),
    "denied": ("TONE3000 연결 권한을 확인하세요.", "Check your TONE3000 access permissions."),
    "expired": ("연결 시간이 만료됐습니다. 다시 로그인하세요.", "Session expired. Please sign in again."),
    "network": ("TONE3000 연결에 실패했습니다. 자동 재전송하지 않습니다.",
                "Could not reach TONE3000. Your request will not be retried automatically."),
    "response": ("TONE3000 응답을 확인할 수 없습니다.", "Could not verify the TONE3000 response."),
    "write": ("새 파일 이름과 저장 위치를 확인하세요.", "Choose a new file name and check the destination."),
}


def _range(start, end):
    try:
        start, end = max(0, float(start)), float(end or 0)
        return start, min(start + 6, end) if end > start else start + 6
    except (TypeError, ValueError):
        return 0, 6


def open_nam(parent, language, path=None, start=0, end=0):
    return _Dialog(parent, language, path, start, end)


class _Dialog(tk.Toplevel):
    def __init__(self, parent, language, path, start, end):
        super().__init__(parent)
        self.language = language
        self.title("TONE3000 · Tone2Vec")
        self.transient(parent.winfo_toplevel())
        self.configure(bg="#121b24")
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self.account = self.pending = None
        self.cancel = threading.Event()
        self.events = queue.SimpleQueue()
        self.bind("<Destroy>", self._destroyed)
        self.bind("<Escape>", lambda _event: self.destroy())
        frame = ttk.Frame(self, padding=14)
        frame.grid(sticky="nsew")
        frame.columnconfigure(0, weight=1)
        ttk.Label(frame, text="Tone2Vec  ·  Powered by TONE3000", style="Accent.TLabel").grid(sticky="w")
        ttk.Label(frame, text=self.t(
            "기타나 베이스 한 악기만 담긴 2~30초 구간으로 비슷한 NAM A2 앰프를 찾습니다.\n"
            "웹 검색은 WAV를 저장하고 TONE3000의 검색창에서 Audio를 선택하세요.",
            "Find similar NAM A2 amps from 2–30 seconds of solo guitar or bass.\n"
            "For web search, save a WAV and choose Audio on TONE3000."), wraplength=585).grid(sticky="w", pady=6)
        source = ttk.Frame(frame)
        source.grid(sticky="ew")
        source.columnconfigure(0, weight=1)
        self.path = tk.StringVar(self, str(path or ""))
        ttk.Label(source, textvariable=self.path, width=42, wraplength=400).grid(row=0, column=0, sticky="ew")
        choose = ttk.Button(source, text=self.t("파일 선택", "Choose file"), command=self._choose)
        choose.grid(row=0, column=1, padx=(6, 0))
        times = ttk.Frame(frame)
        times.grid(sticky="w", pady=7)
        first, last = _range(start, end)
        self.start, self.end = tk.StringVar(self, f"{first:.3f}"), tk.StringVar(self, f"{last:.3f}")
        self.controls = [choose]
        for label, value in ((self.t("시작 (초)", "Start (s)"), self.start), (self.t("끝 (초)", "End (s)"), self.end)):
            ttk.Label(times, text=label).pack(side="left")
            field = ttk.Entry(times, textvariable=value, width=10)
            field.pack(side="left", padx=(4, 14))
            self.controls.append(field)
        actions = ttk.Frame(frame)
        actions.grid(sticky="ew")
        save = ttk.Button(actions, text=self.t("검색용 WAV 저장", "Save search WAV"), command=lambda: self._prepare("save"))
        save.pack(side="left")
        self.controls.append(save)
        ttk.Button(actions, text=self.t("TONE3000 웹 열기", "Browse TONE3000"),
                   command=lambda: webbrowser.open(nam.SITE)).pack(side="left", padx=6)
        ttk.Button(actions, text=self.t("닫기", "Close"), command=self.destroy).pack(side="right")
        ttk.Separator(frame).grid(sticky="ew", pady=10)
        self.note = tk.StringVar(self)
        self.enabled = bool(nam.client_id())
        if self.enabled:
            bar = ttk.Frame(frame)
            bar.grid(sticky="ew")
            self.connect = ttk.Button(bar, text=self.t("계정 연결", "Connect"), command=self._connect)
            self.connect.pack(side="left")
            self.activate = ttk.Button(bar, text=self.t("인증 페이지", "Activate"), state="disabled",
                                       command=lambda: webbrowser.open(nam.ACTIVATE))
            self.activate.pack(side="left", padx=6)
            self.find = ttk.Button(bar, text=self.t("전송 구간 확인", "Review excerpt"), state="disabled",
                                   command=lambda: self._prepare("review"), style="Accent.TButton")
            self.find.pack(side="right")
            self.controls.append(self.connect)
            self.note.set(self.t("계정을 연결한 뒤 구간을 확인하고 직접 전송하세요.",
                                 "Sign in to review and submit the excerpt."))
        else:
            self.note.set(self.t(*_MESSAGES["configuration"]))
        ttk.Label(frame, textvariable=self.note, wraplength=570, justify="left").grid(sticky="w", pady=6)
        ttk.Label(frame, text=self.t("TONE3000은 업로드한 녹음을 서버에 저장합니다. 창을 닫아도 이미 보낸 내용은 남습니다.",
                                     "TONE3000 stores uploaded recordings. Closing does not undo an upload."),
                  wraplength=570).grid(sticky="w")
        self.results = ttk.Frame(frame)
        self.results.grid(sticky="ew")
        self.results.columnconfigure(0, weight=1)
        for value in (self.path, self.start, self.end):
            value.trace_add("write", self._clear)

    def t(self, ko, en):
        return en if self.language == "en" else ko

    def _destroyed(self, event):
        if event.widget is self:
            self.cancel.set()
            self.account = None
            if self.pending is not None:
                self.after_cancel(self.pending)

    def _clear(self, *_):
        for child in self.results.winfo_children():
            child.destroy()

    def _choose(self):
        path = filedialog.askopenfilename(parent=self, filetypes=[
            ("Audio", "*.wav *.flac *.mp3 *.ogg *.aiff *.aif")])
        if path:
            self.path.set(path)
            self.start.set("0")
            self.end.set("6")

    def _busy(self, busy):
        for widget in self.controls:
            widget.configure(state="disabled" if busy else "normal")
        if self.enabled:
            self.find.configure(state="normal" if self.account and not busy else "disabled")
            if not busy:
                self.activate.configure(state="disabled")

    def _run(self, action, operation):
        self._busy(True)
        self._clear()
        self.note.set(self.t("처리 중…", "Working…"))
        events = self.events

        def worker():
            try:
                result = operation()
            except nam.MatchError as error:
                events.put(("error", str(error)))
            except Exception:
                events.put(("error", "response"))
            else:
                events.put((action, result))

        threading.Thread(target=worker, daemon=True).start()
        self.pending = self.after(100, self._poll)

    def _poll(self):
        self.pending = None
        try:
            action, result = self.events.get_nowait()
        except queue.Empty:
            action = result = None
        if action == "code":
            self.activate.configure(state="normal")
            self.note.set(self.t("인증 페이지에서 이 코드를 입력하세요.  ", "Enter this code at the activation page.  ") + result)
        if action in (None, "code"):
            self.pending = self.after(100, self._poll)
            return
        if action == "login":
            self.account = result
            self.connect.configure(text=self.t("연결 해제", "Disconnect"))
            self.note.set("TONE3000  ·  @" + result.name)
        elif action == "error":
            if result == "expired" and self.account:
                self._disconnect()
            self.note.set(self.t(*_MESSAGES.get(result, _MESSAGES["response"])))
        elif action == "save":
            self._save(result)
        elif action == "review":
            if self._confirm(result):
                return
        elif action == "found":
            self._show(result)
        if not self.cancel.is_set():
            self._busy(False)

    def _disconnect(self):
        self.account = None
        self.connect.configure(text=self.t("계정 연결", "Connect"))
        self._clear()
        self._busy(False)
        self.note.set(self.t("연결을 해제했습니다.", "Disconnected."))

    def _connect(self):
        if self.account:
            self._disconnect()
            return
        events, cancel = self.events, self.cancel
        self._run("login", lambda: nam.login(lambda code: events.put(("code", code)), cancel))

    def _prepare(self, action):
        path, start, end = self.path.get(), self.start.get(), self.end.get()
        if not path:
            self._choose()
            if not self.path.get():
                return
            path, start, end = self.path.get(), self.start.get(), self.end.get()
        self._run(action, lambda: nam.excerpt(path, start, end))

    def _save(self, wav):
        path = filedialog.asksaveasfilename(parent=self, defaultextension=".wav", initialfile="guitar.wav",
                                            confirmoverwrite=False,
                                            filetypes=[("WAV", "*.wav")])
        try:
            if path and Path(path).suffix.lower() != ".wav":
                raise OSError("WAV required")
            if path:
                with Path(path).open("xb") as out:
                    out.write(wav)
            self.note.set(self.t("로컬 저장 완료", "Saved locally") if path else "")
        except OSError:
            self.note.set(self.t(*_MESSAGES["write"]))

    def _confirm(self, wav):
        account, cancel = self.account, self.cancel
        if not account or time.monotonic() >= account.expires:
            self._disconnect()
            self.note.set(self.t(*_MESSAGES["expired"]))
            return False
        seconds = (len(wav) - 44) / (3 * 48000)
        start = float(self.start.get())
        prompt = (f"@{account.name}\n{Path(self.path.get()).name}\n{start:.3f} – {start+seconds:.3f} s\n\n" +
                  self.t("기타나 베이스 단독 녹음이며 업로드할 권한이 있습니까?\n"
                         "확인하면 위 구간만 TONE3000으로 보내며 서비스가 녹음을 저장합니다. 동의하고 검색할까요?",
                         "Is this isolated guitar or bass with permission to upload?\n"
                         "TONE3000 receives and stores this excerpt. Agree and search?"))
        accepted = messagebox.askyesno("TONE3000 · Tone2Vec", prompt, default="no", parent=self)
        if cancel.is_set() or not accepted:
            if not cancel.is_set():
                self.note.set(self.t("전송하지 않았습니다.", "Nothing sent."))
            return False
        self._run("found", lambda: nam.search(account, wav, consent=accepted, cancel=cancel))
        return True

    def _show(self, rows):
        self.note.set(f"TONE3000  ·  @{self.account.name}  ·  " +
                      self.t(f"유사한 NAM A2 후보 {len(rows)}개", f"{len(rows)} similar NAM A2 models"))
        for index, item in enumerate(rows):
            label = f"{item.title}   ·   {item.model}\n@{item.creator}   ·   {item.gear}   ·   {item.license}"
            ttk.Label(self.results, text=label, wraplength=440).grid(row=index, column=0, sticky="w", pady=4)
            ttk.Button(self.results, text=self.t("상세 보기", "Details"),
                       command=lambda url=item.url: webbrowser.open(url)).grid(row=index, column=1, padx=(12, 0))
