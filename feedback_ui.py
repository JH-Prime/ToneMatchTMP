"""Explicitly preview a private issue report or a correction to one chord interval."""
import queue
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText

from catalog import APP_VERSION
import feedback
from i18n import tr


class FeedbackDialog(tk.Toplevel):
    def __init__(self, parent, language, result=None, *, selected_bar=None, initial_index=None):
        super().__init__(parent)
        self.language = language
        self.result = result or {}
        self.last_report = None
        events = self.result.get("chord_voicing", {}).get("events", [])
        self.title(tr("feedback.open", language))
        self.transient(parent)
        self.columnconfigure(0, weight=1)
        self.body = ttk.Frame(self, padding=14)
        self.body.grid(sticky="nsew")
        self.body.columnconfigure(0, weight=1)
        self.tabs = ttk.Notebook(self.body)
        self.tabs.grid(sticky="ew")
        general = ttk.Frame(self.tabs, padding=8)
        general.columnconfigure(0, weight=1)
        self.tabs.add(general, text=self.t("일반 오류", "General issue"))
        ttk.Label(general, text=self.t("어떤 작업을 했나요?", "What were you doing?")).grid(sticky="w")
        self.operation = ttk.Entry(general, width=50)
        self.operation.grid(sticky="ew")
        ttk.Label(general, text=self.t("어떤 문제가 생겼나요?", "What happened?")).grid(sticky="w", pady=(9, 0))
        self.symptom = ScrolledText(general, height=5, width=50, wrap="word", font="TkDefaultFont")
        self.symptom.grid(sticky="ew")
        if events:
            chords = ttk.Frame(self.tabs, padding=8)
            self.tabs.add(chords, text=self.t("코드 구간", "Chord interval"))
            chords.columnconfigure(0, weight=1)
            offset = self.result.get("source", {}).get("start_seconds", 0)
            offset = self.result["chord_voicing"].get("source_start_seconds", offset)
            intervals = [f"{i+1} · {row['start_seconds']+offset:.2f}–{row['end_seconds']+offset:.2f} s · {row['symbol']}"
                         for i, row in enumerate(events)]
            self.interval = ttk.Combobox(chords, values=intervals, state="readonly", width=48)
            self.interval.grid(sticky="ew")
            bar_indices = [s.get("event_index") for s in (selected_bar or {}).get("segments", [])]
            first = next((i for i in bar_indices if type(i) is int and 0 <= i < len(events)), 0)
            self.interval.current(initial_index if initial_index is not None else first)
            self.interval.bind("<<ComboboxSelected>>", self._select_chord)
            self.judgment = ttk.Combobox(chords, state="readonly", values=(
                self.t("녹음에 맞게 수정", "Correction to the recording"), self.t("원래 판정이 맞음", "Original prediction is correct"),
                self.t("연주용 편곡", "Arrangement choice"), self.t("판단 어려움", "Uncertain")))
            self.judgment.grid(sticky="ew", pady=5)
            ttk.Label(chords, text=self.t("제안 코드", "Suggested chord")).grid(sticky="w")
            self.symbol = tk.StringVar(chords)
            ttk.Entry(chords, textvariable=self.symbol).grid(sticky="ew")
            self._select_chord()
            if initial_index is not None:
                self.tabs.select(chords)
        ttk.Label(self.body, text=self.t("곡명·개인정보·파일 경로는 입력하지 마세요. 다음 단계에서 제출 내용을 확인합니다.",
                  "Leave out song titles, personal details and file paths. Review the report before submitting."),
                  wraplength=395).grid(sticky="w", pady=8)
        actions = ttk.Frame(self.body)
        actions.grid(sticky="e")
        ttk.Button(actions, text=self.t("초안 열기", "Open draft"), command=self._open).pack(side="left")
        ttk.Button(actions, text=self.t("내용 미리보기", "Preview"), command=self._compose).pack(side="left", padx=(6, 0))

    def t(self, ko, en):
        return en if self.language == "en" else ko

    def _select_chord(self, _event=None):
        index = self.interval.current()
        original = self.result["chord_voicing"]["events"][index]["symbol"]
        value = self.result.get("chord_corrections", {}).get(str(index), original)
        self.symbol.set(value)
        self.judgment.current(1 if value == original else 0)

    def _compose(self):
        try:
            if self.tabs.index("current") == 0:
                details = {"operation": self.operation.get().strip(), "symptom": self.symptom.get("1.0", "end-1c").strip()}
                kind = "general"
            else:
                details = feedback.chord_details(self.result, self.interval.current(),
                                                 feedback.JUDGMENTS[self.judgment.current()], self.symbol.get())
                kind = "chord"
            if self.last_report is None or self.last_report["kind"] != kind or self.last_report["details"] != details:
                self.last_report = feedback.make_report(kind, details, APP_VERSION)
            self._preview(self.last_report)
        except (ValueError, TypeError, KeyError) as exc:
            messagebox.showerror(self.title(), self.t("입력 내용을 확인하세요.", "Check the report fields.") + "\n" + str(exc), parent=self)

    def _open(self):
        path = filedialog.askopenfilename(parent=self, filetypes=[("JSON", "*.json")])
        if path:
            try:
                self._preview(feedback.load_draft(path))
            except (ValueError, OSError) as exc:
                messagebox.showerror(self.title(), str(exc), parent=self)

    def _preview(self, payload):
        raw = feedback.serialize_payload(payload)
        preview = tk.Toplevel(self)
        preview.transient(self)
        preview.title(self.t("비공개 피드백 미리보기", "Private feedback preview"))
        preview.columnconfigure(0, weight=1)
        preview.rowconfigure(0, weight=1)
        display = ScrolledText(preview, width=59, height=18, wrap="word", font="TkDefaultFont")
        display.grid(sticky="nsew", padx=12, pady=8)
        display.insert("1.0", raw.decode("utf-8"))
        display.configure(state="disabled")
        intake = feedback.operator_intake()
        if intake:
            endpoint, operator, retention = intake
            notice = self.t("이 내용을 개발자가 비공개로 검토하여 오류 수정과 분석 개선에 사용합니다.",
                            "The maintainer will review this privately for bug fixes and analysis improvements.")
            notice += f"\n{operator} · {endpoint}\n{retention}"
        else:
            notice = self.t("비공개 접수 서버 연결 전입니다. 초안을 PC에 저장할 수 있습니다.",
                            "Private intake is not connected. You can save the draft on this PC.")
        status = tk.StringVar(preview, value=notice)
        ttk.Label(preview, textvariable=status, wraplength=410).grid(sticky="w", padx=12)
        actions = ttk.Frame(preview, padding=10)
        actions.grid(sticky="e")
        def save():
            path = filedialog.asksaveasfilename(parent=preview, defaultextension=".json",
                   initialfile="ToneMatch-feedback.json", filetypes=[("JSON", "*.json")])
            if path:
                try:
                    feedback.save_draft(path, payload)
                    status.set(self.t("PC에 초안을 저장했습니다.", "Draft saved on this PC.") + "\n" + notice)
                except (ValueError, OSError) as exc:
                    messagebox.showerror(preview.title(), str(exc), parent=preview)
        ttk.Button(actions, text=self.t("초안 저장", "Save draft"), command=save).pack(side="left")
        if intake:
            results = queue.Queue()
            def transfer():
                try:
                    results.put(feedback.send_report(endpoint, payload))
                except (ValueError, OSError):
                    results.put("unavailable")
            def poll():
                try:
                    state = results.get_nowait()
                except queue.Empty:
                    preview.after(100, poll)
                    return
                notices = {"accepted": self.t("비공개 접수 완료", "Accepted privately"),
                           "pending": self.t("접수 확인 중 · 같은 번호로 다시 확인할 수 있습니다.", "Pending. Retry with this receipt ID."),
                           "unavailable": self.t("접수 미확인 · 같은 초안으로 다시 시도하세요.", "Unconfirmed. Retry this draft.")}
                status.set(notices[state] + " · " + payload["submission_id"])
                if state != "accepted":
                    send.configure(state="normal")
            def start():
                if feedback.operator_intake() != intake:
                    send.configure(state="disabled")
                    status.set(self.t("접수처 설정이 바뀌었습니다. 미리보기를 다시 여세요.",
                                      "Private intake settings changed. Reopen the preview."))
                    return
                send.configure(state="disabled")
                status.set(self.t("접수 확인 중…", "Contacting private intake…"))
                threading.Thread(target=transfer, daemon=True).start()
                preview.after(100, poll)
            send = ttk.Button(actions, text=self.t("동의하고 비공개 제출", "Consent and submit privately"), command=start)
            send.pack(side="left", padx=6)
        preview.grab_set()
