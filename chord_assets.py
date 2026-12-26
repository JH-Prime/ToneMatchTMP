"""Checksum-pinned, on-demand resources used by the optional chord recognizers."""

import hashlib
import os
from pathlib import Path
import tempfile
import urllib.error
import urllib.request

from package_runtime import managed_data_root


def cache_dir():
    """외부 엔진 자원은 설치 폴더가 아닌 사용자 캐시에 보관한다."""
    root = managed_data_root()
    if root is None:
        local = Path(os.environ.get('LOCALAPPDATA', ''))
        root = (local if local.is_absolute() else Path.home() / 'AppData' / 'Local') / 'ToneMatchTMP'
    path = root / 'cache' / 'chord-engines'
    path.mkdir(parents=True, exist_ok=True)
    return path


def _cancel(check):
    if check and check():
        raise InterruptedError('Chord analysis cancelled')


def cached_download(filename, url, sha256, size, cancel_requested=None, *, progress=None, resource='chord'):
    """검증된 입력만 원자적으로 게시하며, 오프라인 재사용 시에도 해시를 확인한다."""
    if Path(filename).name != filename or not url.startswith('https://') or size <= 0:
        raise ValueError('Invalid chord engine resource')
    root = cache_dir()
    if resource == 'tone':
        root = root.parent / 'tone-engines'
        root.mkdir(parents=True, exist_ok=True)
    target = root / filename
    _cancel(cancel_requested)
    # v0.1.21 setup stored the same pinned weights with the chord assets.
    candidates = (target, root.parent / 'chord-engines' / filename) if resource == 'tone' else (target,)
    for candidate in candidates:
        if not candidate.is_file() or candidate.stat().st_size != size:
            continue
        with candidate.open('rb') as stream:
            digest = hashlib.sha256()
            while block := stream.read(4 * 1024 * 1024):
                _cancel(cancel_requested)
                digest.update(block)
            if digest.hexdigest() == sha256:
                return candidate
    request = urllib.request.Request(url, headers={'User-Agent': f'ToneMatchTMP-{resource}-analysis'})
    temp = None
    try:
        with urllib.request.urlopen(request, timeout=60 if resource == 'tone' else 20) as remote:
            if not remote.geturl().startswith('https://'):
                raise ValueError('Insecure chord engine download')
            digest = hashlib.sha256()
            written = 0
            last_percent = -1
            with tempfile.NamedTemporaryFile(dir=root, prefix=filename+'.', suffix='.part', delete=False) as out:
                temp = Path(out.name)
                while True:
                    _cancel(cancel_requested)
                    block = remote.read(256 * 1024)
                    if not block:
                        break
                    written += len(block)
                    if written > size:
                        raise ValueError('Chord engine resource larger than expected')
                    out.write(block)
                    digest.update(block)
                    percent = written * 100 // size
                    if progress and percent != last_percent:
                        progress(percent)
                        last_percent = percent
            if written != size or digest.hexdigest() != sha256:
                raise ValueError('Chord engine download failed integrity verification: '+filename)
        _cancel(cancel_requested)
        temp.replace(target)
        return target
    except urllib.error.URLError as exc:
        raise OSError('외부 분석 자료를 받을 수 없습니다. 인터넷 연결을 확인하고 다시 시도하세요. '
                      'Could not download chord engine resource: '+filename) from exc
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
