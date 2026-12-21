"""No accounts, video transfer, playback, GUI or live tool installation."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

import youtube_input as yt


class LinkTests(unittest.TestCase):
    def test_one_video_and_excerpt_without_tracking_or_playlist(self):
        for prefix in ('https://www.youtube.com/watch?v=', 'https://m.youtube.com/shorts/',
                       'https://youtube.com/embed/', 'https://music.youtube.com/watch?v=', 'https://youtu.be/'):
            sep = '&' if '?' in prefix else '?'
            url = prefix + 'a5f-bX_9Y7z' + sep + 't=1m04s&si=secret&list=playlist'
            self.assertEqual(yt.parse_link(url), ('https://www.youtube.com/watch?v=a5f-bX_9Y7z', 64))

    def test_rejects_confusion_before_download(self):
        for bad in ('https://youtube.com.evil.com/watch?v=12345678901', 'https://youtube.com@evil.com/12345678901',
                    'http://127.0.0.1:90/', 'https://youtu.be:8080/12345678901',
                    'https://youtube.com/playlist?list=my-list', 'https://youtu.be/--short',
                    'https://youtu.be/12345678901/more', 'https://youtu.be/12345678901?t=-1',
                    'https://youtube.com/watch?v=12345678901&v=12345678902'):
            with self.subTest(bad=bad), self.assertRaises(yt.LinkError):
                yt.parse_link(bad)

    def test_single_audio_format_and_isolation(self):
        args = yt.command(Path('bin'), 'https://youtu.be/12345678901?si=private')
        self.assertEqual(args[-1], 'https://www.youtube.com/watch?v=12345678901')
        self.assertIn('--no-playlist', args)
        self.assertIn('--ignore-config', args)
        self.assertIn('--no-plugin-dirs', args)
        self.assertIn('--no-remote-components', args)
        self.assertEqual(args[args.index('--xff')+1], 'never')
        self.assertNotIn('--cookies-from-browser', args)
        self.assertIn('bestaudio', args[args.index('-f')+1])
        self.assertNotIn('private', ' '.join(args))

    def test_consent_cancel_and_corrupt_asset(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch('youtube_input.urlopen') as net:
                with self.assertRaises(yt.LinkError):
                    yt.prepare_tools(root, False, lambda: False, 'en')
                with self.assertRaises(yt.LinkError):
                    yt.prepare_tools(root, True, lambda: True, 'en')
                net.assert_not_called()
                net.return_value.__enter__.return_value.read.side_effect = [b'bad', b'']
                with self.assertRaises(yt.LinkError):
                    yt.prepare_tools(root, True, lambda: False, 'en')
                self.assertFalse(yt.consent_recorded(root))
                self.assertEqual(list(root.rglob('*.exe')), [])


    def test_worker_uses_local_audio_and_cleans_up_failed_jobs(self):
        from app import ToneMatchApp
        from threading import Event
        from queue import Queue
        app = ToneMatchApp.__new__(ToneMatchApp)
        app.temporary_recordings = set()
        app.analysis_cancel_event = Event()
        app.events = Queue()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'track.m4a'
            path.write_bytes(b'fixture')
            job = dict(link_tools=Path(tmp), source='https://youtu.be/12345678901', language='ko')
            with patch('app.youtube_input.fetch_audio', return_value=path), patch('app.analyze_file') as analyze:
                app._analysis_worker(job.copy())
                self.assertEqual(analyze.call_args.kwargs['source'], str(path))
                self.assertNotIn('link_tools', analyze.call_args.kwargs)
                self.assertIn(path, app.temporary_recordings)
                self.assertEqual(app.events.get_nowait()[5], path)
                analyze.side_effect = ValueError('failure')
                app._analysis_worker(job.copy())
                self.assertEqual(app.events.get_nowait()[0], 'error')
                self.assertFalse(path.exists())

    def test_denied_first_use_leaves_current_analysis_in_place(self):
        from app import ToneMatchApp
        app = ToneMatchApp.__new__(ToneMatchApp)
        app.root, app.language = Mock(), 'ko'
        app.worker = app.record_worker = None
        app._suspend_playback = Mock(return_value=True)
        app._stem_is_running = app._spectrum_is_running = Mock(return_value=False)
        app.hardware_probe_active = False
        app.file_var, app.start_var, app.end_var, app.chords_only_var = Mock(), Mock(), Mock(), Mock()
        app.file_var.get.return_value = 'https://youtu.be/12345678901?t=8'
        app.start_var.get.return_value = app.end_var.get.return_value = '0'
        app.chords_only_var.get.return_value = True
        app.result, app.data_root = {'keep':True}, Path('.')
        self.assertEqual(app._parse_inputs()[1], 8)
        with patch('app.messagebox.askokcancel', return_value=False), patch('app.youtube_input.consent_recorded', return_value=False), patch('app.threading.Thread') as thread:
            app._start_analysis()
            thread.assert_not_called()
        self.assertEqual(app.result, {'keep':True})

    def test_renamed_payload_and_rejected_links_never_start_shell(self):
        with tempfile.TemporaryDirectory() as tmp, patch('youtube_input.subprocess.Popen') as spawn:
            root = Path(tmp)
            with self.assertRaises(yt.LinkError):
                yt.fetch_audio('https://local.invalid/watch?v=12345678901', root, True, lambda: False, Mock(), 'en')
            spawn.assert_not_called()
            def simulate(args, **kwargs):
                self.assertFalse(kwargs.get('shell'))
                folder = kwargs['cwd']
                (folder / 'track.webm').write_bytes(b'media')
                return Mock(returncode=0, poll=Mock(return_value=0))
            spawn.side_effect = simulate
            with patch('youtube_input.prepare_tools', return_value=root):
                file = yt.fetch_audio('https://youtu.be/12345678901', root, True, lambda: False, Mock(), 'ko')
            self.assertEqual(file.read_bytes(), b'media')
            self.assertEqual(file.suffix, '.webm')
            self.assertNotIn('12345678901', file.name)
            self.assertEqual(list(root.iterdir()), [file])

    def test_download_cancel_timeout_and_partial_output(self):
        with tempfile.TemporaryDirectory() as tmp, patch('youtube_input.subprocess.Popen') as spawn:
            root = Path(tmp)
            proc = spawn.return_value
            proc.poll.return_value = None
            args = (root, root, 'https://youtu.be/12345678901')
            with patch('youtube_input._stop') as stop:
                with self.assertRaises(yt.LinkError):
                    yt._download(*args, Mock(side_effect=[False, True]), 'en')
                stop.assert_called_once_with(proc)
                with patch('youtube_input.time.monotonic', side_effect=[0, 670]), self.assertRaises(yt.LinkError):
                    yt._download(*args, lambda: False, 'ko')
                proc.poll.return_value = 0
                proc.returncode = 0
                (root / 'track.m4a.part').touch()
                with self.assertRaises(yt.LinkError):
                    yt._download(*args, lambda: False, 'ko')
