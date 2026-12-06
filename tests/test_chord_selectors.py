"""Offline behavior of the product's timeline selection and pinned resource cache."""
from contextlib import contextmanager
import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from chord_assets import cached_download
from chord_methods import combine_predictions


class SelectorTests(unittest.TestCase):
    def test_priorities_resolve_disagreement_without_splicing_a_chord(self):
        streams = {'fft': [(0,2,'C/E')], 'chordino': [(0,2,'Am7')], 'madmom': [(1,2,'C')]}
        root, limited = combine_predictions(streams,2,'root')
        chord, _ = combine_predictions(streams,2,'chord')
        self.assertFalse(limited)
        self.assertEqual([(x['symbol'],x['start_seconds']) for x in root], [('Am7',0),('C/E',1)])
        self.assertEqual([x['symbol'] for x in chord], ['Am7','Am7'])
        self.assertEqual(root[1]['evidence']['engine_labels']['madmom'],'C')
        self.assertEqual(root[1]['evidence']['observed_pitch_classes'],[])
        self.assertNotIn('confidence',root[1])

    def test_external_gaps_stay_unknown_and_adjacent_changes_stay_distinct(self):
        result, _ = combine_predictions({'madmom':[(.25,.75,'D'),(.75,1.,'Dm')]},1.,'chord')
        self.assertEqual([r['symbol'] for r in result], ['?','D','Dm'])
        self.assertEqual(result[0]['evidence']['uncertainty_reason'],'insufficient_tonal_evidence')
        with self.assertRaises(ValueError):
            combine_predictions({'fft':[(0,1,'A'),(.5,1,'G')]},1,'root')


class ResourceCacheTests(unittest.TestCase):
    def test_download_cache_repair_integrity_cancellation_and_offline_reuse(self):
        data = b'isolated test model'
        url = 'https://example.invalid/model'
        pin = hashlib.sha256(data).hexdigest()
        @contextmanager
        def response(payload):
            stream = io.BytesIO(payload)
            stream.geturl = lambda: url
            yield stream
        with tempfile.TemporaryDirectory() as folder, patch('chord_assets.cache_dir',return_value=Path(folder)):
            def get(check=None):
                return cached_download('model.test',url,pin,len(data),check)
            with patch('urllib.request.urlopen',return_value=response(data)):
                self.assertEqual(get().read_bytes(),data)
            with patch('urllib.request.urlopen',side_effect=AssertionError('offline')):
                self.assertEqual(get().read_bytes(),data)
            corrupted = b'y'*len(data)
            (Path(folder)/'model.test').write_bytes(corrupted)
            with patch('urllib.request.urlopen',return_value=response(corrupted)), self.assertRaises(ValueError):
                get()
            self.assertEqual(list(Path(folder).glob('*.part')),[])
            with self.assertRaises(InterruptedError):
                get(lambda:True)
            with patch('urllib.request.urlopen',return_value=response(data)):
                self.assertEqual(get().read_bytes(),data)
