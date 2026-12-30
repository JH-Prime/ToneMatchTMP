"""코드표와 분리된 악기 믹서 창. 모델·파일 작업은 MixerSession이 소유한다."""

from pathlib import Path
import tkinter as tk
from help_ui import help_button
import youtube_input
from tkinter import ttk, filedialog

from chord_chart import uncertainty_description
from i18n import tr
from separator import SEPARATOR_STEMS
from voicing import pitch_class_names


class MixerWindow(tk.Toplevel):
    """6개 추정 분리음의 레벨·모니터·WAV 저장을 명시적으로 조작한다."""

    def __init__(self, parent, session, request, language, colors, can_start, *, link_options=None):
        """창을 여는 것만으로 추론하거나 오디오 장치를 열지 않는다."""
        super().__init__(parent)
        self.session, self.request, self.language = session, request, language
        self.can_start = can_start
        self.link_options = link_options
        self.title(tr("mixer.title", language))
        self.geometry("760x540")
        self.minsize(640, 400)
        self.configure(background=colors["panel_alt"])
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda event: self.close())
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        canvas = tk.Canvas(self, background=colors["panel_alt"], highlightthickness=0)
        canvas.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        canvas.configure(yscrollcommand=scroll.set)
        content = ttk.Frame(canvas, padding=12, style="Alt.TFrame")
        item = canvas.create_window(0, 0, window=content, anchor="nw")
        content.columnconfigure(1, weight=1)
        content.bind("<Configure>", lambda event: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda event: canvas.itemconfigure(item, width=event.width))
        self.canvas = canvas
        source, start, end, _compute = request
        name = "YouTube" if youtube_input.is_link(source) else Path(source).name
        label = f"{name}  |  {start:g}–{end:g}s" if source else tr("error.stem_choose_source", language)
        ttk.Label(content, text=label, style="Alt.TLabel", wraplength=620).grid(
            row=0, column=0, columnspan=6, sticky="w")
        ttk.Label(content, text=tr("mixer.notice", language), style="Alt.TLabel",
                  wraplength=620).grid(row=1, column=0, columnspan=6, sticky="ew", pady=(6, 10))
        self.prepare_button = ttk.Button(content, text=tr("mixer.prepare", language), command=self.prepare)
        self.prepare_button.grid(row=2, column=0, columnspan=3, sticky="w", pady=(0, 8))
        self.guitar_button = ttk.Button(content, command=self.analyze_guitar)
        self.guitar_button.grid(row=2, column=3, columnspan=2, padx=4, pady=(0, 8))
        self.cancel_button = ttk.Button(content, text=tr("play.cancel", language), command=session.cancel)
        self.cancel_button.grid(row=2, column=5, sticky="e", pady=(0, 8))
        self.channels, self.mix_widgets = {}, []
        self.save_buttons = []
        controls, original = session.state.controls()
        for row, name in enumerate(SEPARATOR_STEMS, 3):
            values = controls[name]
            variables = {"gain": tk.DoubleVar(self, value=values["gain"]),
                         "mute": tk.BooleanVar(self, value=values["mute"]),
                         "solo": tk.BooleanVar(self, value=values["solo"]),
                         "level": tk.StringVar(self, value=f'{values["gain"] * 100:.0f}%')}
            self.channels[name] = variables
            ttk.Label(content, text=tr(f"stem.{name}", language), style="Alt.TLabel").grid(
                row=row, column=0, sticky="w", padx=(0, 10))
            scale = ttk.Scale(content, from_=0, to=2, variable=variables["gain"],
                              command=lambda value: self.change_mix())
            scale.grid(row=row, column=1, sticky="ew", pady=8)
            ttk.Label(content, textvariable=variables["level"], width=5, style="Alt.TLabel").grid(row=row, column=2)
            self.mix_widgets.append(scale)
            for column, flag in ((3, "mute"), (4, "solo")):
                control = ttk.Checkbutton(content, text=tr(f"mixer.{flag}", language),
                                          variable=variables[flag], command=self.change_mix, style="Alt.TCheckbutton")
                control.grid(row=row, column=column, padx=4)
                self.mix_widgets.append(control)
            save = ttk.Button(content, text="WAV…", command=lambda stem=name: self.export(stem))
            save.grid(row=row, column=5)
            self.save_buttons.append(save)
        self.original_var = tk.BooleanVar(self, value=original)
        self.original_button = ttk.Checkbutton(content, text=tr("mixer.original", language),
                                              variable=self.original_var, command=self.change_mix,
                                              style="Alt.TCheckbutton")
        self.original_button.grid(row=9, column=0, columnspan=6, sticky="w", pady=(10, 3))
        self.mix_widgets.append(self.original_button)
        self.ready_var = tk.StringVar(self)
        ttk.Label(content, textvariable=self.ready_var, style="Alt.TLabel", wraplength=620).grid(
            row=10, column=0, columnspan=6, sticky="ew", pady=6)
        self.displayed_guitar = None
        self.guitar_panel = ttk.Frame(content, style="Alt.TFrame")
        self.guitar_panel.grid(row=11, column=0, columnspan=6, sticky="ew")
        self.guitar_panel.columnconfigure(0, weight=1)
        self.guitar_table = ttk.Treeview(self.guitar_panel, columns=("chord", "time"),
                                         show="headings", selectmode="browse", height=6)
        self.guitar_table.heading("chord", text=tr("mixer.guitar_chord", language))
        self.guitar_table.heading("time", text=tr("mixer.guitar_time", language))
        self.guitar_table.grid(row=0, column=0, sticky="ew")
        scroll = ttk.Scrollbar(self.guitar_panel, command=self.guitar_table.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.guitar_table.configure(yscrollcommand=scroll.set)
        self.guitar_table.bind("<<TreeviewSelect>>", self.show_guitar_evidence)
        self.guitar_detail = tk.StringVar(self)
        ttk.Label(self.guitar_panel, textvariable=self.guitar_detail, style="Alt.TLabel",
                  wraplength=600, justify="left").grid(row=1, column=0, sticky="ew", pady=6)
        ttk.Button(self.guitar_panel, text=tr("feedback.open", language), command=self.guitar_feedback).grid(
            row=2, column=0, sticky="e")
        self.guitar_panel.grid_remove()
        footer = ttk.Frame(self, padding=12, style="Alt.TFrame")
        footer.grid(row=1, column=0, columnspan=2, sticky="ew")
        footer.columnconfigure(2, weight=1)
        self.play_button = ttk.Button(footer, text=tr("mixer.play", language), command=self.toggle)
        self.play_button.grid(row=0, column=0, padx=(0, 6))
        self.stop_button = ttk.Button(footer, text=tr("play.stop", language), command=session.stop)
        self.stop_button.grid(row=0, column=1)
        self.position_var = tk.DoubleVar(self, value=0)
        self.seek = ttk.Scale(footer, from_=0, to=1, variable=self.position_var)
        self.seek.grid(row=0, column=2, sticky="ew", padx=8)
        self.seek.bind("<ButtonRelease-1>", self.seek_audio)
        self.seek.bind("<KeyRelease>", self.seek_audio)
        self.export_button = ttk.Button(footer, text=tr("mixer.export", language), command=self.export)
        self.export_button.grid(row=0, column=3)
        help_button(footer, 'mixer', language).grid(row=0, column=4, padx=(4, 0))
        help_button(content, 'guitar', language).grid(row=2, column=6, pady=(0, 8))
        self.progress = ttk.Progressbar(footer, maximum=100)
        self.progress.grid(row=1, column=0, columnspan=4, sticky="ew", pady=(10, 4))
        self.status_var = tk.StringVar(self)
        ttk.Label(footer, textvariable=self.status_var, style="Alt.TLabel", wraplength=660).grid(
            row=2, column=0, columnspan=4, sticky="ew")
        self.refresh()

    def prepare(self):
        """명시적인 버튼으로만 선택한 파일 또는 허용된 링크의 구간을 분리한다."""
        if not self.can_start():
            self.status_var.set(tr("dialog.wait_for_task", self.language))
            return
        try:
            source, start, end, compute = self.request
            options = {}
            if youtube_input.is_link(source):
                options = self.link_options(source) if self.link_options else None
                if options is None:
                    return
            self.session.prepare(source, start, end, compute=compute, language=self.language, **options)
            for variables in self.channels.values():
                variables["gain"].set(1)
                variables["mute"].set(False)
                variables["solo"].set(False)
            self.original_var.set(False)
            self.change_mix()
        except (OSError, ValueError, RuntimeError) as exc:
            self.session.error = str(exc)
        self.refresh()

    def change_mix(self):
        """fader만 바꾸며 분리 모델을 호출하지 않는다."""
        self.session.state.update({
            name: {key: variables[key].get() for key in ("gain", "mute", "solo")}
            for name, variables in self.channels.items()}, original=self.original_var.get())
        for variables in self.channels.values():
            variables["level"].set(f'{variables["gain"].get() * 100:.0f}%')

    def toggle(self):
        """사용자가 누른 재생만 허용하며 다른 오디오 작업과 겹치지 않게 한다."""
        if not self.can_start():
            return
        try:
            self.session.toggle()
        except (OSError, ValueError, RuntimeError) as exc:
            self.session.error = str(exc)
        self.refresh()

    def seek_audio(self, _event=None):
        """스케일의 명시적 마우스·키보드 조작만 재생 위치를 바꾼다."""
        if self.session.player:
            self.session.player.seek(self.position_var.get())

    def analyze_guitar(self):
        """완료된 기타 코드표를 다시 열거나 같은 분리음에서 Chordino를 시작한다."""
        if self.session.guitar_analysis is not None:
            self.canvas.yview_moveto(1)
            self.guitar_table.focus_set()
            return
        if not self.can_start():
            self.status_var.set(tr("dialog.wait_for_task", self.language))
            return
        try:
            self.session.analyze_guitar(language=self.language)
        except (OSError, ValueError, RuntimeError) as exc:
            self.session.error = str(exc)
        self.refresh()

    def render_guitar_result(self, result):
        """현재 믹서의 결과가 바뀔 때만 읽기 전용 구간 목록을 채운다."""
        if result is self.displayed_guitar:
            return
        self.displayed_guitar = result
        self.guitar_table.delete(*self.guitar_table.get_children())
        if result is None:
            self.guitar_panel.grid_remove()
            return
        self.guitar_panel.grid()
        offset = result["source_start_seconds"]
        for index, event in enumerate(result["events"]):
            interval = f"{offset + event['start_seconds']:.3f} – {offset + event['end_seconds']:.3f}"
            label = event["symbol"] if event["chord_type"] != "unknown" else tr("ui.voicing_unknown", self.language)
            self.guitar_table.insert("", "end", iid=str(index), values=(label, interval))
        if result["events"]:
            self.guitar_table.selection_set("0")
            self.guitar_table.focus("0")
            self.show_guitar_evidence()
        else:
            self.guitar_detail.set(tr("ui.voicing_empty", self.language))
        self.canvas.update_idletasks()
        self.canvas.yview_moveto(1)

    def guitar_feedback(self):
        """선택한 기타 분석 구간을 피드백 미리보기에 연결한다."""
        from feedback_ui import FeedbackDialog
        from catalog import APP_VERSION
        selected = self.guitar_table.selection()
        if selected and self.displayed_guitar:
            result = {"app_version": APP_VERSION, "chord_voicing": self.displayed_guitar}
            FeedbackDialog(self, self.language, result, initial_index=int(selected[0]))

    def show_guitar_evidence(self, _event=None):
        """기타 코드 아래에 선택 구간의 실제 관측음·후보·미확정 이유를 표시한다."""
        selected = self.guitar_table.selection()
        if not selected or self.displayed_guitar is None:
            return
        event = self.displayed_guitar["events"][int(selected[0])]
        evidence = event.get("evidence") or {}
        notes = pitch_class_names(evidence.get("observed_pitch_classes", ())) or "—"
        lines = [tr("ui.voicing_observed_notes", self.language) + " · " + notes]
        alternatives = [candidate["symbol"] for candidate in event.get("alternatives", ())
                        if candidate.get("symbol") and candidate["symbol"] != event["symbol"]]
        if alternatives:
            lines.append(tr("ui.voicing_alternatives", self.language) + " · " + ", ".join(dict.fromkeys(alternatives)))
        reason = uncertainty_description(event, self.language)
        if reason:
            lines.append(reason)
        elif evidence.get("ambiguous"):
            lines.append(tr("ui.voicing_ambiguous", self.language))
        self.guitar_detail.set("\n".join(lines))

    def export(self, stem=None):
        """기존 파일을 덮어쓰지 않는 새 WAV 경로를 사용자에게 받는다."""
        if self.session.busy or not self.session.bank or not self.can_start():
            return
        bank = self.session.bank
        path = filedialog.asksaveasfilename(
            parent=self, title=tr("mixer.export", self.language), defaultextension=".wav",
            initialfile=f"{bank.source.stem}_{stem or 'mix'}.wav", filetypes=(("WAV", "*.wav"),))
        if path:
            try:
                self.session.export(path, stem=stem, language=self.language)
            except (OSError, ValueError, RuntimeError) as exc:
                self.session.error = str(exc)
        self.refresh()

    def refresh(self):
        """메인 앱 타이머에서 상태를 읽고 정지·오류·저장 완료를 표시한다."""
        self.session.poll()
        ready = self.session.bank is not None and not self.session.busy
        source, start, end, compute = self.request
        matching = ready and self.session.bank.matches(source, start, end, compute)
        ready = matching
        self.prepare_button.configure(state="disabled" if self.session.busy or matching else "normal",
                                      text=tr("mixer.prepared" if matching else "mixer.prepare", self.language))
        self.cancel_button.configure(state="normal" if self.session.operation else "disabled")
        self.guitar_button.configure(state="normal" if ready else "disabled", text=tr(
            "mixer.show_guitar" if self.session.guitar_analysis is not None else "mixer.analyze_guitar", self.language))
        self.render_guitar_result(self.session.guitar_analysis)
        for widget in self.mix_widgets + self.save_buttons + [self.play_button, self.export_button, self.seek]:
            widget.configure(state="normal" if ready else "disabled")
        self.stop_button.configure(state="normal" if self.session.player else "disabled")
        self.progress.configure(value=self.session.progress)
        if matching:
            bank = self.session.bank
            self.ready_var.set(tr("mixer.ready", self.language, file="YouTube" if bank.link_url else bank.source.name,
                                  start=bank.start_seconds, end=bank.start_seconds + bank.frames / bank.sample_rate,
                                  gain=bank.headroom * 100))
        else:
            self.ready_var.set(tr("mixer.empty", self.language))
        player = self.session.player
        snapshot = player.snapshot() if player else {}
        self.play_button.configure(text=tr("mixer.pause" if snapshot.get("state") in ("playing", "draining")
                                           else "mixer.play", self.language))
        if snapshot:
            self.seek.configure(to=snapshot["duration"])
            if self.focus_get() is not self.seek:
                self.position_var.set(snapshot["position"])
        message = self.session.error or snapshot.get("error")
        if not message and self.session.busy:
            message = self.session.message or tr("mixer.working", self.language)
        if not message and self.session.saved_path:
            message = tr("mixer.saved", self.language, file=self.session.saved_path.name)
        self.status_var.set(message or tr("mixer.idle", self.language))

    def close(self):
        """창을 닫으면 진행 작업·재생을 멈추고 준비된 분리음은 앱 종료까지 유지한다."""
        self.session.cancel()
        self.session.stop()
        self.destroy()
