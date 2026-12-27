"""Exercise tab changes and scrollbar geometry without a Tk interpreter or audio."""
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import app
from i18n import tr


class ResultLayoutTests(unittest.TestCase):
    def test_tab_changes_update_copy_without_moving_any_header_widget(self):
        view = app.ToneMatchApp.__new__(app.ToneMatchApp)
        view.notebook, view.copy_button = Mock(), Mock()
        view.voicing_tab, view.changelog_tab = "chart", "reports"
        view.worker = view.record_worker = view.result = None
        view._stem_is_running = Mock(return_value=False)
        header = ("analysis_workspace", "result_header", "result_actions",
                  "result_title_label", "result_summary_label")
        for name in header:
            setattr(view, name, Mock())
        for page in ("recipe3", "chart", "spectrum", "eq", "reports", "chart", "recipe1"):
            view.notebook.select.return_value = page
            view._update_copy_availability()
            expected = "normal" if page == "reports" else "disabled"
            view.copy_button.configure.assert_called_with(state=expected)
        view.result = {"analysis_kind": "tone"}
        view._update_copy_availability()
        view.copy_button.configure.assert_called_with(state="normal")
        view.worker = object()
        view._update_copy_availability()
        view.copy_button.configure.assert_called_with(state="disabled")
        for name in header:
            self.assertEqual(getattr(view, name).mock_calls, [], name)

    def test_eq_copy_describes_measurements_and_manual_adjustment(self):
        self.assertEqual(tr("ui.reference_compare_tab", "ko"), "EQ 설정")
        self.assertEqual(tr("ui.reference_compare_tab", "en"), "EQ settings")
        for lang, instruction in (("ko", "직접"), ("en", "manually")):
            note = tr("ui.reference_compare_note", lang)
            for token in ("+", "−", instruction):
                self.assertIn(token, note)

    def test_selected_tabs_use_the_same_padding_as_other_tabs(self):
        root = SimpleNamespace(_tone_scroll_images=[], option_add=Mock())
        view = app.ToneMatchApp.__new__(app.ToneMatchApp)
        view.root, view.language = root, "ko"
        with patch("app.ttk.Style") as style, patch("app.configure_help_style"):
            view._configure_style()
        mappings = [c.kwargs for c in style.return_value.map.call_args_list if c.args == ("TNotebook.Tab",)]
        self.assertEqual(mappings[0]["padding"], [])
        self.assertIn("selected", dict(mappings[0]["foreground"]))

    def test_styles_survive_language_rebuild_and_have_no_arrows(self):
        root = SimpleNamespace(winfo_fpixels=lambda unit: 96)
        style = Mock()
        with patch("app.tk.PhotoImage") as image:
            app._configure_scrollbars(root, style)
            count = image.call_count
            app._configure_scrollbars(root, style)
            self.assertEqual(count, image.call_count)
        layouts = dict(c.args for c in style.layout.call_args_list)
        elements = {c.args[0]: c for c in style.element_create.call_args_list}
        self.assertEqual(len(elements), style.element_create.call_count)
        for orientation in ("Vertical", "Horizontal"):
            layout = layouts[orientation + ".TScrollbar"]
            self.assertNotIn("arrow", repr(layout))
            [(track, opts)] = layout
            [(thumb, shape)] = opts["children"]
            self.assertEqual(track, orientation + ".Scrollbar.trough")
            self.assertNotIn(track, elements)
            style.configure.assert_any_call(orientation + ".TScrollbar", troughcolor=app.COLORS["panel"],
                                            bordercolor=app.COLORS["panel"], lightcolor=app.COLORS["panel"],
                                            darkcolor=app.COLORS["panel"], borderwidth=0)
            self.assertTrue(thumb.endswith(".thumb"))
            self.assertTrue(shape["expand"])
            self.assertEqual(set(dict(elements[thumb].args[3:])), {"active", "pressed", "disabled"})
            self.assertGreater(count, 0)

    def test_thumb_draws_long_runs_without_enlarging_the_minimum_grip(self):
        for scale in (1, 1.25, 1.5, 2, 3):
            root = SimpleNamespace(winfo_fpixels=lambda unit: 96 * scale)
            style = Mock()
            with patch("app.tk.PhotoImage", side_effect=lambda **kwargs: SimpleNamespace(
                    width=kwargs["width"], height=kwargs["height"], put=Mock())):
                app._configure_scrollbars(root, style)
            self.assertEqual(len(style.element_create.call_args_list), 2)
            for spec in style.element_create.call_args_list:
                name, _, normal, *states = spec.args
                axis, cross = ("height", "width") if "Vertical" in name else ("width", "height")
                self.assertEqual(spec.kwargs[axis], round(24 * scale))
                self.assertEqual(spec.kwargs[cross], round(16 * scale))
                cap = max(spec.kwargs["border"])
                for image in [normal, *dict(states).values()]:
                    self.assertEqual(getattr(image, cross), spec.kwargs[cross])
                    self.assertGreaterEqual(getattr(image, axis) - cap * 2, 96)

    def test_thumb_pixels_preserve_hit_area_and_end_caps(self):
        for scale in (1, 1.25, 1.5, 2):
            w, h = round(16*scale), round(24*scale)
            for color in ("#657e91", app.COLORS["accent"]):
                rows = app._thumb_pixels(w, h, color)
                self.assertEqual((len(rows), len(rows[0])), (h, w))
                self.assertEqual(rows, rows[::-1])
                self.assertTrue(all(row == row[::-1] for row in rows))
                self.assertEqual(rows[0].count(color), 0)
                center = rows[h//2]
                self.assertGreaterEqual(center.count(color), 5)
                self.assertLess(center.count(color), w - 4)
                self.assertEqual(center[0], app.COLORS["panel"])
                self.assertEqual(center, rows[h//2-1])

    def test_read_only_text_and_scrollbar_are_connected_in_both_directions(self):
        parent = Mock()
        with patch("app.tk.Text") as text, patch("app.ttk.Scrollbar") as bar:
            result = app._scrollable_text(parent, row=2, state="disabled", wrap="word")
        self.assertIs(result, text.return_value)
        self.assertEqual(text.call_args.kwargs["state"], "disabled")
        self.assertEqual(result.grid.call_args.kwargs["row"], 2)
        self.assertEqual(bar.return_value.grid.call_args.kwargs["row"], 2)
        self.assertEqual(bar.call_args.kwargs["command"], result.yview)
        result.configure.assert_called_once_with(yscrollcommand=bar.return_value.set)
