# ToneMatch TMP 0.1.27 함수 설명서

이 문서는 배포 소스의 모든 함수와 한국어 docstring을 자동으로 모은 색인입니다.
파일 이름과 줄 번호를 기준으로 해당 버전의 소스를 확인할 수 있습니다.

## `youtube_input.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 32 | `_message` | 설명 누락 |
| 36 | `parse_link` | Normalize the video ID and optional starting second. Drop all other URL data. |
| 70 | `is_link` | 설명 누락 |
| 74 | `consent_recorded` | 설명 누락 |
| 81 | `_check` | 설명 누락 |
| 86 | `_valid` | 설명 누락 |
| 93 | `_fetch` | 설명 누락 |
| 111 | `prepare_tools` | Pin both archive and executable. Never run a partial or unverified download. |
| 147 | `command` | 설명 누락 |
| 160 | `_stop` | The Windows single-file launcher may own a worker and a Deno child. |
| 175 | `_download` | 설명 누락 |
| 210 | `fetch_audio` | Return one temporary media file. The analysis session owns its lifetime. |

## `package_runtime.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 35 | `package_identity` | Read process identity once; Windows API errors are never 'unpackaged'. |
| 76 | `managed_data_root` | Use package LocalState, or safe per-user data if identity is unknown. None preserves the application's existing portable data policy. This helper only chooses a location; normal application startup creates it when needed. |
| 93 | `configure_runtime_cache` | Call before NumPy/librosa/Numba imports to avoid installed-file writes. |

## `update_startup.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 26 | `cache_root` | 설명 누락 |
| 30 | `should_show_startup` | The EXE intro is independent of portable update eligibility. |
| 37 | `should_check_for_updates` | 설명 누락 |
| 43 | `inherited_context` | Accept original data context only inside its own managed update tree. |
| 73 | `_windows_dll_directory` | 설명 누락 |
| 80 | `launch_update` | Launch only the core's verified target, with an independent frozen runtime. |
| 117 | `StartupController.__init__` | 설명 누락 |
| 137 | `StartupController.start` | 설명 누락 |
| 141 | `StartupController._set_target` | 설명 누락 |
| 145 | `StartupController._progress` | 설명 누락 |
| 152 | `StartupController._work` | 설명 누락 |
| 163 | `StartupController._finish` | 설명 누락 |
| 168 | `StartupController.cancel` | 설명 누락 |
| 172 | `StartupController.poll` | Called by the main thread; return whether polling should continue. |
| 200 | `waveform_heights` | Decorative half-heights, unrelated to audio or measured progress. |
| 210 | `WaveformAnimation.__init__` | 설명 누락 |
| 221 | `WaveformAnimation._tick` | 설명 누락 |
| 236 | `WaveformAnimation.stop` | 설명 누락 |
| 250 | `_StartupView.__init__` | 설명 누락 |
| 297 | `_StartupView.set_version` | 설명 누락 |
| 306 | `_StartupView.progress` | 설명 누락 |
| 331 | `_StartupView.destroy` | 설명 누락 |
| 344 | `run_startup` | Return True after handoff/close, False to open the installed application. |
| 362 | `run_startup.<local>.schedule` | 설명 누락 |
| 363 | `run_startup.<local>.schedule.<local>.invoke` | 설명 누락 |
| 370 | `run_startup.<local>.finish` | 설명 누락 |
| 380 | `run_startup.<local>.update_finished` | 설명 누락 |
| 393 | `run_startup.<local>.poll` | 설명 누락 |

## `auto_update.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 63 | `parse_version` | 설명 누락 |
| 69 | `select_release` | Choose the highest newer published portable build, including dev releases. |
| 106 | `_validate_url` | 설명 누락 |
| 129 | `_TrustedRedirect.redirect_request` | 설명 누락 |
| 134 | `_open` | 설명 누락 |
| 148 | `_release_metadata` | 설명 누락 |
| 159 | `_cancelled` | 설명 누락 |
| 164 | `installation_cache` | The original portable path gives each installation a separate cache. |
| 171 | `_ordinary` | Do not follow a junction/symlink while reading or modifying managed state. |
| 178 | `_failure_details` | Use controlled facts only, including for urllib errors containing signed URLs. |
| 192 | `_write_failure` | Best-effort atomic replacement while the installation lock is held. |
| 216 | `_record_update_failure` | 설명 누락 |
| 219 | `_record_update_failure.<local>.set_stage` | 설명 누락 |
| 234 | `_cache_lock` | 설명 누락 |
| 268 | `_relative_parts` | 설명 누락 |
| 279 | `_digest_file` | 설명 누락 |
| 291 | `_read_json` | 설명 누락 |
| 298 | `verify_installation` | Verify every manifest entry and the actual file inventory before handoff. |
| 355 | `_extract` | 설명 누락 |
| 402 | `_download` | 설명 누락 |
| 426 | `_cached` | 설명 누락 |
| 449 | `_repair_activated_files` | Restore only authenticated files in this installation's activated version. |
| 457 | `_repair_activated_files.<local>.walk_failure` | 설명 누락 |
| 490 | `prepare_update` | Prepare a newer verified executable, falling back safely on any I/O failure. Call on a worker thread. progress(stage, completed_bytes, total_bytes) must not touch Tk directly. None means continue with the installed application. |
| 582 | `_tls_context_report` | Load the bundled trust data and check the default HTTPS verification policy. |
| 596 | `online_self_test` | Check project metadata and four ZIP signature bytes without installing anything. |
| 628 | `offline_self_test` | Small frozen-runtime check with no network, GUI or process execution. |

## `tools/package_msix.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 51 | `application_version` | 설명 누락 |
| 60 | `store_version` | 설명 누락 |
| 66 | `validate_identity` | 설명 누락 |
| 95 | `assert_plain_path` | 설명 누락 |
| 110 | `source_files` | 설명 누락 |
| 113 | `source_files.<local>.walk_error` | 설명 누락 |
| 137 | `assert_x64` | 설명 누락 |
| 148 | `read_executable_versions` | 설명 누락 |
| 170 | `read_executable_versions.<local>.unpack_pair` | 설명 누락 |
| 175 | `write_manifest` | 설명 누락 |
| 178 | `write_manifest.<local>.add` | 설명 누락 |
| 210 | `write_assets` | Small original waveform glyph; no external font/image dependency. |
| 214 | `write_assets.<local>.chunk` | 설명 누락 |
| 229 | `find_makeappx` | 설명 누락 |
| 247 | `run_makeappx` | 설명 누락 |
| 248 | `run_makeappx.<local>.sanitized` | 설명 누락 |
| 265 | `sha256` | 설명 누락 |
| 270 | `package` | 설명 누락 |
| 349 | `main` | 설명 누락 |

## `tools/finalize_signed_release.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 25 | `sha256` | 설명 누락 |
| 33 | `validate_identity` | 설명 누락 |
| 43 | `inventory` | Reject links/reparse points and bind all regular files with exact casing. |
| 67 | `_pe_fields` | 설명 누락 |
| 86 | `verify_pe_binding` | Only allow Authenticode's checksum, certificate entry and appended table. |
| 108 | `verify_authenticode` | Run the checked-in Windows verifier; never accept a supplied receipt. |
| 135 | `_disjoint` | 설명 누락 |
| 141 | `prepare` | 설명 누락 |
| 161 | `finalize` | 설명 누락 |
| 250 | `main` | 설명 누락 |

## `tools/prepare_ci.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 30 | `digest` | 설명 누락 |
| 38 | `download_verified` | Never replace an existing cache file or execute an unverified download. |
| 57 | `recover_ffmpeg` | 설명 누락 |
| 79 | `extract_zig` | 설명 누락 |
| 112 | `main` | 설명 누락 |

## `quad_cortex.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 25 | `load_catalog` | 소스·포터블 실행 위치에서 출처가 포함된 공식 목록을 읽는다. |
| 34 | `validate_firmware` | CorOS 버전 형식을 검사하고 비교 가능한 세 정수로 반환한다. |
| 41 | `eligible_native` | 해당 펌웨어의 내장 장치만 추천 대상으로 허용한다. |
| 48 | `instructions` | 실측하지 않은 노브 값을 꾸미지 않고 수동 적용 안내를 반환한다. |
| 61 | `recipes` | 네이티브 모델과 출력 경로에 맞는 휴리스틱 시작점 세 개를 고른다. |

## `qc_catalog_ui.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 9 | `CatalogWindow.__init__` | 네트워크 연결 없이 검색 가능한 모델·라이선스 목록 창을 만든다. |
| 55 | `CatalogWindow.refresh` | 검색어에 맞는 모델만 표시하고 전체 대비 개수를 갱신한다. |
| 68 | `CatalogWindow._select` | 선택 항목의 변경 이력과 공식 출처를 별도로 표시한다. |

## `tools/import_quad_cortex.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 17 | `_Tables.__init__` | 공식 표의 셀과 구역 이름만 수집하는 파서를 초기화한다. |
| 27 | `_Tables.handle_starttag` | 표·행·셀의 시작을 추적한다. |
| 38 | `_Tables.handle_data` | 현재 셀 안의 텍스트만 모은다. |
| 43 | `_Tables.handle_endtag` | 완성된 셀과 행을 정리하고 표를 보관한다. |
| 58 | `parse_device_list` | 공식 목록을 검증하여 네이티브·캡처·플러그인·미출시 항목으로 나눈다. |

## `tools/verify_qc_chords.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 22 | `digest` | 원본 보존 여부만 비교하며 해시 자체는 보고서에 공개하지 않는다. |
| 28 | `verify` | 전체 곡·발췌·실제 취소와 저장 호환성을 검사한다. |
| 71 | `verify.<local>.progress` | 첫 CQT 진행 알림 뒤 취소를 요청한다. |

## `song_chords.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 14 | `chord_method_id` | 명시적 방식은 검증하고 이전 결과는 실제 기록된 근거에서만 추론한다. |
| 33 | `_check_cancelled` | 작은 분석 작업 사이에서 취소를 전달한다. |
| 39 | `_estimate_tuning` | 앞·중간·끝 최대 12초의 일관된 피크만 튜닝 근거로 사용한다. |
| 81 | `_cqt_magnitudes` | 위상이 반대인 채널도 소실시키지 않는 실제 상수 Q 스펙트럼을 만든다. |
| 95 | `_pitch_profile` | 국소 잡음 바닥을 낮추되 작은 구성음을 평균 문턱으로 삭제하지 않는다. |
| 105 | `_harmonic_change_times` | Locate spectral changes, independently of their eventual chord names. A short STFT supplies timing only; CQT still supplies all chord pitches. Compare normalized spectra so a level change alone is not a new harmony. |
| 148 | `_bounded_evidence` | Shift a window inside its harmonic region instead of mixing two chords. |
| 157 | `_calibrated_cqt_notes` | Confirm register-corrected CQT notes against independently resolved peaks. |
| 207 | `_classify_cqt_profile` | Require resolved notes before octave folding an aggregate CQT profile. |
| 254 | `_spectral_peak_frequencies` | Interpolate resolved spectral peaks without summing opposite-phase channels. |
| 278 | `_independent_upper_tones` | Require two resolved pitch classes that one bass harmonic series cannot explain. |
| 294 | `_harmonic_fifth_only` | Withhold a fifth supported only by one precisely coherent partial series. |
| 313 | `_classify_cqt_region` | Classify a bounded interval without extending sustained notes with a passing tone. |
| 345 | `_smooth_cqt_labels` | Keep repeated harmonic rejection when smoothing an isolated candidate. Only an already-abstained, temporally unsupported power-chord alternative is affected. Known labels, other alternatives and one-sided evidence stay. |
| 370 | `_recover_cqt_window` | Retry only plausible abstentions, with two agreeing local evidence widths. Neither overlapping observations nor alternate windows are independent measurements. Agreement is a conservative gate, not a probability boost. |
| 403 | `analyze_song_chords` | 최대 20분 원본 PCM을 겹치는 구간으로 처리하고 근거·대안을 남긴다. |

## `window_icon.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 10 | `apply_window_icon` | 설치된 Pro Control 아이콘을 사용하고, 다른 PC에서는 번들 아이콘을 선택한다. |

## `feedback.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 28 | `_keys` | 설명 누락 |
| 33 | `_symbol` | 설명 누락 |
| 44 | `_text` | 설명 누락 |
| 51 | `_choice` | 설명 누락 |
| 56 | `validate_payload` | 접수 서버와 클라이언트가 같은 허용 목록 및 길이·타입 제약을 검사한다. |
| 99 | `make_report` | 하나의 미리보기에 하나의 접수 번호를 배정한다. |
| 106 | `chord_details` | 원래 분석 이벤트에서 허용된 정보만 복사하고 현재 사용자 판단을 따로 담는다. |
| 126 | `serialize_payload` | 미리보기, 파일, HTTPS 본문에 동일한 바이트를 사용한다. |
| 135 | `save_draft` | 사용자가 선택한 파일을 온전한 미리보기로 원자적으로 교체한다. |
| 152 | `load_draft` | 명시적으로 선택한 초안 파일의 크기와 스키마를 재검증한다. |
| 166 | `operator_intake` | 관리자가 검증 후 등록한 Windows 컴퓨터 단위 개인 접수 설정만 읽는다. |
| 181 | `_validate_endpoint` | 설명 누락 |
| 191 | `_NoRedirect.redirect_request` | 설명 누락 |
| 195 | `send_report` | 사용자가 확인한 내용만 지정된 HTTPS 서버로 전송하고 영수증을 검증한다. |

## `feedback_ui.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 13 | `_editor` | Use the app's dark entry palette for both the editor and read-only preview. |
| 37 | `FeedbackDialog.__init__` | 설명 누락 |
| 105 | `FeedbackDialog.t` | 설명 누락 |
| 108 | `FeedbackDialog._select_chord` | 설명 누락 |
| 115 | `FeedbackDialog._compose` | 설명 누락 |
| 130 | `FeedbackDialog._open` | 설명 누락 |
| 138 | `FeedbackDialog._preview` | 설명 누락 |
| 166 | `FeedbackDialog._preview.<local>.save` | 설명 누락 |
| 214 | `FeedbackDialog._copy` | Copy only the reviewed payload on an explicit click, without attempting a send. |

## `feedback_service/broker.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 25 | `IntakeError.__init__` | 설명 누락 |
| 34 | `GitHubUnavailable.__init__` | 설명 누락 |
| 40 | `NoRedirect.redirect_request` | 설명 누락 |
| 44 | `_json` | 설명 누락 |
| 48 | `_b64` | 설명 누락 |
| 53 | `PrivateIssues.__init__` | 설명 누락 |
| 69 | `PrivateIssues._jwt` | 설명 누락 |
| 83 | `PrivateIssues._request` | 설명 누락 |
| 101 | `PrivateIssues.private_session` | 설명 누락 |
| 118 | `PrivateIssues._marker` | 설명 누락 |
| 121 | `PrivateIssues.create` | 설명 누락 |
| 131 | `PrivateIssues.reconcile` | 설명 누락 |
| 149 | `ReceiptStore.__init__` | 설명 누락 |
| 160 | `ReceiptStore._connect` | 설명 누락 |
| 163 | `ReceiptStore.reserve` | 설명 누락 |
| 187 | `ReceiptStore.set_retry` | 설명 누락 |
| 192 | `ReceiptStore.accept` | 설명 누락 |
| 197 | `deliver` | 설명 누락 |
| 233 | `_unique_fields` | 설명 누락 |
| 242 | `_read_payload` | 설명 누락 |
| 264 | `application` | 설명 누락 |
| 265 | `application.<local>.handle` | 설명 누락 |
| 288 | `create_app` | WSGI factory for a dedicated host behind an operator-controlled TLS proxy. |

## `chord_methods.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 24 | `method_label` | 분석 결과와 내보내기에서 같은 분석기 이름을 사용한다. |
| 35 | `_parse` | 설명 누락 |
| 40 | `_choose` | 근음·코드명 목표별 기준 엔진을 고르며 별도 엔진의 음을 임의로 합치지 않는다. |
| 57 | `_legacy_choice` | 설명 누락 |
| 71 | `_timeline` | 검출기의 반올림 오차는 마지막 경계에서만 잘라내고 잘못된 구간은 거부한다. |
| 90 | `_event` | 설명 누락 |
| 115 | `combine_predictions` | 서로 다른 시간축을 교집합 경계로 맞추고 공백·미확정·근거를 보존한다. |
| 153 | `analyze_external` | 선택한 엔진만 한 번씩 실행하고 결과 출처와 판정 목표를 저장한다. |

## `chord_assets.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 13 | `cache_dir` | 외부 엔진 자원은 설치 폴더가 아닌 사용자 캐시에 보관한다. |
| 24 | `_cancel` | 설명 누락 |
| 29 | `cached_download` | 검증된 입력만 원자적으로 게시하며, 오프라인 재사용 시에도 해시를 확인한다. |

## `tone_afx.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 30 | `_check` | 설명 누락 |
| 35 | `load_encoder` | Call with the verified, pinned checkpoint only. Map storage on demand. |
| 43 | `encode` | Embed a bounded batch of two-second analysis windows as unit vectors. |
| 77 | `read_bank` | 설명 누락 |
| 91 | `windows_for` | Select at most five active windows across the song, including short tails. |
| 118 | `distances` | Cosine distance per window and effect, nearest example per effect. |
| 123 | `rank` | 설명 누락 |
| 138 | `analyze` | Keep model failures local to optional analysis. Cancellation must propagate. |
| 164 | `texture` | Spectral change and envelope evidence inspired by AutoFX and NAM-EQ-Match. |
| 175 | `summary` | Describe evidence without implying identification of specific hardware. |
| 197 | `evidence` | 설명 누락 |

## `chord_madmom.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 32 | `_check_cancelled` | 설명 누락 |
| 37 | `_read_model` | 설명 누락 |
| 51 | `_frontend` | Triangular log-frequency bank used by the trained 15-frame network. |
| 66 | `_audio_block` | Get a zero-padded 44.1-kHz mono interval with phase-aligned resampling. |
| 90 | `_chroma` | Compute ten observations per second in bounded blocks of centered FFTs. |
| 118 | `_decode` | Decode 12 major, 12 minor and one no-chord state with the upstream CRF. |
| 141 | `run_madmom` | Analyze finite mono/stereo PCM and return source-relative chord intervals. |

## `chord_chordino.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 40 | `_check_cancelled` | Propagate cancellation under the shared optional-engine contract. |
| 46 | `_pinned_bytes` | Read the exact bytes that will be staged, including on an offline cache hit. |
| 56 | `_stage_runtime` | Assemble the pinned components inside this job's private directory. |
| 81 | `_read_events` | Convert change timestamps to continuous local-time intervals, retaining gaps as unknown. |
| 118 | `_run_host` | Poll the child without a visible console and reap it before temporary files are removed. |
| 159 | `run_chordino` | Analyze local mono/stereo samples, returning (start seconds, end seconds, chord symbol). |

## `chord_former.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 28 | `_check` | 설명 누락 |
| 33 | `_weights` | Read each verified fold once. Never import code from a downloaded repository. |
| 49 | `_block` | Apply a convolution-first, 16-head Conformer block to one time window. |
| 54 | `_block.<local>.params` | 설명 누락 |
| 57 | `_block.<local>.norm` | 설명 누락 |
| 60 | `_block.<local>.feed` | 설명 누락 |
| 79 | `_probabilities` | Average probabilities per head. Discard the context on either side of each tile. |
| 105 | `_vocabulary` | Map a TMP symbol to the triad, absolute bass and four extension head indices. |
| 127 | `_decode` | Decode across tile boundaries with one change penalty and linear-memory backpointers. |
| 156 | `_downmix` | Preserve an audible channel if opposite polarities cancel the stereo sum. |
| 169 | `run_chordformer` | Analyze the complete mix in memory. Unknown covers silence and very short clips. |

## `playback.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 18 | `Transport.__init__` | 유효한 PCM 길이를 받고 명시적인 재생 요청을 기다린다. |
| 30 | `Transport.seconds` | 분석 구간 시작 기준 재생 초를 반환한다. |
| 34 | `Transport._frame` | 유한하고 음원 안에 있는 시각만 샘플 위치로 변환한다. |
| 41 | `Transport.seek` | 재생 여부는 유지하고 검증된 위치로 옮긴다. |
| 49 | `Transport.set_loop` | 유효한 반복 구간을 적용하거나 인수 없이 반복을 해제한다. |
| 62 | `Transport._at_loop_boundary` | Allow the count-in before the first loop start when explicitly enabled. |
| 69 | `Transport.play` | 재생을 명시적으로 시작하고 반복 범위 밖이나 EOF 위치를 보정한다. |
| 77 | `Transport.pause` | 현재 위치를 보존하며 재생을 멈춘다. |
| 82 | `Transport.stop` | 재생을 종료하고 처음 위치에서 다음 요청을 기다린다. |
| 87 | `Transport.next_span` | 반복 또는 파일 끝을 넘지 않는 다음 읽기 범위를 반환한다. |
| 98 | `Transport.advance` | 실제로 전달한 프레임만 전진하고 반복 또는 자연 종료를 적용한다. |
| 112 | `read_pcm_block` | WAV의 지정 범위를 정확히 읽고 잘린 PCM을 거부한다. |
| 128 | `PreparedAudio.__init__` | 독립 임시 디렉터리에만 쓰기 권한을 한정한다. |
| 134 | `PreparedAudio.decode` | 기존 제한·취소·FFmpeg 경계를 재사용해 PCM을 준비한다. |
| 150 | `PreparedAudio.close` | 직접 만든 임시 디렉터리만 회수한다. |
| 155 | `default_output` | 명시적 재생 시에만 기본 Windows 출력 장치를 연다. |
| 165 | `WavPlayer.__init__` | 파일 형식만 검사하고 사용자 요청 전에는 장치를 열지 않는다. |
| 186 | `WavPlayer.snapshot` | UI가 잠금 밖에서 사용할 수 있는 현재 상태 복사본을 반환한다. |
| 198 | `WavPlayer._command` | 검증된 명령만 반영하고 이전 블록 완료의 위치 갱신을 무효화한다. |
| 210 | `WavPlayer.play` | 명시적인 재생 요청을 작업자에게 전달한다. |
| 214 | `WavPlayer.pause` | UI를 대기시키지 않고 재생 중단을 요청한다. |
| 218 | `WavPlayer.stop` | 첫 위치로 돌아가고 현재 출력 블록 이후 대기 오디오를 폐기한다. |
| 222 | `WavPlayer.seek` | 검증된 새 위치로 이동하며 이전 위치의 쓰기 완료를 무시한다. |
| 226 | `WavPlayer.set_loop` | 반복 구간 변경을 출력 작업자와 직렬화한다. |
| 230 | `WavPlayer.close` | 작업자 종료만 요청하므로 Tk 이벤트 처리를 막지 않는다. |
| 237 | `WavPlayer.wait_closed` | 자원 소유자가 PCM을 삭제하기 전에 작업자 종료를 확인한다. |
| 242 | `WavPlayer._run` | 유일한 장치 소유자로 블록 쓰기·중단·자연 종료를 처리한다. |
| 302 | `PlaybackSession.__init__` | 재생 파일을 선택하거나 자동 재생하지 않는 빈 세션을 만든다. |
| 317 | `PlaybackSession.set_source` | 분석에 사용한 원본과 구간을 저장하며 이전 작업은 무효화한다. |
| 325 | `PlaybackSession.clear` | 이전 준비 결과와 출력 자원을 비차단 방식으로 회수 요청한다. |
| 339 | `PlaybackSession.toggle` | 사용자 클릭으로만 PCM 준비 후 재생하거나 현재 재생을 일시 정지한다. |
| 357 | `PlaybackSession._prepare` | 백그라운드에서는 UI를 만지지 않고 소유권과 오류를 큐로 전달한다. |
| 365 | `PlaybackSession.poll` | 현재 요청의 결과만 채택하고 사용이 끝난 파일을 정리한다. |
| 404 | `PlaybackSession.seek` | 준비 전 선택 위치도 보존해 첫 재생부터 해당 마디를 듣게 한다. |
| 413 | `PlaybackSession.set_loop` | UI에서 선택한 마디 반복 범위를 준비 전후 동일하게 보존한다. |
| 422 | `PlaybackSession.stop` | 준비 중 재생 예약까지 취소하고 이미 준비된 음원은 유지한다. |
| 432 | `PlaybackSession.suspend` | 장치 사용 작업에 앞서 멈추고 완전히 회수됐는지 반환한다. |
| 438 | `PlaybackSession.is_closed` | 종료 시 모든 임시 파일 작업자가 빠져나왔는지 검사한다. |

## `playback_ui.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 13 | `PlaybackControls.__init__` | 기존 코드표 스타일을 유지하는 두 줄 제어 막대를 만든다. |
| 54 | `PlaybackControls.show_status` | 좁은 한 줄에 다 보이지 않는 오류도 키보드로 전체 내용을 확인한다. |
| 59 | `PlaybackControls.toggle` | 다른 장치 작업과 겹치지 않을 때만 사용자 재생 요청을 전달한다. |
| 65 | `PlaybackControls.stop` | 준비·재생을 멈추고 시간 표시를 즉시 갱신한다. |
| 71 | `PlaybackControls.change_loop` | 선택 마디가 있을 때에만 그 범위를 반복하고 실패 시 체크를 복원한다. |
| 83 | `PlaybackControls._begin_drag` | 드래그 중 작업자 시각이 슬라이더를 덮어쓰지 않도록 한다. |
| 87 | `PlaybackControls._end_drag` | 마우스나 키보드 탐색의 최종 위치만 출력 작업자에게 전달한다. |
| 93 | `PlaybackControls.refresh` | 빈 상태·준비·오류와 구간 상대 시간을 장치 접근 없이 표시한다. |

## `chord_edits.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 23 | `_note_pc` | 검증된 음이름의 임시표를 반영해 pitch class로 바꾼다. |
| 28 | `parse_symbol` | 지원 코드 문법만 허용하며 6/9와 마지막 베이스 음표를 구분한다. |
| 46 | `validated_lyrics` | 마디 번호별로 직접 입력한 한 줄 가사를 검증한다. |
| 57 | `_validated_corrections` | 수정 지도는 기존 이벤트 범위의 정규화된 문자열 키만 받는다. |
| 71 | `set_correction` | 새 결과 사본에만 수정·복원을 적용하여 검증 실패의 부분 변경을 막는다. |
| 84 | `effective_voicing` | 표시용 수정 이벤트를 만들고 자동 분석의 근거·신뢰도는 원본에 남긴다. |
| 101 | `_validate_tree` | 작은 로컬 JSON만 허용하고 비유한 숫자·과도한 깊이와 컬렉션을 거부한다. |
| 123 | `_separation_diagnostics` | 기존 보고서의 분리 측정값을 복원하고 파일 경로를 가져오지 않는다. |
| 146 | `load_result` | 검증된 분석 JSON만 다시 열고 파일 경로·명령·임의 재생 요청은 가져오지 않는다. |
| 152 | `_validated_tone` | 저장된 AFx 결과를 다시 표시하기 전에 허용된 값과 숫자 범위를 확인한다. |
| 174 | `decode_result` | 수동 파일과 최근 분석에 동일한 입력 검증을 적용한다. |

## `recent_results.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 16 | `_snapshot` | Keep only the analysis fields needed to reconstruct the local view. |
| 40 | `RecentResults.__init__` | 설명 누락 |
| 45 | `RecentResults._transaction` | 설명 누락 |
| 60 | `RecentResults.remember` | Record one successful analysis and prune the oldest within the same commit. |
| 75 | `RecentResults.revise` | An expired or displaced entry stays gone, including in another running instance. |
| 89 | `RecentResults.entries` | List only short local metadata. Cleanup also runs at startup and while idle. |
| 95 | `RecentResults.reopen` | Restore using the same bounded validator as an explicit JSON import. |

## `chord_edit_ui.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 16 | `ChordEditor.__init__` | 선택 마디의 이벤트만 나열해 연속 마디의 같은 이벤트를 중복 수정하지 않는다. |
| 61 | `ChordEditor._event_label` | 원본 구간 기준 초와 이벤트 번호를 함께 표시한다. |
| 69 | `ChordEditor.select_event` | 선택 이벤트의 자동 추정과 현재 수정값을 나란히 구분한다. |
| 78 | `ChordEditor._refresh_events` | 표시 코드를 갱신해도 현재 편집 중인 구간을 유지한다. |
| 85 | `ChordEditor.apply` | 기호 검증에 성공했을 때만 앱 상태를 교체하고 오류는 대화상자에 남긴다. |
| 94 | `ChordEditor.restore` | 수정 지도에서 해당 이벤트만 제거해 원래 추정 근거를 복원한다. |
| 99 | `ChordEditor.undo` | 가장 최근 수정 한 건을 되돌리고 현재 표시를 다시 읽는다. |

## `stem_mixer.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 29 | `MixState.__init__` | 기본값은 모든 분리음의 원래 상대 레벨이다. |
| 35 | `MixState.update` | 유효한 변경을 한 번에 적용하며 실패하면 이전 상태를 보존한다. |
| 54 | `MixState.snapshot` | 한 블록에 적용할 레벨과 원본 비교 선택을 일관되게 반환한다. |
| 62 | `MixState.controls` | 창을 다시 열 때 음소거·솔로 이전의 fader 값도 복원한다. |
| 71 | `StemBank.__init__` | 전용 임시 폴더만 소유하고 사용자 경로를 쓰기 대상으로 쓰지 않는다. |
| 90 | `StemBank.prepare` | 한 번만 분리하고 조각별로 저장해 긴 곡의 메모리 사용을 제한한다. |
| 109 | `StemBank._source_identity` | 설명 누락 |
| 113 | `StemBank.matches` | Never reuse a different file, time range or compute request. |
| 124 | `StemBank.capture` | Receive aligned channels from either the tone pass or a standalone mixer job. |
| 165 | `StemBank.replay` | Stream unscaled separation results. Fader and solo choices do not affect removal. |
| 179 | `StemBank.close` | 재생·저장이 끝난 뒤 직접 만든 임시 파일만 회수한다. |
| 191 | `StemBank.guitar_pcm` | 준비된 스테레오 기타를 원래 레벨로 읽어 선택 구간의 Chordino 코드표를 만든다. |
| 225 | `StemBank.analyze_guitar` | 분리된 기타를 Chordino로 분석하고 원본 구간 시작점을 기록한다. |
| 236 | `StemBank.export` | 레벨 사본을 새 WAV에 기록하고 취소·이름 충돌 시 기존 파일을 보호한다. |
| 267 | `MixReader.__init__` | 파일 핸들을 한 재생 작업자에 한정하고 배열은 블록만 할당한다. |
| 280 | `MixReader.__enter__` | 읽기 범위 동안 핸들을 소유한다. |
| 284 | `MixReader.__exit__` | 모든 파일 핸들을 닫은 뒤 임시 폴더 정리를 허용한다. |
| 288 | `MixReader.getnframes` | 원본과 정렬된 전체 길이를 반환한다. |
| 292 | `MixReader.getframerate` | 분리 모델과 같은 샘플레이트를 반환한다. |
| 296 | `MixReader.getnchannels` | 출력은 스테레오이다. |
| 300 | `MixReader.getsampwidth` | 공통 헤드룸이 적용된 PCM16을 출력한다. |
| 304 | `MixReader.setpos` | 읽기 위치만 검증해 바꾸며 fader 상태는 유지한다. |
| 314 | `MixReader._mix_pcm` | 비교와 재생에 같은 fader와 헤드룸을 사용하고 PCM16 변환 전까지 부동소수점을 유지한다. |
| 329 | `MixReader._comparison` | 원본의 피크와 RMS를 같은 구간의 믹스 이하로 제한하고 전환을 부드럽게 한다. |
| 340 | `MixReader._comparison.<local>.ceiling` | 설명 누락 |
| 364 | `MixReader.readframes` | 믹스 또는 같은 위치에서 음량을 맞춘 모니터 비교 신호를 읽는다. |
| 385 | `MixerSession.__init__` | 파일과 출력 장치를 열지 않는 빈 세션을 만든다. |
| 401 | `MixerSession.busy` | 완료 큐 처리 전이나 취소 후 정리 중에도 중복 작업을 막는다. |
| 405 | `MixerSession._start` | 작업자는 Tk에 접근하지 않고 세대가 붙은 이벤트만 전달한다. |
| 414 | `MixerSession._start.<local>.report` | 설명 누락 |
| 417 | `MixerSession._start.<local>.run` | 설명 누락 |
| 430 | `MixerSession.adopt` | Accept a completed tone job without opening the output device. |
| 442 | `MixerSession.prepare` | Resolve a permitted link on the worker only after the same consent as MR. |
| 456 | `MixerSession.prepare.<local>.separate` | 설명 누락 |
| 484 | `MixerSession.export` | 저장 시점 레벨을 고정하고 내보내기를 백그라운드에서 실행한다. |
| 497 | `MixerSession.analyze_guitar` | 분리된 기타를 작업자에게 빌려주고 세션의 별도 코드 결과만 갱신한다. |
| 506 | `MixerSession.toggle` | 명시적인 재생 클릭 때만 장치를 열고 같은 분리음 파일을 사용한다. |
| 518 | `MixerSession.stop` | 준비된 분리음을 유지하며 오디오 출력만 멈춘다. |
| 523 | `MixerSession.cancel` | 현재 파일 작업만 취소하며 이미 준비된 분리음을 보존한다. |
| 527 | `MixerSession.clear` | 새 세대로 바꾸고 작업자 종료 후에만 임시 파일을 정리한다. |
| 542 | `MixerSession.poll` | 오래된 완료는 버리고 파일과 출력 작업자 종료를 확인해 회수한다. |
| 581 | `MixerSession.suspend` | 캡처·AI 시작 전에 출력 해제와 파일 작업 종료 여부를 확인한다. |
| 587 | `MixerSession.is_closed` | 종료 시 마지막 작업자와 임시 파일이 모두 회수되었는지 확인한다. |

## `stem_mixer_ui.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 18 | `MixerWindow.__init__` | 창을 여는 것만으로 추론하거나 오디오 장치를 열지 않는다. |
| 132 | `MixerWindow.prepare` | 명시적인 버튼으로만 선택한 파일 또는 허용된 링크의 구간을 분리한다. |
| 155 | `MixerWindow.change_mix` | fader만 바꾸며 분리 모델을 호출하지 않는다. |
| 163 | `MixerWindow.toggle` | 사용자가 누른 재생만 허용하며 다른 오디오 작업과 겹치지 않게 한다. |
| 173 | `MixerWindow.seek_audio` | 스케일의 명시적 마우스·키보드 조작만 재생 위치를 바꾼다. |
| 178 | `MixerWindow.analyze_guitar` | 완료된 기타 코드표를 다시 열거나 같은 분리음에서 Chordino를 시작한다. |
| 193 | `MixerWindow.render_guitar_result` | 현재 믹서의 결과가 바뀔 때만 읽기 전용 구간 목록을 채운다. |
| 217 | `MixerWindow.guitar_feedback` | 선택한 기타 분석 구간을 피드백 미리보기에 연결한다. |
| 226 | `MixerWindow.show_guitar_evidence` | 기타 코드 아래에 선택 구간의 실제 관측음·후보·미확정 이유를 표시한다. |
| 246 | `MixerWindow.export` | 기존 파일을 덮어쓰지 않는 새 WAV 경로를 사용자에게 받는다. |
| 261 | `MixerWindow.refresh` | 메인 앱 타이머에서 상태를 읽고 정지·오류·저장 완료를 표시한다. |
| 300 | `MixerWindow.close` | 창을 닫으면 진행 작업·재생을 멈추고 준비된 분리음은 앱 종료까지 유지한다. |

## `chart_pdf.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 32 | `_font` | 설치된 OS 글꼴이 아니라 배포에 포함한 OFL 글꼴만 사용한다. |
| 42 | `_text` | 제어 문자와 글꼴에 없는 문자는 안전한 표시로 대체한다. |
| 49 | `_wrap` | 한글과 긴 코드 이름도 실제 글꼴 폭으로 줄바꿈해 잘리지 않게 한다. |
| 62 | `_draw_text` | 문자열을 PDF 명령이나 마크업으로 평가하지 않는다. |
| 68 | `_header` | 일관된 제목과 페이지 머리말을 그린다. |
| 79 | `_footer` | 수동 격자·수정·미확정의 의미를 모든 페이지에 남긴다. |
| 89 | `_draw_chart_page` | 16마디 본문은 기호 우선으로 그리고 밀집 변화는 상세 영역을 참조한다. |
| 127 | `_overflow_lines` | Only continue measures whose chord changes did not fit the printed grid. |
| 140 | `save_chart_pdf` | 완료된 PDF만 배타적으로 확정하고 실패·취소 시 임시 출력만 정리한다. |
| 142 | `save_chart_pdf.<local>.check` | 설명 누락 |

## `music_diagnostics.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 20 | `run_practice_self_test` | 합성 반주를 생성하고 프레임·이조·내보내기를 장치 출력 없이 확인한다. |
| 76 | `_check_mixer_guitar_fft` | 기타 PCM 하나만으로 FFT 코드와 원본 구간 시점을 배포 환경에서 확인한다. |
| 97 | `run_music_self_test` | CQT·수정·파일 기반 믹싱·한글 PDF·PortAudio 로딩을 실제 실행한다. |
| 114 | `run_music_self_test.<local>.tone` | 설명 누락 |
| 125 | `run_music_self_test.<local>.matches_at` | 설명 누락 |
| 295 | `check_optional_chord_engines` | 같은 합성 PCM으로 배포본의 실제 선택 경로와 모든 엔진의 결과를 검사한다. |

## `practice_blocks.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 29 | `chord_block` | 설명 누락 |
| 46 | `Grid.blank` | 설명 누락 |
| 50 | `Grid.from_project` | 설명 누락 |
| 61 | `Grid.timed` | 설명 누락 |
| 78 | `Grid.place` | 설명 누락 |
| 85 | `Grid.append` | 설명 누락 |
| 90 | `Grid.remove` | 설명 누락 |
| 95 | `Grid.with_meter` | 설명 누락 |
| 114 | `beat_at` | 설명 누락 |
| 121 | `BlockEditor.__init__` | 설명 누락 |
| 189 | `BlockEditor._button` | 설명 누락 |
| 194 | `BlockEditor._category` | 설명 누락 |
| 199 | `BlockEditor._symbol` | 설명 누락 |
| 203 | `BlockEditor._choose_note` | 설명 누락 |
| 206 | `BlockEditor._tool` | 설명 누락 |
| 210 | `BlockEditor._draw_palette` | 설명 누락 |
| 237 | `BlockEditor._size` | 설명 누락 |
| 240 | `BlockEditor._pick` | 설명 누락 |
| 249 | `BlockEditor._target` | 설명 누락 |
| 259 | `BlockEditor._drag_to` | 설명 누락 |
| 266 | `BlockEditor._drop` | 설명 누락 |
| 273 | `BlockEditor._click` | 설명 누락 |
| 285 | `BlockEditor._place` | 설명 누락 |
| 289 | `BlockEditor._step` | 설명 누락 |
| 295 | `BlockEditor._change_meter` | 설명 누락 |
| 302 | `BlockEditor.append` | 설명 누락 |
| 308 | `BlockEditor.remove` | 설명 누락 |
| 311 | `BlockEditor.undo` | 설명 누락 |
| 315 | `BlockEditor.change` | 설명 누락 |
| 323 | `BlockEditor._refresh` | 설명 누락 |
| 335 | `BlockEditor._pitch` | 설명 누락 |
| 338 | `BlockEditor._rect` | 설명 누락 |
| 342 | `BlockEditor._scrolled` | 설명 누락 |
| 346 | `BlockEditor._redraw` | 설명 누락 |
| 375 | `BlockEditor._show_row` | 설명 누락 |
| 380 | `BlockEditor.follow` | 설명 누락 |

## `tone_match.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 30 | `capture_adjustments` | Suggest small changes from neutral on an already similar Neural Capture. The level of a processed file says little about playback loudness on the player's rig. Keep Volume at unity and let the player level-match by ear. |
| 36 | `capture_adjustments.<local>.centered` | 설명 누락 |
| 75 | `_profile` | Mean power per FFT bin in each log band, independent of overall level. |
| 86 | `guitar_profile` | Use a bounded set of overlapping windows, retaining out-of-phase stereo. |
| 101 | `read_guitar` | Read at most 20 seconds of a local mono/stereo performance, without playback. |
| 115 | `_read_clip` | Retain original rate and channels for the WAV export. |
| 136 | `_read_ir` | Some .wav cabinet libraries include AIFF data. Check the actual container. |
| 153 | `_ir_profile` | 설명 누락 |
| 162 | `_check_cancelled` | 설명 누락 |
| 167 | `_folder_entries` | Do not walk into links or Windows junctions inside a selected library. |
| 187 | `_zip_entries` | 설명 누락 |
| 204 | `_distance` | 설명 누락 |
| 208 | `compare_library` | Rank local responses by spectral shape. No archive member is extracted. |
| 255 | `clip_identity` | 설명 누락 |
| 260 | `_load_match` | Use the original entry object and verify its bytes, even for duplicate ZIP names. |
| 282 | `apply_ir` | Write the selected guitar segment with cabinet response and full decay, without playback. |

## `tone_match_ui.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 14 | `open_tone_match` | Open with a guitar-only file or with just a completed tone analysis. |
| 19 | `_times` | 설명 누락 |
| 26 | `_analyze` | Worker owns the decoder and IR reader. No Tk calls or playback. |
| 55 | `_export` | 설명 누락 |
| 68 | `_Dial.__init__` | 설명 누락 |
| 80 | `_Dial._press` | 설명 누락 |
| 84 | `_Dial._drag` | 설명 누락 |
| 88 | `_Dial.draw` | 설명 누락 |
| 107 | `_ToneDialog.__init__` | 설명 누락 |
| 208 | `_ToneDialog._t` | 설명 누락 |
| 211 | `_ToneDialog._row` | 설명 누락 |
| 216 | `_ToneDialog._heading` | 설명 누락 |
| 219 | `_ToneDialog._button` | 설명 누락 |
| 224 | `_ToneDialog._note` | 설명 누락 |
| 227 | `_ToneDialog._ready` | 설명 누락 |
| 239 | `_ToneDialog._choose_audio` | 설명 누락 |
| 249 | `_ToneDialog._new_excerpt` | 설명 누락 |
| 254 | `_ToneDialog._choose_library` | 설명 누락 |
| 266 | `_ToneDialog._reset` | 설명 누락 |
| 270 | `_ToneDialog._selection` | 설명 누락 |
| 278 | `_ToneDialog._save` | 설명 누락 |
| 291 | `_ToneDialog._nam` | 설명 누락 |
| 300 | `_ToneDialog._run_or_cancel` | 설명 누락 |
| 319 | `_ToneDialog._start` | 설명 누락 |
| 339 | `_ToneDialog._poll` | 설명 누락 |
| 381 | `_ToneDialog._unlock` | 설명 누락 |
| 390 | `_ToneDialog._destroyed` | 설명 누락 |
| 396 | `_ToneDialog._close` | 설명 누락 |

## `nam_match.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 27 | `client_id` | Public OAuth identifier, configured only by an operator ready to enable the API. |
| 35 | `bounds` | 설명 누락 |
| 45 | `excerpt` | Read only the chosen section. Re-encode to drop tags, original channels and paths. |
| 101 | `_request` | Do not follow redirects or carry authorization into an upload request. |
| 117 | `_api` | 설명 누락 |
| 149 | `_clean` | 설명 누락 |
| 155 | `_seconds` | 설명 누락 |
| 161 | `_check` | 설명 누락 |
| 166 | `login` | Device grant for the local app without a redirect listener. Session ends at close. |
| 203 | `_destination` | 설명 누락 |
| 215 | `_put` | 설명 누락 |
| 238 | `_result` | 설명 누락 |
| 253 | `search` | Upload exactly the confirmed encoded bytes once. Never silently retry. |

## `nam_ui.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 30 | `_range` | 설명 누락 |
| 38 | `open_nam` | 설명 누락 |
| 43 | `_Dialog.__init__` | 설명 누락 |
| 119 | `_Dialog.t` | 설명 누락 |
| 122 | `_Dialog._destroyed` | 설명 누락 |
| 129 | `_Dialog._clear` | 설명 누락 |
| 133 | `_Dialog._choose` | 설명 누락 |
| 141 | `_Dialog._busy` | 설명 누락 |
| 149 | `_Dialog._run` | 설명 누락 |
| 155 | `_Dialog._run.<local>.worker` | 설명 누락 |
| 168 | `_Dialog._poll` | 설명 누락 |
| 198 | `_Dialog._disconnect` | 설명 누락 |
| 205 | `_Dialog._connect` | 설명 누락 |
| 212 | `_Dialog._prepare` | 설명 누락 |
| 221 | `_Dialog._save` | 설명 누락 |
| 235 | `_Dialog._confirm` | 설명 누락 |
| 256 | `_Dialog._show` | 설명 누락 |

## `practice_chart.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 40 | `meter_slots` | Return the number of cells in one bar. |
| 50 | `ChartError.__init__` | 설명 누락 |
| 58 | `_plain_text` | 설명 누락 |
| 65 | `normalize_key` | Accept a bare tonic, major/minor label or common short form. |
| 86 | `Bar.__post_init__` | 설명 누락 |
| 102 | `_validate_bars` | 설명 누락 |
| 127 | `PracticeProject.__post_init__` | 설명 누락 |
| 151 | `PracticeProject.slots_per_pulse` | The BPM pulse is a dotted quarter in 6/8 and a quarter otherwise. |
| 156 | `PracticeProject.seconds_per_slot` | 설명 누락 |
| 160 | `PracticeProject.unresolved_bars` | Return one-based bar numbers requiring confirmation before rendering. |
| 165 | `_cadence_degree` | Give the degree its diatonic letter when a single accidental suffices. |
| 176 | `cadence_chart` | Build a four-bar jazz cadence or a series through all keys by ascending fourths. |
| 200 | `_parse_bar` | 설명 누락 |
| 217 | `parse_chart` | Parse pipe-separated bars with optional section headers and one outer fence. |
| 262 | `format_chart` | Format valid chart text while preserving every bar's timing and section. |
| 285 | `transpose_chart` | Transpose harmonic roots and slash bass independently, retaining chord quality. |
| 317 | `transpose_key` | Shift a known key label while keeping the major or minor mode. |
| 330 | `build_prompt` | Create a local, provider-independent request for a draft chart. |
| 358 | `save_project` | Atomically save the chart and arrangement settings as UTF-8 JSON. |
| 381 | `_unique_fields` | 설명 누락 |
| 388 | `load_project` | Return a wholly validated project, leaving existing app state to the caller. |

## `practice_audio.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 41 | `MixSettings.__post_init__` | 설명 누락 |
| 53 | `MixSettings.enabled` | 설명 누락 |
| 94 | `_groove_for` | Use the original voicing, timbre and dynamics with meter-specific hits. |
| 120 | `_check_cancelled` | 설명 누락 |
| 125 | `_pcm16` | 설명 누락 |
| 131 | `_percussion` | Precompute bounded one-shots with deterministic noise and smooth tails. |
| 135 | `_percussion.<local>.voice` | 설명 누락 |
| 141 | `_percussion.<local>.noise` | 설명 누락 |
| 156 | `_add_hit` | 설명 누락 |
| 162 | `_tone` | Place a harmonic voice with an attack and release inside the chord slot. |
| 178 | `_slots` | Start at each chord boundary even when the groove has no hit there. |
| 185 | `_music_bar` | 설명 누락 |
| 216 | `_PracticeReader.__init__` | 설명 누락 |
| 222 | `_PracticeReader.getnframes` | 설명 누락 |
| 225 | `_PracticeReader.getframerate` | 설명 누락 |
| 228 | `_PracticeReader.getnchannels` | 설명 누락 |
| 231 | `_PracticeReader.getsampwidth` | 설명 누락 |
| 234 | `_PracticeReader.setpos` | 설명 누락 |
| 239 | `_PracticeReader.readframes` | Apply one mix snapshot to a bounded frame range. |
| 270 | `PracticeAudio.__init__` | 설명 누락 |
| 278 | `PracticeAudio.open_mix` | Open aligned tracks for a single reader; no output device is created. |
| 284 | `PracticeAudio.close` | Remove owned temporary files after all readers have stopped. |
| 288 | `PracticeAudio.export` | Save a mono mix or isolated part without the pre-roll; reject overwrite. |
| 318 | `_encode_mp3` | Run only the bundled converter on a generated WAV, without console or audio output. |
| 348 | `render_practice` | Generate four aligned local tracks, one bar per frame allocation. |
| 359 | `render_practice.<local>.frame` | 설명 누락 |

## `practice_ui.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 34 | `_PracticeSession.__init__` | 설명 누락 |
| 44 | `_PracticeSession._render_key` | 설명 누락 |
| 48 | `_PracticeSession.busy` | 설명 누락 |
| 52 | `_PracticeSession.playback_active` | 설명 누락 |
| 58 | `_PracticeSession._start_job` | 설명 누락 |
| 67 | `_PracticeSession._start_job.<local>.work` | 설명 누락 |
| 85 | `_PracticeSession.play` | 재생 직전과 비동기 준비 완료 시 앱의 장치 사용 조건을 확인한다. |
| 97 | `_PracticeSession._play_ready` | 설명 누락 |
| 112 | `_PracticeSession.export` | 내보내기에는 시작 시점 믹서 값의 불변 사본을 사용한다. |
| 117 | `_PracticeSession.suspend` | 타 기능이 장치를 쓰기 전에 지연된 재생 요청까지 취소한다. |
| 127 | `_PracticeSession.cancel` | 설명 누락 |
| 136 | `_PracticeSession.poll` | 완료된 작업의 소유권을 옮기고 취소된 반주를 즉시 회수한다. |
| 173 | `_PracticeSession._close_audio` | 설명 누락 |
| 178 | `_PracticeSession.close` | 설명 누락 |
| 187 | `_PracticeSession.wait_closed` | 설명 누락 |
| 208 | `PracticeWindow.__init__` | 설명 누락 |
| 227 | `PracticeWindow._text` | 설명 누락 |
| 230 | `PracticeWindow._label` | 설명 누락 |
| 233 | `PracticeWindow._button` | 설명 누락 |
| 239 | `PracticeWindow._build` | 설명 누락 |
| 280 | `PracticeWindow._text_box` | 설명 누락 |
| 292 | `PracticeWindow._build_chart_tab` | 설명 누락 |
| 323 | `PracticeWindow._build_cadence_tab` | 설명 누락 |
| 359 | `PracticeWindow._apply_cadence` | 설명 누락 |
| 360 | `PracticeWindow._apply_cadence.<local>.apply` | 설명 누락 |
| 380 | `PracticeWindow._build_prompt_tab` | 설명 누락 |
| 402 | `PracticeWindow._build_mix` | 설명 누락 |
| 458 | `PracticeWindow._mix_changed` | 설명 누락 |
| 464 | `PracticeWindow._changed` | 설명 누락 |
| 473 | `PracticeWindow._tempo_unit` | 설명 누락 |
| 477 | `PracticeWindow._project` | 설명 누락 |
| 482 | `PracticeWindow._read_project` | 설명 누락 |
| 490 | `PracticeWindow._show_project` | 설명 누락 |
| 513 | `PracticeWindow._commit` | 설명 누락 |
| 528 | `PracticeWindow._report` | 설명 누락 |
| 535 | `PracticeWindow._preview` | 설명 누락 |
| 536 | `PracticeWindow._preview.<local>.apply` | 설명 누락 |
| 543 | `PracticeWindow._transpose` | 설명 누락 |
| 544 | `PracticeWindow._transpose.<local>.apply` | 설명 누락 |
| 553 | `PracticeWindow._prompt` | 설명 누락 |
| 554 | `PracticeWindow._prompt.<local>.prepare` | 설명 누락 |
| 570 | `PracticeWindow._save` | 설명 누락 |
| 582 | `PracticeWindow._open` | 설명 누락 |
| 597 | `PracticeWindow._toggle` | 설명 누락 |
| 598 | `PracticeWindow._toggle.<local>.toggle` | 설명 누락 |
| 607 | `PracticeWindow._stop` | 설명 누락 |
| 610 | `PracticeWindow._export` | 설명 누락 |
| 621 | `PracticeWindow._seek_bar` | 설명 누락 |
| 627 | `PracticeWindow._update_cursor` | 설명 누락 |
| 643 | `PracticeWindow._refresh` | 설명 누락 |
| 666 | `PracticeWindow.playback_active` | 설명 누락 |
| 669 | `PracticeWindow.suspend` | 설명 누락 |
| 672 | `PracticeWindow.close` | 설명 누락 |
| 679 | `PracticeWindow.wait_closed` | 설명 누락 |
| 682 | `PracticeWindow._finish_close` | 설명 누락 |

## `tests/test_song_chords.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 9 | `chord_audio` | 옥타브·상대 음량을 지정한 결정론적 화음 PCM을 만든다. |
| 19 | `SongChordTests.test_detuned_major_minor_and_sus_keep_their_harmonic_identity` | 설명 누락 |
| 29 | `SongChordTests.test_tuning_is_bounded_and_weak_evidence_falls_back` | 설명 누락 |
| 40 | `SongChordTests.test_major_minor_suspended_and_slash_chords` | 기타 운지 없이 기본·서스펜디드·저음 전위 기호를 보존한다. |
| 53 | `SongChordTests.test_identical_pitch_collections_keep_alternative_interpretations` | C6와 Am7의 구성음이 같아도 하나를 유일한 정답으로 표시하지 않는다. |
| 63 | `SongChordTests.test_silence_noise_and_single_note_do_not_fabricate_chords` | 무음·비주기 잡음·단음에서 화음을 만들어 내지 않는다. |
| 72 | `SongChordTests.test_stereo_antiphase_and_quiet_defining_tone` | 역상 채널을 합쳐 지우거나 평균보다 작은 장3도를 버리지 않는다. |
| 79 | `SongChordTests.test_progress_cancellation_and_input_bounds` | 분할 처리의 진행률·취소와 유한 입력 경계를 검사한다. |

## `tests/test_playback.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 18 | `write_test_wav` | 재생 경계를 구별할 수 있는 작은 stereo PCM을 만든다. |
| 27 | `wait_for` | 시간 제한 안에서 작업자 상태 전이를 기다려 멈춤을 검출한다. |
| 39 | `SilentOutput.__init__` | 선택적으로 첫 쓰기를 고정해 동시 명령을 재현한다. |
| 48 | `SilentOutput.start` | 가짜 장치는 별도 준비가 필요 없다. |
| 51 | `SilentOutput.write` | 실제 전달 PCM을 복사하고 테스트 요청에 따라 잠깐 기다린다. |
| 58 | `SilentOutput.stop` | 곡 끝의 대기 오디오가 보존되었음을 기록한다. |
| 62 | `SilentOutput.abort` | 탐색/중단 시 대기 오디오 폐기를 기록한다. |
| 66 | `SilentOutput.close` | 출력 자원이 해제되었음을 기록한다. |
| 74 | `PlayerTests.test_explicit_play_drains_exact_pcm_at_eof` | 명령 전 장치는 열지 않고 마지막 짧은 블록도 정확히 전달한다. |
| 92 | `PlayerTests.test_stop_during_write_cannot_advance_or_restart` | 멈춘 뒤 도착한 이전 쓰기 완료가 새 위치를 오염시키지 않는다. |
| 113 | `PlayerTests.test_seek_during_write_discards_stale_position` | 탐색 전 블록 완료가 도착해도 새 위치의 PCM부터 재생한다. |
| 133 | `PlayerTests.test_device_failure_is_visible_and_retry_is_explicit` | 장치 실패는 오류 상태로 노출하며 자동 재생 재시도하지 않는다. |
| 148 | `PlayerTests.test_preparation_decodes_range_and_owns_only_temporary_output` | 실제 FFmpeg 구간 변환과 임시 PCM 정리를 확인한다. |
| 161 | `PlayerTests.test_cancelled_preparation_has_no_owned_output` | 준비 시작 전에 취소되면 원본만 남는다. |
| 170 | `PlayerTests.test_stale_preparation_is_cleaned_without_playing` | 이전 파일의 늦은 준비 결과는 채택하거나 소리 내지 않는다. |
| 187 | `PlayerTests.test_stop_cancels_decode_autoplay_intent` | 준비 중 정지를 누르면 완료 이벤트가 와도 재생하지 않는다. |
| 204 | `PracticeArbitrationTests.test_pending_practice_output_blocks_other_players_until_suspended` | 설명 누락 |
| 229 | `TransportTests.test_count_in_plays_once_per_start_and_is_skipped_on_loop` | 설명 누락 |
| 247 | `TransportTests.test_initial_state_never_autoplays` | 준비 완료만으로 소리가 나지 않는다. |
| 254 | `TransportTests.test_pause_seek_and_stop` | 일시정지는 위치를 보존하고 정지는 맨 앞으로 돌아간다. |
| 267 | `TransportTests.test_loop_is_half_open_and_never_overreads` | 반복 끝을 넘지 않는 블록만 읽고 정확한 시작으로 돌아간다. |
| 278 | `TransportTests.test_eof_finishes_and_play_restarts` | 곡 끝은 한 번 종료하고 재생 요청 시 처음부터 시작한다. |
| 290 | `TransportTests.test_seek_to_eof_while_playing_finishes_without_empty_block` | 재생 중 맨 끝 탐색은 길이 0인 오디오 블록을 만들지 않는다. |
| 298 | `TransportTests.test_invalid_commands_preserve_state` | 잘못된 시간과 반복 범위는 이전 재생 상태를 변경하지 않는다. |
| 310 | `TransportTests.test_pcm_block_preserves_stereo_and_bounds` | 실제 WAV에서 지정된 프레임만 float32로 읽는다. |

## `tests/test_playback_ui.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 15 | `PlaybackUiTests.test_analysis_does_not_autoplay_and_bar_seek_is_relative` | 30초 원본 오프셋이 있어도 선택 마디의 구간 상대 시각으로 탐색한다. |
| 34 | `PlaybackUiTests.test_following_playhead_changes_page_without_losing_labels` | 재생 마디가 다음 페이지로 넘어가도 모든 코드와 근거를 유지한다. |
| 46 | `PlaybackUiTests.test_missing_source_controls_and_work_exclusion` | 원본 연결이 없으면 재생은 비활성화하고 다른 작업 중에는 시작하지 않는다. |
| 57 | `PlaybackUiTests.test_grid_edit_clears_obsolete_loop_and_selection` | 마디 격자를 바꾸면 예전 마디 시간으로 반복하지 않는다. |
| 69 | `PlaybackUiTests.test_connected_transport_retains_chart_height_with_expanded_settings` | 원본이 연결된 최소 창·150% 배율에서도 설정과 악보 공간을 유지한다. |

## `tests/test_chord_edits.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 22 | `ChordEditTests.test_tone_reopen_preserves_clipping_warning_and_reference_comparison` | 설명 누락 |
| 51 | `ChordEditTests.test_invalid_persisted_reference_is_rejected_before_use` | 설명 누락 |
| 64 | `ChordEditTests.test_missing_or_empty_symbols_are_rejected_even_when_corrected` | 필수 표시 기호가 없는 원본은 수동 수정으로 가려져도 수락하지 않는다. |
| 84 | `ChordEditTests.test_open_missing_symbol_keeps_current_result_and_media_link` | 검증 실패는 기존 결과·원본 연결을 바꾸거나 잘못된 결과를 렌더링하지 않는다. |
| 105 | `ChordEditTests.test_malformed_evidence_is_rejected_before_rendering` | 다시 연 파일의 잘못된 근거·후보는 화면을 바꾸기 전에 거절한다. |
| 123 | `ChordEditTests.test_reopened_full_mix_chords_keep_independent_tone_separation_metadata` | 코드 출처가 전체 음원이어도 기타 톤 분리 여부는 따로 보존한다. |
| 142 | `ChordEditTests.test_all_supported_chords_and_six_nine_inversion_parse` | 기존 41종과 12근음을 수정 입력에서도 빠짐없이 지원한다. |
| 155 | `ChordEditTests.test_correction_preserves_original_and_removes_stale_acoustics` | 다른 코드로 수정해도 원본은 유지하고 자동 근거는 새 코드에 붙이지 않는다. |
| 172 | `ChordEditTests.test_long_event_changes_every_continuation_with_full_mix_guard` | 여러 마디에 걸친 수정 기호와 분수코드는 보존하고 운지는 숨긴다. |
| 184 | `ChordEditTests.test_unknown_and_invalid_corrections_are_atomic` | 미확정 수정과 검증 실패가 원본 및 직전 유효 상태를 오염시키지 않는다. |
| 196 | `ChordEditTests.test_save_reopen_validates_and_does_not_restore_local_audio_paths` | 수정 JSON을 다시 열되 원본 경로와 실행 지시 같은 임의 필드는 사용하지 않는다. |

## `tests/test_recent_results.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 18 | `HistoryTests.setUp` | 설명 누락 |
| 27 | `HistoryTests.test_mixed_results_keep_four_and_do_not_refresh_on_open` | 설명 누락 |
| 46 | `HistoryTests.test_exact_expiry_and_manual_file_preservation` | 설명 누락 |
| 65 | `HistoryTests.test_correction_undo_lyrics_and_manual_import` | 설명 누락 |
| 85 | `HistoryTests.test_source_path_and_link_secrets_excluded` | 설명 누락 |
| 93 | `HistoryTests.test_concurrent_edits_reject_stale_writer` | 설명 누락 |
| 103 | `HistoryTests.test_link_history_hides_temporary_name_and_link` | 설명 누락 |
| 115 | `HistoryTests.test_corrupt_record_does_not_replace_view` | 설명 누락 |
| 128 | `HistoryTests.test_locked_storage_preserves_analysis_and_existing_rows` | 설명 누락 |
| 141 | `HistoryTests.test_open_recent_keeps_age_and_requires_explicit_relink` | 설명 누락 |

## `tests/test_chord_edit_ui.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 19 | `ChordEditUiTests.test_editor_apply_undo_restore_and_language_preserve_original` | 코드 편집 후 원본·페이지는 보존되고 잘못된 입력은 부분 반영되지 않는다. |
| 46 | `ChordEditUiTests.test_reopen_is_atomic_and_requires_source_relink` | 저장 결과를 열어도 자동 재생하지 않고 잘못된 JSON은 현재 결과를 유지한다. |
| 65 | `ChordEditUiTests.test_html_includes_edit_without_claiming_machine_confidence` | 리포트의 수정 기호와 사용자 수정 표시가 원본의 확률 점수를 상속하지 않는다. |

## `tests/test_stem_mixer.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 15 | `fake_decode` | 입력 대신 3초 PCM을 만들어 분리 경계 밖을 재현한다. |
| 23 | `fake_separate` | 서로 다른 고정값의 정렬된 6 stem을 두 조각으로 전달한다. |
| 32 | `StemMixerTests.test_guitar_chordino_uses_only_prepared_stereo_and_preserves_original_times` | 직접 분석은 분리·저장·출력을 재시작하지 않고 구간 시작점을 한 번만 더한다. |
| 75 | `StemMixerTests.test_guitar_chordino_cancel_clear_and_late_completion` | 늦은 결과를 무시하고 작업자가 임시 파일을 놓은 뒤에만 회수한다. |
| 112 | `StemMixerTests.test_unavailable_or_truncated_guitar_leaves_bank_reusable` | 파일이 잘리면 명시적 실패를 남기고 같은 세션에서 재시도할 수 있다. |
| 141 | `StemMixerTests.test_mixer_button_displays_independent_timed_chart_and_reuses_it` | 가짜 위젯으로 실제 버튼·표시 콜백을 호출하고 새 창·원본 차트 쓰기를 막는다. |
| 190 | `StemMixerTests.test_separator_cancellation_is_normalized_and_temp_files_cleaned` | 실제 모델의 취소 예외를 UI가 오류로 오인하지 않고 임시 파일도 회수한다. |
| 196 | `StemMixerTests.test_separator_cancellation_is_normalized_and_temp_files_cleaned.<local>.close` | 실제 정리 뒤 경로만 남겨 파일 수명을 검사한다. |
| 211 | `StemMixerTests.test_session_prepares_once_exports_and_retires_resources` | 비동기 세션은 fader마다 재추론하지 않고 내보내기와 종료를 기다린다. |
| 240 | `StemMixerTests.test_session_cancelled_late_preparation_cannot_replace_state` | 취소 후 도착한 모델 결과는 표시하거나 재생하지 않고 회수한다. |
| 269 | `StemMixerTests.test_player_uses_mixer_pcm_without_an_extra_wav` | 실제 재생 작업자가 믹서 reader를 소비하고 명시적 요청 전 출력하지 않는다. |
| 297 | `StemMixerTests.prepare` | 모델 실행만 대체하고 임시 파일·믹싱·내보내기는 실제 구현을 쓴다. |
| 303 | `StemMixerTests.test_gain_mute_solo_and_reader_reuse` | 분리 한 번 이후 상태 변경만으로 같은 파일의 믹스를 바꾼다. |
| 325 | `StemMixerTests.test_export_is_aligned_and_does_not_overwrite` | 개별·믹스 WAV 길이와 기존 파일·원본 보호를 확인한다. |
| 347 | `StemMixerTests.test_invalid_levels_and_stem_alignment_are_rejected` | 범위를 벗어난 gain과 모델의 누락·길이 불일치는 즉시 거절한다. |

## `tests/test_stem_mixer_ui.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 15 | `StemMixerUiTests.test_mixer_output_excludes_original_transport_but_still_allows_pause` | 출력 해제 전 원본 재생을 막아도 믹서 일시정지 버튼은 동작해야 한다. |
| 26 | `StemMixerUiTests.test_prepare_controls_export_language_and_close` | 창을 열기만 해서는 추론·재생하지 않으며 준비 후 재사용과 저장이 가능하다. |
| 63 | `StemMixerUiTests.test_busy_mixer_blocks_other_audio_and_closing_is_nonblocking` | 악기 분리 중에는 다른 작업이 장치·모델을 열 수 없다. |

## `tests/test_chart_pdf.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 13 | `pdf_result` | 저작권 음원 없이 코드 후보와 긴 페이지를 재현한다. |
| 31 | `ChartPdfTests.test_legacy_pdf_details_use_the_selected_source_offset` | 설명 누락 |
| 41 | `ChartPdfTests.test_method_identity_is_visible_on_every_page` | 설명 누락 |
| 53 | `ChartPdfTests.test_a4_pages_manual_edits_korean_evidence_and_no_fingering` | 설명 누락 |
| 75 | `ChartPdfTests.test_dense_events_survive_in_linked_details` | 설명 누락 |
| 86 | `ChartPdfTests.test_existing_destination_cancel_and_partial_cleanup` | 설명 누락 |

## `tests/test_chart_pdf_ui.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 14 | `ChartPdfUiTests.test_save_and_explicit_preview_do_not_send_a_print_job` | 설명 누락 |
| 31 | `ChartPdfUiTests.test_error_does_not_launch_preview_or_leave_a_busy_worker` | 설명 누락 |

## `tests/test_music_diagnostics.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 7 | `MusicDiagnosticsTests.test_real_cqt_corrections_pcm_mixer_pdf_and_portaudio_runtime` | 설명 누락 |

## `tools/compare_chord_frontends.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 16 | `synthesize` | 배음 유무만 다른 2.4초 화음을 만들고 두 분석기에 같은 PCM을 준다. |
| 28 | `benchmark` | 동일 사례의 가장 긴 구간과 후보를 평가하고 실패 사례도 결과에 남긴다. |

## `tools/verify_chart_pdf.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 15 | `main` | 새 QA 폴더에서만 저장하고 테스트 문서 경로와 페이지 수를 출력한다. |

## `app.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 39 | `_ensure_standard_streams` | 콘솔 없는 EXE에서도 외부 라이브러리가 표준 출력에 안전하게 쓰도록 한다. |
| 132 | `_thumb_pixels` | 손잡이의 둥근 양 끝과 마우스로 잡을 수 있는 양옆 여백을 그린다. |
| 153 | `_configure_scrollbars` | 언어 전환 시에도 같은 이미지와 기본 스크롤바 동작을 유지한다. |
| 194 | `_scrollable_text` | 추천과 리포트 본문에 앱 공통 스크롤바를 연결한다. |
| 204 | `_window_work_area` | 작업 표시줄을 제외한 Windows 주 모니터 영역을 얻고 다른 환경에서는 화면으로 대체한다. |
| 220 | `_center_window` | 작업 영역과 창 테두리 여유 안에서 초기 크기와 최소 크기를 함께 정한다. |
| 235 | `_portable_root` | 소스 실행 또는 PyInstaller onedir 실행의 포터블 루트를 반환한다. |
| 246 | `_runtime_data_root` | 패키지 사용자 데이터 또는 기존 포터블 데이터 경로를 준비한다. |
| 267 | `_input_method_label` | 입력 방법의 안정적인 코드에 대응하는 언어별 화면 라벨을 만든다. |
| 272 | `_input_method_code` | 한국어 또는 영어 입력 방법 라벨을 안정적인 코드로 되돌린다. |
| 283 | `ToneMatchApp.__init__` | 영구 상태를 준비하고 전체 Tkinter 화면과 이벤트 루프를 구성한다. |
| 390 | `ToneMatchApp.ui_font` | 현재 언어에 맞춰 사용자가 지정한 기본 UI 글꼴을 반환한다. |
| 394 | `ToneMatchApp._load_settings` | 이전 실행의 언어·장치·코드 분석 설정을 읽되 손상된 파일은 무시한다. |
| 414 | `ToneMatchApp._save_settings` | 다음 실행에서도 유지할 언어·장치·연산 백엔드 선택을 작은 JSON으로 저장한다. |
| 427 | `ToneMatchApp._configure_style` | 현재 언어 글꼴과 어두운 색상표를 모든 공통 위젯 스타일에 적용한다. |
| 489 | `ToneMatchApp._panel` | 공통 배경과 여백을 가진 카드형 패널을 만들어 즉시 배치한다. |
| 495 | `ToneMatchApp._field_label` | Keep each caption and its help target together, including in the two-column panel. |
| 507 | `ToneMatchApp._sync_left_scroll_region` | 입력 내용이 짧아져도 빈 영역을 스크롤하지 않도록 범위와 현재 위치를 제한한다. |
| 519 | `ToneMatchApp._resize_left_scroll_content` | 창 너비가 바뀌어도 입력 카드 내부 프레임이 캔버스 폭을 정확히 채우게 한다. |
| 525 | `ToneMatchApp._refresh_status_text` | 긴 상태 메시지를 고정 높이의 읽기 전용 스크롤 영역에 표시한다. |
| 533 | `ToneMatchApp._resize_result_labels` | 긴 결과 제목과 요약을 실제 결과 패널 너비에 맞춰 줄바꿈한다. |
| 539 | `ToneMatchApp._resize_header` | 작은 창에서는 장식 제목을 접고 언어·장비 선택을 같은 행으로 배치한다. |
| 561 | `ToneMatchApp._enable_left_mousewheel` | 포인터가 입력 카드 위에 있을 때 휠을 해당 세로 스크롤에 연결한다. |
| 565 | `ToneMatchApp._disable_left_mousewheel` | 포인터가 입력 카드를 벗어나면 다른 화면의 휠 동작을 방해하지 않게 연결을 푼다. |
| 569 | `ToneMatchApp._scroll_left_panel` | Windows 마우스 휠 회전량을 입력 카드의 세로 이동 단위로 변환한다. |
| 574 | `ToneMatchApp._build_ui` | 입력·결과·개발자·변경 기록과 하단 상태를 현재 언어로 구성한다. |
| 877 | `ToneMatchApp._build_voicing_tab` | 한 줄에 한 마디씩 전체 코드표를 표시한다. |
| 991 | `ToneMatchApp._build_chart_display_options` | 설명 누락 |
| 1004 | `ToneMatchApp._build_chart_display_options.<local>.change` | 설명 누락 |
| 1011 | `ToneMatchApp._build_chart_display_options.<local>.selector` | 설명 누락 |
| 1030 | `ToneMatchApp._shape_shift` | 설명 누락 |
| 1033 | `ToneMatchApp._grid_notice` | 설명 누락 |
| 1046 | `ToneMatchApp._resize_chart` | 실제 창 너비에 맞춰 박 칸 너비를 갱신한다. |
| 1054 | `ToneMatchApp._toggle_chart_settings` | 좁은 창의 코드표 높이를 확보하면서 필요할 때만 수동 마디 설정을 펼친다. |
| 1065 | `ToneMatchApp._scroll_chart` | 악보 위의 휠만 해당 세로 스크롤로 전달해 다른 입력 패널과 충돌하지 않게 한다. |
| 1077 | `ToneMatchApp._apply_chart_settings` | 입력한 일정 템포·마디당 박 수·첫 마디 위치를 검증한 뒤 음원 재분석 없이 재배치한다. |
| 1113 | `ToneMatchApp._chart_pointer` | Resolve the exact clicked segment without registering callbacks on every redraw. |
| 1127 | `ToneMatchApp._draw_chart_page` | 화면은 인쇄 페이지 경계와 무관하게 마지막 마디까지 이어진다. |
| 1156 | `ToneMatchApp._can_play_audio` | 녹음·AI·장치 진단과 원본 재생이 장치를 동시에 잡지 않게 한다. |
| 1168 | `ToneMatchApp._open_chord_editor` | 현재 마디의 이벤트를 편집하며 자동 추정과 사용자의 입력을 분리한다. |
| 1186 | `ToneMatchApp._apply_chord_edit` | 검증된 수정 지도만 반영하고 제한된 되돌리기 이력을 보존한다. |
| 1202 | `ToneMatchApp._undo_chord_edit` | 원본 분석은 건드리지 않고 가장 최근 수정 지도만 복원한다. |
| 1210 | `ToneMatchApp._expire_recent` | 장시간 실행 중에도 만료 기록을 정리한다. 메뉴를 열 때에도 다시 확인한다. |
| 1221 | `ToneMatchApp._remember_analysis` | 취소되지 않은 새 분석만 목록에 추가한다. |
| 1232 | `ToneMatchApp._save_recent_edits` | 직접 연 JSON과 만료된 결과에는 자동 저장을 적용하지 않는다. |
| 1244 | `ToneMatchApp._recent_menu_items` | 현재 언어로 분석 종류, 파일 이름과 완료 시각을 표시한다. |
| 1262 | `ToneMatchApp._open_recent` | 녹음이나 연결된 오디오 없이 검증된 결과만 다시 표시한다. |
| 1276 | `ToneMatchApp._open_result` | 검증을 마친 로컬 결과만 열고 이전 오디오 연결과 되돌리기 이력은 지운다. |
| 1293 | `ToneMatchApp._link_playback_source` | 사용자가 직접 고른 원본만 재생 구간에 연결하고 자동 재생하지 않는다. |
| 1305 | `ToneMatchApp._suspend_playback` | 장치 작업 진입 전에 재생을 멈추고 남은 출력의 종료 여부를 반환한다. |
| 1315 | `ToneMatchApp._open_tone_match` | 설명 누락 |
| 1325 | `ToneMatchApp._open_practice` | 연습 프로젝트를 독립 창에서 열고 이미 열린 창의 편집을 보존한다. |
| 1341 | `ToneMatchApp._release_practice` | 종료한 연습 창만 현재 참조에서 해제한다. |
| 1346 | `ToneMatchApp._can_start_practice` | 원본 출력의 해제가 끝나고 다른 장치 작업이 없을 때만 재생한다. |
| 1351 | `ToneMatchApp._mixer_request` | 설명 누락 |
| 1371 | `ToneMatchApp._mixer_link_options` | 설명 누락 |
| 1381 | `ToneMatchApp._open_mixer` | Use the MR source and range. Opening the window never downloads or separates. |
| 1404 | `ToneMatchApp._can_start_mixer` | 믹서 자신의 재생은 유지하되 다른 장치·모델 작업과 충돌하지 않게 한다. |
| 1410 | `ToneMatchApp._select_chart_bar` | 클릭한 구간을 현재 재생 위치와 별도로 기억한다. |
| 1429 | `ToneMatchApp._step_chart_bar` | 키보드 좌우로 마디를 선택해 마우스 없이 탐색·반복할 수 있게 한다. |
| 1441 | `ToneMatchApp._reset_chart_reader` | 설명 누락 |
| 1458 | `ToneMatchApp._mark_cue` | 설명 누락 |
| 1467 | `ToneMatchApp._display_cue` | 설명 누락 |
| 1475 | `ToneMatchApp._paint_active_cell` | 설명 누락 |
| 1480 | `ToneMatchApp._beat_cursor` | 설명 누락 |
| 1500 | `ToneMatchApp._follow_playback` | Use the excerpt clock for both the current chord and the highlighted measure. |
| 1516 | `ToneMatchApp._scroll_to_bar` | 설명 누락 |
| 1527 | `ToneMatchApp._update_edit_controls` | 선택 마디와 박을 표시하며 분석 결과가 없으면 편집을 비활성화한다. |
| 1544 | `ToneMatchApp._highlight_chart_bars` | Update only the rows whose playing or selected state may have changed. |
| 1559 | `ToneMatchApp._render_chord_chart` | 분석 이벤트는 변경하지 않고 수동 마디 설정에 따른 별도 화면 모델을 만든다. |
| 1585 | `ToneMatchApp._build_harmony_reference_tab` | 음원 분석과 분리된 코드·스케일 이론 사전을 스크롤 가능한 상위 탭에 만든다. |
| 1603 | `ToneMatchApp._build_harmony_reference_tab.<local>.label` | 가변 폭의 이론 설명 라벨을 만들고 창 너비에 맞춰 줄바꿈하도록 등록한다. |
| 1665 | `ToneMatchApp._populate_harmony_types` | 현재 분류의 이론 목록을 번역해 채우되 언어 전환 시 선택 코드를 보존한다. |
| 1678 | `ToneMatchApp._change_harmony_root` | 사전 기준음을 바꾸고 화음·음계 및 건반 표시를 함께 갱신한다. |
| 1683 | `ToneMatchApp._change_harmony_category` | 코드·스케일·다이어토닉 분류를 전환하고 각각의 이전 선택을 복원한다. |
| 1688 | `ToneMatchApp._change_harmony_type` | 종류 선택을 언어와 무관한 키로 저장하고 이론 정보를 갱신한다. |
| 1693 | `ToneMatchApp._change_harmony_size` | 다이어토닉 건반 예시를 삼화음 또는 7화음으로 전환한다. |
| 1698 | `ToneMatchApp._select_harmony_degree` | 선택한 다이어토닉 도수의 화음을 표시하되 분석 결과는 변경하지 않는다. |
| 1705 | `ToneMatchApp._refresh_harmony_reference` | 사전 데이터만 읽어 이론 설명과 건반을 갱신하며 음원 분석을 호출하지 않는다. |
| 1726 | `ToneMatchApp._show_harmony_degree` | 다이어토닉 행의 이론적 철자를 유지하며 선택 화음의 표시 데이터를 만든다. |
| 1734 | `ToneMatchApp._display_harmony_tones` | 음정과 구성음을 실제 검출 결과가 아닌 이론 건반 예시로 표시한다. |
| 1743 | `ToneMatchApp._draw_harmony_keyboard` | 선택 화음·스케일의 실제 음정 위치만 두세 옥타브 건반에 색칠한다. |
| 1773 | `ToneMatchApp._resize_harmony_content` | 사전 내용 폭과 설명 줄바꿈을 실제 탭 폭에 맞춰 가로 넘침을 막는다. |
| 1780 | `ToneMatchApp._sync_harmony_scroll_region` | 작은 창에서도 이론 설명과 다이어토닉 표 전체를 세로 스크롤로 제공한다. |
| 1786 | `ToneMatchApp._bind_harmony_mousewheel` | 사전 내부 컨트롤에서만 휠을 연결해 다른 작업 탭의 스크롤을 보존한다. |
| 1792 | `ToneMatchApp._scroll_harmony_reference` | 사전 페이지의 세로 위치만 바꾸고 콤보박스 선택은 휠로 변경하지 않는다. |
| 1797 | `ToneMatchApp._track_options` | 설명 누락 |
| 1807 | `ToneMatchApp._build_stem_removal_tab` | 원본과 분리된 악기 선택을 받는 독립적인 스크롤 탭을 만든다. |
| 1967 | `ToneMatchApp._sync_stem_scroll_region` | 내용 전체와 현재 뷰포트 중 큰 높이를 악기 제거 탭 스크롤 범위로 사용한다. |
| 1975 | `ToneMatchApp._resize_stem_scroll_content` | 창 폭이 달라져도 악기 제거 폼이 탭의 가로 공간을 채우게 한다. |
| 1985 | `ToneMatchApp._bind_stem_mousewheel` | 캔버스 안의 자식 위젯 위에서도 폼을 스크롤할 수 있게 연결한다. |
| 1991 | `ToneMatchApp._refresh_stem_status_text` | 긴 단계 안내가 고정 하단 영역의 높이를 늘리지 않게 표시한다. |
| 2001 | `ToneMatchApp._scroll_stem_tab` | 악기 제거 탭 위의 Windows 마우스 휠을 해당 캔버스에만 적용한다. |
| 2007 | `ToneMatchApp._open_feedback` | 상단과 사용자 리포트에서 같은 비공개 초안 창을 연다. |
| 2012 | `ToneMatchApp._build_changelog_tab` | 패치 버전·변경사항·알려진 제한을 현재 언어로 읽는 탭을 만든다. |
| 2035 | `ToneMatchApp._build_spectrum_tab` | 선택한 입력 장치의 파형·주파수·레벨을 보여주는 실시간 탭을 만든다. |
| 2147 | `ToneMatchApp._build_reference_compare_tab` | 분석한 기준 스펙트럼과 실시간 입력의 레벨 정규화 차이 탭을 만든다. |
| 2262 | `ToneMatchApp._spectrum_is_running` | 실시간 스펙트럼 세션이 종료 이벤트 처리 전까지 활성인지 반환한다. |
| 2267 | `ToneMatchApp._spectrum_plot_x` | 20 Hz~20 kHz 로그 축의 주파수를 캔버스 가로 좌표로 바꾼다. |
| 2276 | `ToneMatchApp._spectrum_plot_y` | -120~0 dBFS 레벨을 스펙트럼 캔버스 세로 좌표로 바꾼다. |
| 2283 | `ToneMatchApp._spectrum_canvas_resized` | 스펙트럼 탭 크기가 바뀌면 축과 마지막 측정 프레임을 다시 그린다. |
| 2293 | `ToneMatchApp._draw_waveform_grid` | 파형 캔버스에 기준 레벨과 시간 방향 보조선을 그린다. |
| 2313 | `ToneMatchApp._draw_spectrum_grid` | 주파수 캔버스에 로그 주파수축과 dBFS 기준선을 그린다. |
| 2347 | `ToneMatchApp._draw_waveform` | 최신 PCM 파형을 현재 캔버스 폭에 맞춰 줄여 그린다. |
| 2370 | `ToneMatchApp._draw_spectrum` | 평활화된 FFT 레벨과 스펙트럼 중심을 로그 주파수축에 그린다. |
| 2413 | `ToneMatchApp._reference_plot_y` | ±18 dB 비교 차이를 캔버스 세로 좌표로 제한해 변환한다. |
| 2420 | `ToneMatchApp._reference_canvas_resized` | 비교 탭 크기가 바뀌면 차이 축과 마지막 유효 곡선을 다시 그린다. |
| 2428 | `ToneMatchApp._draw_reference_grid` | 레퍼런스 차이 캔버스에 로그 주파수축과 ±18 dB 기준선을 그린다. |
| 2452 | `ToneMatchApp._draw_reference_difference` | 현재−기준의 주파수별 정규화 dB 차이를 로그 축에 그린다. |
| 2483 | `ToneMatchApp._format_frequency_range` | 대역 경계를 Hz 또는 kHz가 섞인 짧은 화면 문자열로 바꾼다. |
| 2485 | `ToneMatchApp._format_frequency_range.<local>.compact` | 한 주파수 값을 읽기 쉬운 Hz/kHz 숫자로 축약한다. |
| 2495 | `ToneMatchApp._reference_band_level` | 프로필 밴드의 버전 호환 레벨 키를 유한 실수로 읽는다. |
| 2501 | `ToneMatchApp._populate_reference_rows` | 기준 프로필 또는 최신 비교를 Reference·Current·Δ 여섯 행으로 표시한다. |
| 2537 | `ToneMatchApp._refresh_reference_profile` | 현재 분석 결과의 기준 파일·밴드·상태를 비교 탭에 반영한다. |
| 2569 | `ToneMatchApp._apply_spectrum_frame` | 최신 스펙트럼 프레임의 수치와 두 캔버스를 Tk 메인 스레드에서 갱신한다. |
| 2597 | `ToneMatchApp._clear_spectrum_frame_queue` | 새 세션 전에 남아 있는 이전 스펙트럼 화면 프레임을 버린다. |
| 2605 | `ToneMatchApp._offer_latest_spectrum` | 최신 프레임과 같은 입력 시점의 숫자 진단을 원자적으로 bounded 큐 하나에 남긴다. |
| 2622 | `ToneMatchApp._drain_spectrum_frames` | bounded 큐의 최신 측정치만 꺼내 메인 스레드에서 화면에 반영한다. |
| 2648 | `ToneMatchApp._toggle_spectrum_monitor` | 선택한 장치의 공용 실시간 스펙트럼 또는 EQ 설정용 비교를 토글한다. |
| 2703 | `ToneMatchApp._spectrum_monitor_worker` | 단일 장치의 PCM을 스트리밍 DSP로 처리하고 최신 결과와 상태만 큐에 넣는다. |
| 2716 | `ToneMatchApp._spectrum_monitor_worker.<local>.handle_block` | 첫 PCM에서 엔진을 만들고 임의 길이 블록을 고정 FFT 구간으로 누적한다. |
| 2772 | `ToneMatchApp._spectrum_backend_text` | 실제 선택된 DSP와 대체 사유를 개인 경로 없는 짧은 한 줄로 만든다. |
| 2786 | `ToneMatchApp._spectrum_diagnostics_text` | 마지막 push 시간과 엔진 내부 창·대기 프레임 수를 높이 고정 한 줄로 표시한다. |
| 2807 | `ToneMatchApp._apply_spectrum_backend` | 현재 활성 세션의 DSP 선택 이벤트만 Tk 스레드에서 화면과 진단에 반영한다. |
| 2820 | `ToneMatchApp._finish_spectrum_monitor` | 현재 세션의 종료·오류를 반영하고 잠근 컨트롤을 안전하게 복구한다. |
| 2845 | `ToneMatchApp._update_spectrum_availability` | 다른 작업과 장치 상태를 보고 실시간 스펙트럼 컨트롤을 잠그거나 푼다. |
| 2893 | `ToneMatchApp._change_language` | 선택값과 결과 수치를 보존한 채 전체 화면을 새 언어와 글꼴로 다시 만든다. |
| 2941 | `ToneMatchApp._change_device` | 멀티이펙터 선택을 갱신하고 미구현 장치에서는 분석을 비활성화한다. |
| 2952 | `ToneMatchApp._change_input_method` | 로컬 파일과 PC 재생음 녹음 모드에 맞춰 관련 컨트롤 상태를 바꾼다. |
| 2979 | `ToneMatchApp._refresh_capture_devices` | Windows 오디오 장치를 다시 열거하고 기존 선택이 가능하면 유지한다. |
| 3006 | `ToneMatchApp._capture_device_changed` | 녹음 콤보박스의 표시 라벨을 실제 장치 식별자로 저장한다. |
| 3012 | `ToneMatchApp._toggle_recording` | 현재 상태에 따라 PC 재생음 녹음을 시작하거나 중지 요청을 보낸다. |
| 3055 | `ToneMatchApp._recording_worker` | 오디오 녹음을 백그라운드에서 실행하고 UI 큐에 상태를 전달한다. |
| 3057 | `ToneMatchApp._recording_worker.<local>.progress` | 녹음 경과 시간을 메인 UI가 읽는 이벤트로 바꾼다. |
| 3068 | `ToneMatchApp._refresh_analysis_progress` | 실제 콜백의 전체 단계 진행률과 독립적인 경과 시간을 표시한다. |
| 3076 | `ToneMatchApp._tick_analysis_progress` | 분석·악기 제거 콜백을 기다리는 동안에도 각 경과 시간을 계속 갱신한다. |
| 3087 | `ToneMatchApp._finish_analysis_progress` | 완료·오류·취소 시 마지막 진행률과 소요 시간을 화면에 보존한다. |
| 3092 | `ToneMatchApp._stem_is_running` | 작업자의 종료 이벤트를 UI가 반영할 때까지 새 작업 시작을 막는다. |
| 3097 | `ToneMatchApp._set_stem_status` | 언어 전환 뒤에도 다시 만들 수 있도록 악기 제거 상태 키와 값을 보존한다. |
| 3103 | `ToneMatchApp._localized_stem_names` | 코어가 반환한 안정적인 stem 코드를 현재 언어의 쉼표 목록으로 바꾼다. |
| 3109 | `ToneMatchApp._render_stem_summary` | 마지막 출력 파일과 제거·유지 항목, 처리 장치를 한영 요약으로 표시한다. |
| 3129 | `ToneMatchApp._refresh_stem_localization` | 재구성된 탭의 상태·결과·가속 라벨을 현재 언어에 맞춰 복원한다. |
| 3135 | `ToneMatchApp._refresh_stem_progress` | AI 콜백 진행률과 별개로 악기 제거 작업의 실제 경과 시간을 표시한다. |
| 3145 | `ToneMatchApp._finish_stem_progress` | 완료·실패·취소 시 마지막 악기 제거 경과 시간을 고정한다. |
| 3151 | `ToneMatchApp._default_stem_destination` | 원본 옆에서 기존 파일과 충돌하지 않는 새 WAV 기본 이름을 찾는다. |
| 3165 | `ToneMatchApp._set_stem_source` | 유휴 상태에서 입력을 선택하면 이전 결과를 비우고 새 출력 기본값을 채운다. |
| 3183 | `ToneMatchApp._choose_stem_source` | 악기 제거 전용 로컬 오디오·영상 입력을 파일 선택기로 받는다. |
| 3190 | `ToneMatchApp._use_analysis_source_for_stem` | Copy the analysis tab source and range only on a deliberate click. |
| 3211 | `ToneMatchApp._choose_stem_destination` | 개별 stem이 아닌 최종 혼합 WAV의 새 저장 경로를 선택한다. |
| 3225 | `ToneMatchApp._parse_stem_removal_inputs` | 악기 제거 입력·출력·시간·선택을 검증하고 코어 호출 인자로 바꾼다. |
| 3286 | `ToneMatchApp._start_stem_removal` | 검증된 악기 제거 요청을 UI 밖의 작업 스레드에서 시작한다. |
| 3335 | `ToneMatchApp._cancel_stem_removal` | 현재 AI 조각 경계에서 악기 제거를 멈추도록 취소 신호를 보낸다. |
| 3342 | `ToneMatchApp._stem_removal_worker` | 코어 분리를 실행하고 Tk에서 처리할 진행·결과 이벤트만 큐에 넣는다. |
| 3344 | `ToneMatchApp._stem_removal_worker.<local>.progress` | 코어 진행 콜백을 Tk 메인 스레드용 불변 이벤트로 복사한다. |
| 3373 | `ToneMatchApp._show_stem_result` | 완료된 출력과 처리 요약을 표시하고 모든 공통 컨트롤을 복구한다. |
| 3386 | `ToneMatchApp._show_stem_error` | 악기 제거 실패·취소를 구분해 표시하고 작업 전 컨트롤 상태로 돌아간다. |
| 3397 | `ToneMatchApp._update_stem_availability` | 다른 모든 장시간 작업과 악기 제거 컨트롤을 상호 배타적으로 잠근다. |
| 3415 | `ToneMatchApp._choose_audio` | 파일 선택 창에서 오디오 또는 영상 경로를 받아 입력 상태를 갱신한다. |
| 3423 | `ToneMatchApp._paste_link` | Read the clipboard only on a deliberate click. Do not make a network request. |
| 3440 | `ToneMatchApp._confirm_link_tools` | 도구를 처음 준비할 때만 동의를 구하고 취소 여부를 반환한다. |
| 3449 | `ToneMatchApp._link_tools_root` | 설명 누락 |
| 3452 | `ToneMatchApp._parse_inputs` | 화면 문자열을 분석 요청으로 바꾸고 파일·시간·장치 조건을 검증한다. |
| 3482 | `ToneMatchApp._start_analysis` | 검증된 요청을 별도 스레드에서 시작하고 취소·내보내기 상태를 설정한다. |
| 3550 | `ToneMatchApp._cancel_analysis` | 다운로드 또는 Demucs 내부 처리 구간 경계에서 멈추도록 취소 신호를 보낸다. |
| 3557 | `ToneMatchApp._selected_tone_stems` | 설명 누락 |
| 3562 | `ToneMatchApp._accept_tone_stems` | Transfer one finished bank to the mixer, without changing any removal choices. |
| 3575 | `ToneMatchApp._analysis_worker` | 전체 기타 분석을 실행하고 결과 또는 오류를 메인 UI 큐에 전달한다. |
| 3577 | `ToneMatchApp._analysis_worker.<local>.progress` | 엔진 콜백을 Tk 메인 스레드용 진행 이벤트로 변환한다. |
| 3613 | `ToneMatchApp._drain_events` | 백그라운드 분석·녹음·스펙트럼 제어 이벤트를 Tk 메인 스레드에서 처리한다. |
| 3724 | `ToneMatchApp._recording_completed` | 완료된 임시 녹음을 현재 분석 파일로 연결하고 버튼 상태를 복구한다. |
| 3735 | `ToneMatchApp._recording_failed` | 녹음 실패 메시지와 상세 로그를 남기고 UI를 다시 사용할 수 있게 한다. |
| 3743 | `ToneMatchApp._show_error` | 분석 실패 상태를 복구하고 사용자 메시지와 영구 개발 로그를 남긴다. |
| 3755 | `ToneMatchApp._show_result` | 추천 체인 세 개, 기타 stem 진단과 상태를 현재 언어 화면에 표시한다. |
| 3801 | `ToneMatchApp._render_recipe` | 한 추천 체인의 모델·순서·파라미터·이유를 읽기 쉬운 서식으로 그린다. |
| 3845 | `ToneMatchApp._render_voicing` | 구형 결과에도 시작 시간과 입력 정보를 보완해 코드표 한 곳에 전달한다. |
| 3854 | `ToneMatchApp._format_time` | 초 단위 위치를 긴 곡에서도 읽기 쉬운 분:초 문자열로 바꾼다. |
| 3864 | `ToneMatchApp._change_chord_options` | 선택한 분석 엔진과 표시 기준을 저장하고 준비 안내를 갱신한다. |
| 3870 | `ToneMatchApp._update_analysis_availability` | 장치 지원과 분석·녹음·스펙트럼 상태를 보고 공통 컨트롤을 갱신한다. |
| 3917 | `ToneMatchApp._update_copy_availability` | 현재 탭에 복사할 표시 내용이 있고 작업 중이 아닐 때만 복사 버튼을 켠다. |
| 3930 | `ToneMatchApp._default_export_name` | 입력 파일명을 안전한 기본 내보내기 파일명으로 바꾼다. |
| 3936 | `ToneMatchApp._export_json` | 현재 전체 분석 데이터와 분리 진단을 UTF-8 JSON으로 저장한다. |
| 3948 | `ToneMatchApp._export_html` | 현재 결과를 외부 자원이 없는 한·영 HTML 리포트로 저장하고 선택 시 연다. |
| 3962 | `ToneMatchApp._mark_export` | 내보내기 단계를 순서도에 표시하고 상태와 영구 로그를 갱신한다. |
| 3967 | `ToneMatchApp._export_chart_pdf` | 유효 코드표 사본을 저장하고 명시적 미리보기 요청만 OS 문서 뷰어로 연다. |
| 3986 | `ToneMatchApp._run_chart_pdf_export` | PDF 작업자는 Tk에 접근하지 않고 완료·취소·오류만 전달한다. |
| 3998 | `ToneMatchApp._copy_recipe` | 현재 선택한 결과·진단·개발자 탭의 표시 내용을 클립보드에 복사한다. |
| 4032 | `ToneMatchApp._on_close` | 모든 작업에 중지 신호를 보내고 임시 녹음을 정리한 뒤 창을 닫는다. |
| 4054 | `ToneMatchApp._finish_close_after_stem_cleanup` | 백그라운드 작업이 임시 음원과 장치를 해제할 때까지 기다린다. |
| 4093 | `_write_self_test_audio` | 패키지 자체 진단에 사용할 재현 가능한 기타 유사 스테레오 WAV를 만든다. |
| 4123 | `_self_test_native_dsp` | 실제 DLL 또는 명시적 대체 경로에서 합성 PCM 누적·위상·평활화·초기화를 검증한다. |
| 4218 | `_self_test_voicing` | 동결 EXE의 확장화음·모호성 근거와 단음 거부를 모델 다운로드 없이 확인한다. |
| 4224 | `_self_test_voicing.<local>.analyze_notes` | 작은 합성 신호를 실제 코드 분석기에 전달한다. |
| 4245 | `_self_test_harmony_reference` | 동결 앱의 이론 사전이 확장음·음이름·펜타토닉·다이어토닉 자료를 실제 계산하는지 확인한다. |
| 4263 | `_self_test_chord_chart` | 마디 페이지·변화 보존·미확정·원본 믹스 안전 표시와 확장 운지 모듈을 검사한다. |
| 4287 | `_self_test_feedback` | 개인 피드백 초안과 번들 아이콘을 오프라인으로 점검한다. |
| 4300 | `run_self_test` | 합성 기타로 오프라인 분석·한영 변환·개발자 소스와 런타임을 검사한다. |
| 4381 | `run_update_https_diagnostic` | Run the portable updater's HTTPS probe without constructing a window. |
| 4393 | `main` | 자체 진단 인수를 처리하거나 한·영 데스크톱 GUI 이벤트 루프를 시작한다. |

## `catalog.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| - | 함수 없음 | 상수·카탈로그 데이터 모듈 |

## `debug_info.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 273 | `block_by_id` | 블록 식별자에 해당하는 설명 사전을 반환한다. |
| 281 | `localized_block` | 개발자 블록의 제목·설명·입출력을 선택한 표시 언어로 복사한다. |
| 291 | `block_for_progress` | 0~100 진행률을 현재 처리 중인 블록 식별자로 바꾼다. |
| 301 | `_source_roots` | EXE 번들 및 소스 실행 환경에서 코드 원본 후보 폴더를 만든다. |
| 308 | `source_file_path` | 개발자 뷰어에 표시할 배포 소스 파일의 실제 경로를 찾는다. |
| 320 | `_find_symbol_node` | 점으로 구분된 함수 또는 클래스 메서드 이름의 AST 노드를 찾는다. |
| 341 | `source_for_symbol` | 한 함수의 한글 주석을 포함한 원문과 원본 줄 번호를 반환한다. |
| 360 | `code_for_block` | 선택 블록에 연결된 모든 함수 소스를 구분선과 함께 합친다. |
| 369 | `changelog_as_text` | 구조화된 변경 기록을 앱 화면용 한국어 또는 영어 텍스트로 변환한다. |

## `devices.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 74 | `device_by_id` | 장치 식별자와 일치하는 프로필을 반환한다. |
| 82 | `device_label` | 콤보박스에 표시할 장치명과 지원 상태를 선택 언어로 만든다. |
| 91 | `device_description` | 선택한 장치가 현재 무엇을 지원하는지 설명하는 문장을 반환한다. |
| 98 | `device_id_from_label` | 어느 언어로 표시됐든 콤보박스 라벨을 안정적인 장치 ID로 되돌린다. |
| 107 | `is_supported_device` | 현재 레시피 생성기가 해당 장치를 구현했는지 확인한다. |

## `engine.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 45 | `clamp` | 실수 값을 지정 범위(기본 0~1) 안으로 제한한다. |
| 50 | `pct` | 0~1 값을 반올림한 0~100 정수 백분율로 바꾼다. |
| 55 | `db` | 양의 선형 진폭 비율을 로그 dB 값으로 변환한다. |
| 89 | `bundled_path` | 소스 실행과 PyInstaller 실행 모두에서 번들 리소스 경로를 찾는다. |
| 103 | `ffmpeg_path` | 앱과 함께 배포된 FFmpeg 실행 파일 경로를 반환한다. |
| 108 | `_hidden_process_flags` | Windows에서 FFmpeg 콘솔 창이 잠깐 나타나지 않도록 실행 플래그를 만든다. |
| 113 | `decode_to_pcm_wav` | 선택 구간 또는 최대 20분 전체를 표준 PCM WAV로 디코딩한다. |
| 189 | `decode_segment` | 선택 구간 또는 전체 곡을 22.05 kHz 스테레오 배열로 디코딩한다. |
| 212 | `read_pcm_wav` | 8/16/24/32-bit PCM WAV를 -1~1 범위의 스테레오 float 배열로 읽는다. |
| 243 | `_frames` | 1차원 신호를 겹치는 고정 길이 프레임의 2차원 뷰로 나눈다. |
| 253 | `_frame_rms` | 긴 곡에서도 메모리가 급증하지 않도록 프레임 RMS를 묶음 단위로 계산한다. |
| 263 | `_band_ratio` | 전체 스펙트럼 파워 중 지정 주파수 대역이 차지하는 비율을 구한다. |
| 271 | `_autocorrelation_metrics` | 온셋 엔벨로프 자기상관으로 반복 강도, 딜레이 후보와 BPM을 추정한다. |
| 299 | `extract_features` | PCM에서 포화도·밝기·바디·다이내믹·공간 및 오염 특징을 계산한다. |
| 462 | `_parameter` | 정규화된 파라미터에 보정치를 적용하고 TMP 표시용 백분율로 만든다. |
| 467 | `_amp_parameters` | 앰프 모델별 실제 컨트롤 이름에 맞춘 게인·EQ 시작값을 만든다. |
| 546 | `_drive_parameters` | 드라이브·부스트·퍼즈 모델별 컨트롤 시작값을 계산한다. |
| 581 | `_reverb_parameters` | 리버브 모델 유형에 맞춰 믹스·감쇠·댐핑 등 공간 파라미터를 만든다. |
| 626 | `_parse_mic_position` | 카탈로그의 위치·거리·축 문자열을 검증해 TMP 표시값과 축 값으로 분리한다. |
| 644 | `_cabinet_parameters` | 검증한 TMP 캐비닛 마이크 위치·축과 톤 기반 컷 필터 시작값을 만든다. |
| 658 | `_make_block` | 화면과 내보내기에서 공통으로 쓰는 단일 TMP 블록 사전을 만든다. |
| 675 | `_recipe_from_template` | 한 톤 템플릿을 순서가 지정된 TMP 블록 레시피로 확장한다. |
| 791 | `_template_score` | 측정 특징과 템플릿 목표의 가중 제곱 거리를 0~1 유사도로 바꾼다. |
| 800 | `_confirmed_family` | 설명 누락 |
| 806 | `_recipe_score` | Prefer compatible TMP blocks without replacing measured gain or EQ. |
| 818 | `_adjust_for_mix` | 단독 기타 또는 풀믹스 선택에 따라 오염도와 핵심 특징을 보수적으로 보정한다. |
| 838 | `_application_steps` | 실제 출력 연결에서 포함되는 앰프·캐비닛 블록과 일치하는 적용 순서를 만든다. |
| 859 | `estimate_grid_tempo` | One constant pulse from the original mix. Silence or weak periodicity leaves the grid manual. |
| 888 | `estimate_grid_tempo.<local>.neighborhood` | 설명 누락 |
| 905 | `_analyze_chords` | 이미 디코딩된 원본만 코드 분석에 쓰고 취소·실패를 명시적으로 전달한다. |
| 928 | `_chords_only` | 기타 분리나 톤 추출 없이 원본 음원의 코드만 분석한다. |
| 950 | `analyze_file` | 디코딩·기타 분리·DSP 분석·장치 레시피 조립의 전체 순서를 실행한다. |
| 1049 | `analyze_file.<local>.download` | 설명 누락 |
| 1155 | `save_json` | 분석 결과를 한글이 보존되는 들여쓰기 JSON 파일로 저장한다. |
| 1160 | `relocalize_result` | 이미 계산한 수치는 유지하고 레시피·경고·적용 문구만 새 언어로 다시 만든다. |
| 1230 | `human_feature_rows` | 원시 특징 사전을 GUI와 HTML 표에서 읽기 쉬운 언어별 행으로 변환한다. |

## `i18n.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 27 | `chord_method_choice` | 드롭다운 안에서 분석 방식 옆에 용도를 짧게 표시한다. |
| 548 | `tr` | 문자열 키를 선택 언어로 번역하고 선택적인 자리표시자를 채운다. |
| 559 | `chord_display_labels` | 현재 유효 이벤트의 근음과 코드명을 선택한 우선순위로 표시한다. |
| 580 | `engine_evidence_line` | 구간마다 실제로 사용한 엔진별 후보와 최종 기호의 출처를 설명한다. |
| 595 | `voicing_context_lines` | GUI와 HTML에서 코드의 분석 출처·근거·보조 분석·실패 안내를 일관되게 만든다. |
| 630 | `choice_label` | 안정적인 선택 코드에 대응하는 현재 언어의 콤보박스 라벨을 만든다. |
| 635 | `choice_values` | 한 선택 그룹에 속한 모든 현재 언어 라벨을 정의 순서대로 반환한다. |
| 640 | `choice_code` | 한국어 또는 영어 라벨을 언어 독립적인 선택 코드로 되돌린다. |
| 654 | `language_code` | 언어 콤보박스 라벨을 ``ko`` 또는 ``en`` 코드로 변환한다. |

## `native_dsp.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 42 | `_integer` | 불리언이 아닌 정수 설정과 공통 최소 범위를 검증한다. |
| 53 | `_frequency` | 주파수 설정을 유한한 실수로 변환하고 불리언을 거부한다. |
| 67 | `_configuration` | 공통 설정을 검증하고 실제 선택 가능한 FFT bin이 있는지 확인한다. |
| 86 | `_prepare_block` | PCM을 검증하고 정렬된 연속 배열을 준비하되 native float32는 변환 없이 보존한다. |
| 109 | `_library_candidates` | 현재 모듈 및 동결 번들의 절대 리소스 경로만 DLL 후보로 반환한다. |
| 121 | `_load_library` | 신뢰할 수 있는 절대 경로에서 DLL을 열고 ABI와 모든 함수 서명을 확인한다. |
| 166 | `_double_pointer` | 연속 float64 배열을 C ABI에서 읽고 쓸 수 있는 double 포인터로 바꾼다. |
| 177 | `PythonSpectrumEngine.__init__` | 설정과 bounded 부분 블록 및 평활화 이력을 준비한다. |
| 193 | `PythonSpectrumEngine._require_open` | 닫힌 스트림을 다시 사용하는 호출을 명확한 오류로 거부한다. |
| 199 | `PythonSpectrumEngine.push` | 완전한 FFT 구간을 모두 처리하고 최신 결과 또는 대기 상태를 반환한다. |
| 224 | `PythonSpectrumEngine.stream_stats` | 현재 스트림의 입력·완성 창·부분 창 개수를 독립 딕셔너리로 반환한다. |
| 232 | `PythonSpectrumEngine.reset` | 부분 PCM과 모든 평활화 이력을 함께 비운다. |
| 242 | `PythonSpectrumEngine.close` | 여러 번 호출해도 안전하게 버퍼를 비우고 엔진을 닫는다. |
| 258 | `NativeSpectrumEngine.__init__` | C++ 지원 범위와 ABI를 검증한 뒤 컨텍스트 및 출력 버퍼를 만든다. |
| 299 | `NativeSpectrumEngine._require_open` | 해제된 C++ 컨텍스트로 진입하는 호출을 거부한다. |
| 305 | `NativeSpectrumEngine.push` | PCM을 C++에 전달하고 독립 배열을 가진 최신 완성 프레임을 반환한다. |
| 334 | `NativeSpectrumEngine.stream_stats` | 같은 잠금 안에서 실제 C++ 입력·완성 창·부분 창 카운터를 조회한다. |
| 346 | `NativeSpectrumEngine.reset` | C++의 부분 PCM과 평활화 이력을 하나의 잠금 안에서 초기화한다. |
| 354 | `NativeSpectrumEngine.close` | 진행 중인 push와 경합하지 않도록 C++ 컨텍스트를 한 번만 해제한다. |
| 362 | `NativeSpectrumEngine.__del__` | 초기화 실패나 사용자 미해제 경우에도 가능한 컨텍스트를 정리한다. |
| 371 | `create_spectrum_engine` | 요청한 DSP를 선택하고 자동 모드의 초기화 실패에만 NumPy로 대체한다. |
| 391 | `native_runtime_info` | 개인 경로 없이 네이티브 DLL 사용 가능 여부와 ABI 정보를 보고한다. |

## `recorder.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 35 | `list_capture_devices` | 마이크·오디오 인터페이스와 PC 출력 loopback 장치를 함께 나열한다. |
| 61 | `capture_device_label` | 장치 종류가 드러나는 언어별 콤보박스 라벨을 만든다. |
| 67 | `_normalize_capture_block` | SoundCard 블록을 두 채널 float32 배열로 일정하게 정규화한다. |
| 83 | `monitor_capture_device` | 선택 장치의 짧은 블록을 중지 요청까지 실시간 콜백으로 전달한다. |
| 127 | `record_device_to_wav` | 선택 장치를 중지 요청 또는 제한 시간까지 PCM16 스테레오 WAV로 녹음한다. |

## `reference_compare.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 44 | `_checked_integer` | 불리언을 제외한 정수 설정값과 허용 범위를 검증한다. |
| 56 | `_prepare_pcm` | 실수 mono 또는 frames-by-channels PCM을 유한한 2차원 배열로 준비한다. |
| 81 | `_sample_frames` | 곡 전체에서 최대 프레임 수만큼 균등 표본을 뽑고 활성 프레임만 반환한다. |
| 104 | `_log_grid` | 20 Hz부터 유효 상한까지 고정 개수의 로그 주파수 셀을 만든다. |
| 114 | `_source_edges` | 주파수 중심점 배열을 파워 적분용 셀 경계 배열로 변환한다. |
| 126 | `_integrated_power_at` | 셀 안에서 일정한 파워 밀도를 가정해 임의 경계의 누적 파워를 구한다. |
| 143 | `_rebin_power` | 서로 다른 선형 주파수 격자의 파워를 공통 로그 셀에 보존적으로 투영한다. |
| 154 | `_normalize_power` | 주파수 파워 합을 1로 맞춰 전체 입력 게인의 영향을 제거한다. |
| 173 | `_mask_relative_noise` | 양쪽 FFT에 동일한 peak 대비 80 dB 범위를 적용해 수치잡음을 제외한다. |
| 184 | `_power_to_relative_db` | 총 파워 대비 80 dB 또는 공통 관측 하한으로 양쪽 상대 레벨을 제한한다. |
| 192 | `_band_power` | 로그 셀과 대역 경계의 겹침 비율을 반영해 한 대역의 파워를 합산한다. |
| 200 | `_single_band_rows` | 기준 프로필에 넣을 여섯 고정 대역의 상대 레벨 행을 만든다. |
| 223 | `_comparison_band_rows` | 기준·현재·차이를 포함한 여섯 고정 대역 비교 행을 만든다. |
| 263 | `build_reference_profile` | 오프라인 PCM의 활성 구간에서 레벨 정규화 기준 음색 프로필을 만든다. |
| 304 | `_reference_profile` | 측정값을 기준으로 표시 대역과 dB 배열을 동일하게 구성한다. |
| 322 | `_profile_arrays` | 직렬화된 기준 프로필의 schema와 로그 격자·파워 배열을 엄격히 검증한다. |
| 348 | `restore_reference_profile` | 저장한 기준 측정값을 검증하고 표시용 파생 정보는 다시 계산한다. |
| 362 | `_frame_arrays` | 공개 SpectrumFrame에서 유효한 주파수와 선형 파워 배열을 읽는다. |
| 405 | `compare_live_frame` | 실시간 프레임을 기준 로그 격자에 투영해 주파수별·대역별 상대 차이를 반환한다. |

## `report.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 60 | `_rt` | HTML·텍스트 리포트 전용 문구를 선택 언어로 반환한다. |
| 65 | `recipe_as_text` | 선택한 추천 레시피의 블록·파라미터·이유를 일반 텍스트로 만든다. |
| 87 | `_feature_bar` | 0~1 특징값 하나를 HTML 퍼센트 막대 조각으로 변환한다. |
| 97 | `_reference_link` | 참고 주소는 HTTP(S)일 때만 링크로 만들고 나머지는 안전한 글자로 표시한다. |
| 114 | `_reference_compare_html` | 저장된 참조 프로필의 6대역 값과 라이브 값의 비저장 상태를 안전하게 표시한다. |
| 168 | `save_html` | 외부 자원이 필요 없는 단일 HTML 분석 리포트를 UTF-8로 저장한다. |

## `separator.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 80 | `_hf_model_cache_root` | Hugging Face가 사용하는 기본 Demucs 모델 캐시 경로를 계산한다. |
| 93 | `separator_model_is_cached` | 공식 6-stem 모델 가중치가 사용자 캐시에 있는지 가볍게 확인한다. |
| 99 | `_check_cancelled` | 다운로드·모델 준비·추론의 경계에서 사용자의 취소 요청을 확인한다. |
| 105 | `_download_progress_class` | 터미널 없이 실제 Hugging Face 수신 바이트를 앱 콜백으로 전달하는 tqdm을 만든다. |
| 120 | `_download_progress_class.<local>.DownloadProgress.__init__` | 출력 대상을 메모리로 지정하고 다운로드의 실제 초기 수신량을 기록한다. |
| 129 | `_download_progress_class.<local>.DownloadProgress.display` | 콘솔 그리기를 생략해 진행률 때문에 GUI 실행이 실패하지 않도록 한다. |
| 133 | `_download_progress_class.<local>.DownloadProgress.update` | Hugging Face가 보고한 증가량만 반영하고 취소와 UI 알림을 처리한다. |
| 141 | `_download_progress_class.<local>.DownloadProgress._report` | 알려진 파일 크기로만 백분율을 계산하고 총량이 없으면 바이트만 알린다. |
| 170 | `_load_hf_separator_model` | 공식 모델을 캐시 우선으로 준비하며 캐시 전용 실행에서는 네트워크 재시도를 금지한다. |
| 184 | `_load_hf_separator_model.<local>.download` | 캐시 파일을 먼저 찾고 없을 때만 공식 저장소에서 진행률과 함께 받는다. |
| 226 | `_model_error_key` | 예외 체인을 확인해 모델 준비 실패를 네트워크·캐시·메모리 원인으로 분류한다. |
| 248 | `_SeparationProgress.__init__` | 실행 콜백과 아직 시작하지 않은 조각의 상태를 저장한다. |
| 262 | `_SeparationProgress.begin_chunk` | 현재 모델의 실제 segment와 overlap으로 조각별 추론 블록 수를 계산한다. |
| 278 | `_SeparationProgress.__call__` | 실제로 끝난 추론 블록만 누적하고 블록 시작·종료 시 취소 요청을 처리한다. |
| 294 | `_SeparationProgress._report` | 모델 블록 완료 비율을 오디오 처리 초와 전체 단계 백분율로 알린다. |
| 305 | `_SeparationProgress.finish_chunk` | 콜백이 없는 호환 분리기에서도 실제 조각 완료 후 진행률을 확정한다. |
| 310 | `_normalize_compute_preference` | 사용자가 선택한 연산 장치 값을 검사하고 소문자 표준값으로 바꾼다. |
| 321 | `_torch_cuda_is_available` | PyTorch가 현재 시스템에서 CUDA 추론을 실제로 사용할 수 있는지 안전하게 확인한다. |
| 329 | `resolve_compute_device` | auto·cpu·cuda 설정을 실제 Demucs 실행 장치인 cpu 또는 cuda로 결정한다. |
| 358 | `_cuda_runtime_details` | 개발자 진단에 필요한 CUDA 빌드와 첫 번째 GPU의 메모리·연산 정보를 수집한다. |
| 398 | `separator_runtime_status` | 개발자 진단에 표시할 Demucs·PyTorch·CUDA 런타임 상태를 반환한다. |
| 442 | `_safe_cuda_synchronize` | CUDA 비동기 작업의 정확한 시간 측정을 위해 동기화하되 진단 실패는 무시한다. |
| 452 | `_safe_cuda_reset_peak_memory` | 이번 추론에 사용된 GPU 최대 메모리를 측정할 수 있도록 누적 통계를 초기화한다. |
| 462 | `_safe_cuda_peak_memory` | CUDA 추론 중 최대 할당 메모리를 바이트 단위로 반환하고 조회 실패 시 None을 돌려준다. |
| 472 | `_safe_cuda_empty_cache` | CUDA 실행 뒤 재사용 가능한 캐시를 안전하게 비워 다른 작업의 GPU 메모리를 확보한다. |
| 482 | `_pcm16_chunk` | 16-bit PCM 바이트를 Demucs가 받는 채널 우선 float32 배열로 바꾼다. |
| 495 | `_stereo_to_pcm16` | 검증된 스테레오 배열을 인터리브 PCM과 레벨 통계로 변환한다. |
| 505 | `_normalize_stem_names` | 요청 stem 목록을 모델의 고정 순서로 정규화하고 알 수 없는 이름을 거부한다. |
| 526 | `_tensor_to_stereo_array` | Demucs 채널 우선 텐서를 수명이 독립적인 stereo float32 배열로 변환한다. |
| 551 | `separate_stem_chunks` | 6-stem 모델을 한 번 실행하고 선택한 stem을 파일 없이 조각별 콜백에 전달한다. 콜백에 전달되는 배열은 ``(2, frames)`` 형태의 float32이며 다음 콜백 전에도 유효하다. 이 API는 stem 파일을 만들지 않으므로 호출자가 합성·통계 등 필요한 결과만 스트리밍으로 처리할 수 있다. ``local_files_only``가 참이면 모델 캐시가 불완전해도 다운로드를 시도하지 않는다. |
| 597 | `separate_stem_chunks.<local>.ProgressSeparator._load_model` | safetensors 모델을 주입하고 Demucs 입출력 형식을 초기화한다. |
| 739 | `separate_guitar_wav` | 선택한 CPU·CUDA 장치로 44.1 kHz PCM에서 guitar stem WAV만 분리해 기록한다. |
| 775 | `separate_guitar_wav.<local>.ProgressSeparator._load_model` | 검증된 safetensors 모델을 주입하고 Demucs API의 입력 형식을 초기화한다. |
| 923 | `separation_info_dict` | 불변 진단 객체를 JSON 저장에 알맞은 일반 사전으로 바꾼다. |

## `spectrum.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 27 | `_validate_integer` | 불리언을 제외한 정수 설정값인지 확인하고 최소 범위를 적용한다. |
| 38 | `_validate_frequency` | 주파수 설정을 유한한 실수로 변환한다. |
| 52 | `_prepare_pcm` | 정규화 PCM과 왼쪽 0으로 채운 마지막 FFT 프레임을 함께 반환한다. |
| 82 | `_power_to_dbfs` | 선형 파워를 유한한 dBFS 값으로 바꾸고 표시 하한을 적용한다. |
| 94 | `_dbfs_to_power` | 표시 하한의 무음을 0으로 유지하며 dBFS를 선형 파워로 되돌린다. |
| 101 | `_spectral_centroid` | 주파수별 선형 파워의 무게중심을 계산하고 무음이면 0을 반환한다. |
| 110 | `analyze_spectrum_frame` | 정규화 PCM 한 구간에서 파형, 채널 파워 스펙트럼과 dBFS 통계를 계산한다. |
| 176 | `SpectrumSmoother.__init__` | 유지할 프레임 수를 검증하고 비어 있는 평활화 이력을 준비한다. |
| 182 | `SpectrumSmoother.reset` | 장치나 주파수 격자가 바뀔 때 이전 평활화 이력을 모두 지운다. |
| 188 | `SpectrumSmoother._validate_frame` | 평활화할 프레임의 배열 크기와 모든 통계값이 유효한지 확인한다. |
| 213 | `SpectrumSmoother._copy_frame` | 호출자가 나중에 배열을 바꿔도 이력이 흔들리지 않도록 프레임을 복사한다. |
| 225 | `SpectrumSmoother.push` | 새 프레임을 이력에 넣고 최신 파형과 롤링 스펙트럼을 결합해 반환한다. |

## `stem_removal.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 48 | `_message` | 선택 언어 문장을 우선하고 오류 로그를 위해 다른 언어도 함께 보존한다. |
| 53 | `_report` | 진행 콜백에 유효한 0~100 범위 값만 전달한다. |
| 59 | `_check_cancelled` | 단계 경계에서 취소 요청을 동일한 공개 예외로 변환한다. |
| 65 | `_normalize_removed_stems` | 제거할 stem 이름을 고정 순서로 정규화하고 빈 값·전체 제거를 거부한다. |
| 89 | `_normalized_paths` | 입출력 경로를 검증하고 기존 파일 또는 원본 덮어쓰기를 차단한다. |
| 133 | `_segment_request` | 시작·끝 값을 유한한 초 단위로 검사하고 최대 20분 구간을 계산한다. |
| 159 | `_ffmpeg_path` | 소스·PyInstaller 실행에서 앱에 포함된 FFmpeg만 찾아 반환한다. |
| 173 | `_stop_process` | 취소·시간 초과 시 FFmpeg 자식 프로세스를 끝까지 회수한다. |
| 189 | `_decode_input` | 로컬 FFmpeg를 폴링해 선택 구간을 취소 가능한 stereo PCM16으로 변환한다. |
| 298 | `_write_pcm16_output` | 임시 float32 합산 결과를 취소 가능한 PCM16 stereo WAV로 변환한다. |
| 344 | `_commit_new_output` | 같은 폴더의 완성 파일을 기존 이름을 덮어쓰지 않는 원자적 연산으로 확정한다. |
| 371 | `remove_stems_from_file` | 입력의 선택 stem을 제외한 나머지를 새 PCM16 stereo WAV로 안전하게 저장한다. 출력 경로에 파일이 이미 있으면 덮어쓰지 않고 실패한다. 성공 직전까지는 같은 폴더의 ``.partial.wav``만 사용하며 취소·오류 시 이를 제거한다. require_cached_model 진단 모드는 모델 파일의 네트워크 다운로드를 허용하지 않는다. |

## `stem_diagnostics.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 21 | `_digest` | 원본 보존 비교용 해시를 메모리에서 계산하고 보고서에는 저장하지 않는다. |
| 27 | `_inspect_wav` | WAV 전체의 프레임 수·형식·최대 레벨을 제한된 메모리로 검증한다. |
| 49 | `run_stem_self_test` | 캐시된 CPU 모델로 기타·피아노 제거 또는 취소를 실행하고 경로 없는 JSON을 쓴다. seconds=0은 최대 20분의 전체 입력이다. 기존 JSON은 덮어쓰지 않으며 임시 WAV는 성공·오류·취소 모두 정리한다. 청감 품질이나 GUI 검증을 대신하지 않는다. |
| 90 | `run_stem_self_test.<local>.write_report` | 명시적으로 새로 만든 진단 파일에 숫자 중심 상태만 갱신한다. |
| 98 | `run_stem_self_test.<local>.progress` | 경로나 다운로드 메시지를 기록하지 않고 실제 진행값과 취소 조건을 수집한다. |
| 162 | `stem_self_test_cli` | 명시적인 진단 인수만 처리하고 잘못된 인수에서는 GUI를 열지 않는다. |

## `voicing.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 152 | `_next_power_of_two` | FFT 효율을 위해 입력 이상인 가장 작은 2의 거듭제곱을 구한다. |
| 158 | `_guitar_midi_frequencies` | 기타 기본음과 주요 배음을 포괄하는 MIDI 번호와 주파수를 만든다. |
| 166 | `_analysis_window` | 같은 길이의 보이싱 창이 반복될 때 재사용할 Hann 창을 만든다. |
| 171 | `_local_spectral_peak` | 목표 주파수 부근 세 FFT bin 중 가장 큰 크기를 반환한다. |
| 179 | `_spectral_peaks` | 여러 목표 주파수 주변의 세 FFT bin 최댓값을 네이티브 NumPy 연산으로 함께 구한다. |
| 193 | `_independent_pitch_peaks` | 국소 잡음보다 뚜렷한 기본음만 남기고 낮은 음의 정수배 배음 중복을 억제한다. |
| 245 | `_fft_fundamentals` | Resolve independent pitches without cancelling opposite-phase stereo channels. |
| 257 | `_window_pitch_profile` | Combine sustained FFT peaks with pitches repeatedly resolved within the same window. |
| 281 | `_score_chord` | 구성음 보상과 비구성음 벌점을 조합해 한 코드 템플릿 점수를 만든다. |
| 303 | `_template_groups` | Same-sized templates share array operations, not new scoring rules. |
| 317 | `_template_scores` | Vectorized equivalent of _score_chord, including tone and power gates. |
| 335 | `_infer_bass_pc` | 충분히 강한 가장 낮은 기타 음을 찾아 베이스 pitch class로 사용한다. |
| 344 | `_voicing_profile` | 활성 음들의 pitch class, 평균 음역과 음 간격 폭을 보수적으로 분류한다. |
| 365 | `_barre_shape` | 검출값과 별개로 연주해 볼 수 있는 E형 또는 A형 바레 후보를 만든다. |
| 395 | `candidate_guitar_shapes` | 코드 이름을 실제로 시험할 수 있는 최대 두 개의 일반 운지 후보로 바꾼다. |
| 413 | `_classify_window` | 한 분석창을 코드, 베이스/역위, 음역, 간격과 신뢰도로 분류한다. |
| 518 | `_unknown_window` | Abstain from a chord claim while retaining bounded local observations. |
| 542 | `_smooth_labels` | 각 창의 직접 근거와 인접 창의 반복 근거가 있는 후보만 시간 경로에 사용한다. |
| 615 | `_merge_events` | 연속해서 같은 코드로 분류된 시간창을 하나의 타임라인 이벤트로 합친다. |
| 622 | `_merge_events.<local>.identity` | 설명 누락 |
| 703 | `_limit_timeline_events` | 표시 상한을 넘는 약한 후보는 미확정으로 합치되 전체 시간대와 무음 간격을 보존한다. |
| 708 | `_limit_timeline_events.<local>.retained_timeline` | 선택하지 않은 후보와 기존 미확정 구간을 연속 미확정 구간으로 모은다. |
| 740 | `analyze_voicings` | guitar stem 전체에서 시간대별 코드와 보이싱 프로필을 결정론적으로 추정한다. |
| 847 | `voicing_analysis_dict` | 불변 보이싱 분석 객체와 이벤트를 JSON 직렬화 가능한 사전으로 바꾼다. |
| 852 | `pitch_class_names` | pitch class 정수 모음을 사람이 읽는 음이름 문자열로 바꾼다. |
| 857 | `without_bass_note` | 끝에 붙은 역위 베이스 음이름만 제거하고 6/9 같은 코드 유형 표기는 보존한다. |

## `harmony_reference.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 162 | `_localized` | 언어 코드에 맞는 한국어 또는 영어 참고표 문구를 선택한다. |
| 167 | `_root_index` | 잘못된 근음이 다른 음으로 조용히 바뀌지 않도록 0부터 11만 허용한다. |
| 174 | `_degree_parts` | 임시표가 붙은 도수 표기를 음정 번호와 반음 변화량으로 나눈다. |
| 183 | `_degree_interval` | 도수를 근음 기준 반음 간격으로 바꾸되 9·11·13의 옥타브를 유지한다. |
| 190 | `_spelled_note` | 도수의 음이름 글자를 유지하여 E♯·C♭·겹내림표까지 올바르게 표기한다. |
| 200 | `_reference_limits` | 이론 참고표와 오디오 검출·실제 운지의 차이를 분명하게 알린다. |
| 218 | `chord_options` | 오디오 엔진과 동일한 코드 유형 목록을 표시 언어에 맞춰 반환한다. |
| 223 | `scale_options` | 코드 유형과 별개인 음계·모드 참고 목록을 반환한다. |
| 228 | `diatonic_options` | 다이어토닉 화음을 쌓을 수 있는 장음계와 자연단음계 선택지를 반환한다. |
| 233 | `_chord_reference` | 주어진 철자의 근음에서 엔진과 같은 구성음을 가진 이론 코드 자료를 만든다. |
| 256 | `get_chord_reference` | 12개 근음 중 선택한 코드의 기호·도수·음이름·건반 간격을 반환한다. |
| 262 | `get_scale_reference` | 스케일의 이론적 음렬을 반환하며 음원의 조성이나 코드로 판정하지 않는다. |
| 289 | `get_diatonic_reference` | 장음계 또는 자연단음계의 각 도수에 쌓은 3화음과 7화음을 반환한다. |

## `chord_chart.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 39 | `uncertainty_description` | 자동 미확정 구간의 이유만 설명하며 수동 수정과 확정 코드에는 붙이지 않는다. |
| 53 | `_finite_number` | 유한한 실수만 허용하고 잘못된 표시 설정을 명확한 오류로 알린다. |
| 66 | `_integer_setting` | 정수 설정의 범위를 검사해 과도한 마디 또는 페이지 할당을 방지한다. |
| 74 | `_grid_coordinate` | 부동소수점 오차로 정확한 마디 경계에 빈 마디가 생기지 않게 한다. |
| 81 | `initial_chart_settings` | 분석 결과의 기존 BPM을 표시 초깃값으로 쓰되 검출된 박자로 단정하지 않는다. |
| 112 | `_normalise_events` | 원래 이벤트 번호와 근거를 유지하며 표시용 시간 구간을 검증한다. |
| 149 | `_unknown_gap` | 미관측 공백을 코드 추정으로 채우지 않고 명시적인 미상 구간으로 만든다. |
| 159 | `build_chord_chart` | 원래 코드 시점을 양자화하지 않고 4마디 행과 16마디 페이지로 분할한다. |

## `chart_reading.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 10 | `chart_columns` | Keep familiar four-beat groupings where text fits. Allow two or one bar on narrow panes. |
| 16 | `symbol_size` | Wrap at the minimum size instead of shrinking a long extension indefinitely. |
| 26 | `_pc` | 설명 누락 |
| 30 | `playing_shift` | A shape sounds at shape + tuning + capo, so reverse both for display. |
| 37 | `shape_label` | Keep all quality suffixes, alterations, numeric slashes and unknowns as written. |
| 51 | `playing_labels` | 설명 누락 |
| 61 | `roman_degree` | Use only the user's selected concert tonic. Do not guess a key from one chord. |
| 74 | `beat_cells` | Index every change, including collisions. A blank cell continues the preceding label. |
| 84 | `primary` | 설명 누락 |
| 97 | `Cue.caption` | 설명 누락 |
| 108 | `ChartReader.__init__` | 설명 누락 |
| 121 | `ChartReader.at` | 설명 누락 |
| 134 | `chart_text` | Copy all measures, retaining beat slots, playing pitch and concert pitch. |
| 150 | `draw_beat_grid` | One continuous row per measure. Keep exact seek targets for changes within a beat. |

## `help_ui.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 118 | `_pick_images` | 현재 배율에 맞는 일반·강조 피크를 확대 없이 한 번만 읽는다. |
| 136 | `configure_help_style` | 피크 이미지를 공유하고 리소스가 손상된 경우에도 도움말을 열 수 있게 한다. |
| 151 | `help_button` | 설명 누락 |
| 158 | `help_button.<local>.activate` | 설명 누락 |
| 166 | `show_help` | One dismissible, nonblocking explanation per owning window. Never take a modal grab. |
| 185 | `show_help.<local>.close` | 설명 누락 |

## `tests/test_chart_reading.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 10 | `event` | 설명 누락 |
| 15 | `ReadingTests.test_measurement_preserves_readable_type_even_when_columns_collapse` | 설명 누락 |
| 23 | `ReadingTests.test_held_chord_gap_page_boundary_and_end` | 설명 누락 |
| 37 | `ReadingTests.test_priority_and_manual_edits_do_not_hide_slash_bass` | 설명 누락 |
| 47 | `ReadingTests.test_pickup_and_fractional_beat` | 설명 누락 |
| 56 | `HelpTests.test_pick_icons_select_exact_pixels_and_reuse_both_states` | 설명 누락 |
| 73 | `HelpTests.test_pick_resource_failure_keeps_help_action` | 설명 누락 |
| 80 | `HelpTests.test_every_button_works_in_each_language` | 설명 누락 |
| 102 | `ChartInteractionTests.setUp` | 설명 누락 |
| 122 | `ChartInteractionTests.test_beat_advances_during_a_held_chord_and_rewinds` | 설명 누락 |
| 142 | `ChartInteractionTests.test_second_change_seeks_and_opens_editor` | 설명 누락 |
| 150 | `ChartInteractionTests.test_edit_follows_selected_change_even_after_playback_and_redraw` | 설명 누락 |
| 165 | `ChartInteractionTests.test_clicking_a_gap_never_edits_its_neighbour` | 설명 누락 |
| 176 | `ChartInteractionTests.test_seek_and_follow_across_pages_without_repainting_each_tick` | 설명 누락 |
| 193 | `ChartInteractionTests.test_small_and_wide_panes_keep_all_chords_without_a_tk_root` | 설명 누락 |
| 195 | `ChartInteractionTests.test_small_and_wide_panes_keep_all_chords_without_a_tk_root.<local>.fake_font` | 설명 누락 |
| 208 | `ChartInteractionTests.test_pdf_shows_all_four_changes_and_marks_dense_overflow` | 설명 누락 |
| 223 | `ChartInteractionTests.test_help_closes_without_grabbing_or_invoking_owner` | 설명 누락 |

## `guitar_shapes.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 21 | `_finger_count` | 낮은 음·개방현·뮤트현을 넘지 않는 바레를 허용해 손가락 수를 근사한다. |
| 35 | `_shape_rank` | 근음 베이스·낮은 위치·적은 손가락·적은 내부 뮤트 순으로 후보를 정렬한다. |
| 48 | `_search_shapes` | 프렛별 가지치기 탐색 결과를 불변 튜플로 캐시해 반복 분석 비용을 줄인다. |
| 91 | `candidate_shapes` | 모든 화음 구성음을 포함하는 운지 후보를 최대 두 개의 독립된 사전으로 돌려준다. |

## `tests/test_chord_chart.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 19 | `_event` | 표시 검증에 필요한 최소 분석 이벤트를 만든다. |
| 25 | `_bars` | 모든 페이지의 마디를 순서대로 모아 테스트 가독성을 높인다. |
| 33 | `ChordChartTests.test_sixteen_bar_pages_have_four_bar_rows` | 16마디 페이지와 4마디 행을 만들고 마지막 부분 페이지도 유지한다. |
| 44 | `ChordChartTests.test_changes_gaps_continuations_and_absolute_times_are_preserved` | 한 마디 안의 코드 변경·미상 공백·다음 마디 지속을 모두 보존한다. |
| 64 | `ChordChartTests.test_pickup_and_multiple_preroll_bars_are_not_dropped` | 첫 강박 이전 구간을 0 또는 음수 마디로 표시해 못갖춘마디를 보존한다. |
| 76 | `ChordChartTests.test_first_downbeat_before_segment_keeps_bar_number` | 첫 강박이 분석 구간 앞에 있으면 해당 원래 마디 번호를 유지한다. |
| 83 | `ChordChartTests.test_exact_boundaries_do_not_make_empty_bars_or_segments` | 마디 끝에 맞는 코드가 다음 마디에 길이 0인 구간으로 중복되지 않는다. |
| 95 | `ChordChartTests.test_more_than_ninety_six_events_and_truncation_notice_survive` | 기존 96개 한도를 넘는 이벤트와 이전 분석의 축약 경고를 그대로 유지한다. |
| 105 | `ChordChartTests.test_original_mix_keeps_slash_bass_without_guitar_shapes` | 원본 믹스도 분수코드는 보존하고 기타 운지는 표시하지 않는다. |
| 117 | `ChordChartTests.test_legacy_shapes_are_hidden_without_mutating_analysis` | 구형 기타 분석도 운지는 숨기고 원본 자료는 보존한다. |
| 125 | `ChordChartTests.test_missing_events_show_unknown_and_empty_results_stay_empty` | 분석 이벤트가 없을 때만 전체 길이만큼 미상 구간을 표시한다. |
| 135 | `ChordChartTests.test_short_duration_is_extended_instead_of_dropping_events` | 이벤트보다 짧은 오래된 길이 값 때문에 후반 코드가 사라지지 않게 한다. |
| 142 | `ChordChartTests.test_overlaps_and_unsorted_input_preserve_original_event_indexes` | 겹치거나 정렬되지 않은 입력을 버리지 않고 원래 인덱스와 경고를 유지한다. |
| 150 | `ChordChartTests.test_configuration_ranges_and_finite_values_are_validated` | 잘못된 수치와 과도한 할당 요청을 명확한 오류로 거절한다. |
| 164 | `ChordChartTests.test_meter_and_partial_final_bar_are_supported` | 지원 박자의 마디 길이를 사용하고 끝의 불완전 마디도 표시한다. |
| 171 | `ChordChartTests.test_every_event_duration_survives_many_grid_settings` | 다양한 템포·박자·시작 위치로 나눈 모든 조각의 길이가 원래 이벤트와 같다. |
| 187 | `ChordChartTests.test_initial_settings_use_existing_hint_and_safe_fallback` | 기존 BPM 초깃값과 구간 길이를 읽되 잘못된 값은 안전한 기본값으로 바꾼다. |

## `tests/test_chord_chart_ui.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 26 | `chart_result` | 실제 음원을 포함하지 않는 긴 합성 코드열과 완전한 화면용 결과를 만든다. |
| 49 | `hidden_chart_application` | 창 표시·장치 접근·예약 작업을 막고 실제 최소 창 크기와 DPI를 적용한다. |
| 74 | `chart_text` | 실제 캔버스 텍스트를 태그별로 읽어 표시된 코드와 출처를 검사한다. |
| 80 | `widget_offset` | 숨긴 Canvas의 미생성 네이티브 창 좌표 대신 실제 부모 배치 좌표를 누적한다. |
| 93 | `ChordChartUiTests.test_frozen_self_test_checks_chart_and_shape_semantics` | 배포 자체 진단은 페이지·미확정·믹스 안전 표시·이론 운지를 실제 계산한다. |
| 102 | `ChordChartUiTests.test_pages_preserve_all_changes_unknowns_and_details` | 인쇄 묶음 경계를 넘어 끝까지 코드만 이어진다. |
| 120 | `ChordChartUiTests.test_original_mix_hides_shapes_but_preserves_slash_and_six_nine` | 믹스의 운지는 숨기되 분수코드·6/9 기호와 입력 자료는 유지한다. |
| 138 | `ChordChartUiTests.test_manual_settings_reject_invalid_input_without_changing_chart` | 잘못된 격자는 이전 설정으로 돌리고 유효한 보정은 재분석 없이 JSON에 저장한다. |
| 166 | `ChordChartUiTests.test_language_rebuild_preserves_chart_page_settings_and_selected_view` | 언어 변경 뒤 두 번째 페이지·보정 격자·근거 탭 선택을 모두 보존한다. |
| 186 | `ChordChartUiTests.test_saved_settings_are_normalized_or_fall_back_safely` | 문자열 숫자 설정을 정규화하고 손상된 저장 설정은 초기값으로 복구한다. |
| 198 | `ChordChartUiTests.test_theoretical_chord_diagram_is_separate` | 기본 코드표에는 운지를 표시하지 않는다. |
| 205 | `ChordChartUiTests.test_all_result_tabs_keep_header_and_scrollbar_geometry` | 실제 창 검증이 허용된 세션에서 탭 전환과 스크롤바 위치를 확인한다. |
| 222 | `ChordChartUiTests.test_dense_chart_fits_window_and_items_do_not_overlap_at_high_dpi` | 최소·중간 창의 120·150% 배율에서 긴 코드명·박·운지를 겹침 없이 스크롤한다. |

## `tests/test_guitar_shapes.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 22 | `GuitarShapeTests.test_all_chord_roots_have_only_complete_playable_candidates` | 41종·12근음에서 반환한 모든 후보가 제한과 정확한 구성음 집합을 지킨다. |
| 58 | `GuitarShapeTests.test_extended_chords_and_common_chords_have_candidates` | 기존 여섯 계열 밖의 서스·식스·나인·변화 화음에서도 운지 후보를 찾는다. |
| 66 | `GuitarShapeTests.test_voicing_wrapper_preserves_complete_tones_for_all_templates` | 실제 분석기 래퍼의 기존 E·A형과 신규 탐색 모두 41종·12근음의 구성음을 보존한다. |
| 82 | `GuitarShapeTests.test_seven_tone_thirteenths_never_silently_omit_notes` | 일곱 구성음을 여섯 현에 억지로 넣거나 생략한 완전 운지로 표시하지 않는다. |
| 88 | `GuitarShapeTests.test_bars_do_not_cover_open_or_muted_or_lower_fretted_strings` | 바레 근사는 개방·뮤트·더 낮은 프렛을 넘겨 손가락 수를 부당하게 줄이지 않는다. |
| 96 | `GuitarShapeTests.test_results_are_deterministic_and_cache_cannot_be_mutated` | 반환 사전·리스트를 수정해도 캐시된 다음 결과는 변하지 않는다. |
| 105 | `GuitarShapeTests.test_repeated_requests_use_bounded_cache` | 반복된 화음 분석은 512개 이하 불변 결과 캐시를 재사용한다. |
| 115 | `GuitarShapeTests.test_pruned_search_matches_independent_unpruned_enumeration` | 감7의 모든 0~15프렛 조합을 별도로 열거해 DFS 가지치기가 최선 후보를 놓치지 않는다. |
| 133 | `GuitarShapeTests.test_unknown_empty_and_invalid_inputs_are_not_fabricated` | 미상·빈 구성음에는 후보가 없고 유효하지 않은 근음·간격은 명시적으로 거절한다. |

## `tests/test_harmony_reference.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 39 | `_note_pitch_class` | 테스트에서 음이름을 독립적으로 해석해 건반 음고 번호로 바꾼다. |
| 48 | `HarmonyReferenceTests.test_catalog_covers_every_engine_chord_and_twelve_roots` | 41개 코드의 이름·도수 정의와 12개 근음이 엔진 목록에서 빠지지 않아야 한다. |
| 58 | `HarmonyReferenceTests.test_all_492_chord_definitions_match_engine_and_keyboard` | 모든 근음의 코드 도수가 엔진 구성음과 음이름 및 상위 옥타브에 일치해야 한다. |
| 76 | `HarmonyReferenceTests.test_extended_degrees_stay_in_the_upper_octave` | 9·11·13 코드의 참고 건반이 2·4·6도의 낮은 옥타브로 접히지 않아야 한다. |
| 90 | `HarmonyReferenceTests.test_chord_spelling_preserves_altered_degree_identity` | 감7·증5·증9·감13처럼 같은 건반이라도 다른 도수인 음은 알맞게 표기한다. |
| 104 | `HarmonyReferenceTests.test_twelve_scales_are_separate_from_chord_catalog` | 펜타토닉과 모드가 코드 유형에 잘못 등록되지 않고 음계 참고에만 있어야 한다. |
| 114 | `HarmonyReferenceTests.test_all_144_scales_have_exact_intervals_and_spelling` | 12개 근음의 12개 음계가 정의된 반음 간격을 유지하고 중복 근음을 넣지 않아야 한다. |
| 130 | `HarmonyReferenceTests.test_sharp_major_and_flat_minor_keep_each_scale_letter` | C♯ 장음계의 E♯·B♯와 E♭ 자연단음계의 C♭을 이론에 맞게 보존한다. |
| 137 | `HarmonyReferenceTests.test_c_major_diatonic_chords_and_roman_numerals` | C 장음계의 7개 3화음과 7화음 및 로마숫자가 정확해야 한다. |
| 147 | `HarmonyReferenceTests.test_a_natural_minor_diatonic_does_not_raise_leading_note` | A 자연단음계의 v는 Em이며 화성단음계의 E 장3화음으로 바뀌지 않아야 한다. |
| 156 | `HarmonyReferenceTests.test_diatonic_chords_use_only_scale_notes_in_all_keys` | 모든 조의 다이어토닉 3·7화음이 해당 음계의 격음쌓기 및 철자와 같아야 한다. |
| 177 | `HarmonyReferenceTests.test_diatonic_preserves_theoretical_root_spelling` | 다이어토닉 근음도 B♯·C♭처럼 음계 문맥의 철자를 유지해야 한다. |
| 186 | `HarmonyReferenceTests.test_options_and_results_are_independent_mutable_copies` | UI에서 반환값을 편집해도 이후 참고표나 공통 정의가 바뀌지 않아야 한다. |
| 205 | `HarmonyReferenceTests.test_reference_explanations_are_localized_and_not_detection_claims` | 한국어·영어 설명이 참고표와 검출 결과를 구분하고 상행 단음계를 명시해야 한다. |
| 218 | `HarmonyReferenceTests.test_invalid_roots_and_unknown_types_are_rejected` | 잘못된 근음·유형은 다른 음으로 조용히 대체하지 않고 오류로 처리해야 한다. |

## `tests/test_harmony_reference_ui.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 24 | `hidden_harmony_application` | 장치 접근·창 표시·예약 작업 없이 960×600 앱의 사전 탭을 준비한다. |
| 46 | `choose_category` | 사용자 콤보 선택과 동일한 경로로 사전 분류를 전환한다. |
| 52 | `choose_type` | 화음 또는 음계의 영속 키에 해당하는 표시 항목을 선택한다. |
| 59 | `active_keyboard_keys` | 건반 캔버스에서 실제 색칠된 음정 위치를 읽어 이론 자료와 비교한다. |
| 73 | `HarmonyReferenceUiTests.test_frozen_reference_self_test_computes_intervals_spelling_and_harmony` | EXE 자체 진단이 소스 존재 확인을 넘어 사전 계산과 종류 수를 검증해야 한다. |
| 87 | `HarmonyReferenceUiTests.test_guide_is_available_without_audio_and_does_not_start_analysis` | 파일이 없어도 사전이 열리며 선택 변경은 음원 분석이나 장치 캡처를 시작하지 않는다. |
| 104 | `HarmonyReferenceUiTests.test_every_root_chord_and_scale_draws_exact_theoretical_intervals` | 12개 기준음과 모든 코드·스케일의 색칠 음수가 구성음과 같고 상위 확장음도 보존된다. |
| 129 | `HarmonyReferenceUiTests.test_diatonic_rows_select_triad_or_seventh_and_preserve_spelling` | 장조·자연단조의 일곱 행과 7화음 전환 및 이명동음 철자를 실제 위젯에서 검사한다. |
| 153 | `HarmonyReferenceUiTests.test_language_rebuild_preserves_root_category_choices_and_selected_row` | 한영 전환 뒤에도 사전 탭·기준음·종류·도수·7화음 선택이 그대로 유지된다. |
| 181 | `HarmonyReferenceUiTests.test_small_window_keyboard_controls_and_table_fit_with_vertical_scroll` | 최소 창에서 한영 컨트롤·건반·표가 가로로 넘치지 않고 긴 설명은 스크롤 가능하다. |

## `tests/test_developer_mode.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 29 | `cancel_test_callbacks` | 테스트가 만든 Tcl 인터프리터의 예약 작업을 창보다 먼저 제거한다. |
| 38 | `DeveloperModeTests.test_test_root_cleanup_cancels_pending_callbacks` | 테스트용 창을 직접 닫기 전에 남은 예약 콜백까지 회수한다. |
| 47 | `DeveloperModeTests.test_version_and_latest_changelog_match` | 앱 버전은 두 자리 패치 규칙이며 최신 변경 기록과 같아야 한다. |
| 53 | `DeveloperModeTests.test_pipeline_order_and_source_links_are_complete` | 블록 번호가 연속이고 각 클릭 대상에서 실제 코드가 추출되는지 검사한다. |
| 64 | `DeveloperModeTests.test_every_function_has_korean_docstring` | 배포 소스의 모든 함수가 개발자에게 보이는 한글 설명을 갖는지 검사한다. |
| 130 | `DeveloperModeTests.test_progress_maps_to_sequence_blocks` | 대표 진행률이 입력부터 결과까지 순서대로 해당 블록을 가리키는지 확인한다. |
| 136 | `DeveloperModeTests.test_windowed_import_repairs_missing_standard_streams` | 콘솔 없는 실행 환경도 출력 가능한 스트림을 만들고 기존 스트림은 유지해야 한다. |
| 162 | `DeveloperModeTests.test_analysis_progress_accepts_floats_without_regressing` | 실수 진행률은 표시되며 지연·잘못된 콜백에도 뒤로 가거나 범위를 벗어나지 않아야 한다. |
| 196 | `DeveloperModeTests.test_analysis_timer_refreshes_and_stops_on_error_or_cancellation` | 콜백이 없어도 경과 시간만 갱신하고 오류·취소 이후에는 마지막 값이 유지돼야 한다. |
| 237 | `DeveloperModeTests.test_analysis_completion_preserves_final_elapsed_time` | 완료 이벤트는 전체 진행률을 100%로 만들고 결과 화면에서도 소요 시간을 보존해야 한다. |
| 274 | `DeveloperModeTests.test_analysis_progress_footer_stays_visible_when_options_scroll` | 최소 크기의 한·영 화면에서 긴 상태와 진행률이 입력 스크롤 밖에 고정돼야 한다. |
| 345 | `DeveloperModeTests.test_initial_window_and_minimum_fit_the_usable_work_area` | 작업 표시줄과 제목 표시줄 여유를 뺀 화면보다 초기·최소 창이 커지면 안 된다. |
| 364 | `DeveloperModeTests.test_small_scaled_layout_does_not_grow_after_result_or_long_status` | 작은 고배율 화면에서도 긴 결과·오류가 입력 영역과 고정 진행 영역을 밀어내지 않아야 한다. |
| 429 | `DeveloperModeTests.test_input_scroll_clamps_after_content_becomes_shorter` | 입력 카드 내용이 줄면 예전 맨 아래 위치나 빈 스크롤 여백이 남지 않아야 한다. |
| 458 | `DeveloperModeTests.test_user_reports_replace_developer_mode` | 개발자 탭의 모든 블록이 화면 안에 들어오고 코드 내용이 표시되는지 확인한다. |
| 474 | `DeveloperModeTests.test_live_spectrum_tab_renders_latest_frame_without_hardware` | 실제 장치 없이 합성 FFT 프레임이 탭 수치와 두 캔버스에 표시돼야 한다. |
| 504 | `DeveloperModeTests.test_reference_compare_tab_renders_six_bands_without_hardware` | 숨긴 Tk 화면에서 기준 프로필과 합성 라이브 차이 여섯 대역을 표시해야 한다. |

## `tests/test_engine.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 29 | `_guitar_like_stereo` | 약간의 스테레오 폭을 가진 재현 가능한 기타 플럭 신호를 합성한다. |
| 68 | `_spectral_shape` | 밝기와 바디 테스트용으로 서로 다른 완만한 스펙트럼 외형을 적용한다. |
| 95 | `_write_pcm16_stereo` | float 스테레오 배열을 16-bit PCM WAV 테스트 파일로 저장한다. |
| 105 | `_voicing_payload` | 원본 믹스 재분석 정책을 DSP 구현과 독립적으로 검증할 코드 결과를 만든다. |
| 158 | `ChordSourcePolicyTests.test_original_pcm_symbols_and_candidates_are_preserved` | 전체 믹스의 분수코드·대안·근거는 보존하고 출처 시간을 붙인다. |
| 171 | `ChordSourcePolicyTests.test_chord_failure_is_unavailable_not_guitar_fallback` | 실패한 곡 코드 분석을 기타 코드로 대체하거나 사적인 예외 내용을 저장하지 않는다. |
| 179 | `ChordSourcePolicyTests.test_cancellation_and_programming_errors_are_not_hidden` | 취소와 예상하지 않은 구현 오류는 코드 없음으로 삼키지 않는다. |
| 192 | `EngineAnalysisTests.setUpClass` | 모든 테스트가 공유하는 합성 원본과 두 스펙트럼 변형을 준비한다. |
| 199 | `EngineAnalysisTests.setUp` | 모델 설치 여부와 무관하게 장비 레시피와 전체 믹스 경로를 검사한다. |
| 204 | `EngineAnalysisTests._analyze_result` | 파일 디코딩만 대체하고 나머지 전체 분석·추천 시퀀스를 실행한다. |
| 227 | `EngineAnalysisTests.test_near_silence_raises_analysis_error` | 거의 무음인 입력은 사용자에게 의미 있는 분석 오류를 내야 한다. |
| 233 | `EngineAnalysisTests.test_opposite_stereo_polarity_preserves_tone_features` | 설명 누락 |
| 243 | `EngineAnalysisTests.test_weak_reference_keeps_tone_chords_and_warns_in_both_languages` | 설명 누락 |
| 261 | `EngineAnalysisTests.test_bright_and_body_profiles_have_expected_relative_order` | 고역 강조 신호와 중저역 강조 신호의 상대 특징 순서를 검증한다. |
| 277 | `EngineAnalysisTests.test_pcm16_wav_round_trip_is_stereo_and_close_to_source` | 16-bit WAV 입출력 뒤 채널·길이·샘플 오차가 허용 범위인지 확인한다. |
| 288 | `EngineAnalysisTests.test_analysis_returns_three_ordered_recipes` | 상위 레시피 세 개와 각 체인의 블록 순번·카테고리 순서를 검사한다. |
| 324 | `EngineAnalysisTests.test_original_mix_chords_do_not_replace_tone_or_reference_pcm` | 코드만 원본 믹스를 사용해도 톤·스펙트럼·레시피 입력은 분리 기타 그대로여야 한다. |
| 360 | `EngineAnalysisTests.test_output_routes_match_amp_and_cabinet_policy` | 세 출력 연결의 Amp·Cabinet 구성과 적용 안내가 실제 추천 블록과 일치해야 한다. |
| 398 | `EngineAnalysisTests.test_reference_profile_is_deterministic_and_finite` | 같은 최종 PCM은 항상 같은 유한 참조 곡선과 6대역 값을 만들어야 한다. |
| 417 | `EngineAnalysisTests.test_catalog_cabinet_positions_are_structured_and_valid` | 모든 TMP 캐비닛 조합의 마이크 위치·거리·축이 검증 가능한 형식이어야 한다. |
| 432 | `EngineAnalysisTests.test_direct_template_remains_valid_without_amp_or_cabinet` | 앰프·캐비닛이 없는 다이렉트 템플릿도 모든 출력 경로에서 빈 참조값 없이 조립돼야 한다. |
| 448 | `EngineAnalysisTests.test_json_and_html_exports_are_complete_and_escape_url` | JSON/HTML 저장 내용과 HTML 특수문자 이스케이프를 검증한다. |
| 504 | `EngineAnalysisTests.test_chord_exports_preserve_source_unknown_gaps_and_original_timestamps` | 한·영 HTML과 JSON에 출처·진단·미확인 구간·원본 시각을 보존한다. |
| 544 | `EngineAnalysisTests.test_chord_evidence_exports_are_explicit_escaped_and_not_probabilities` | 검출음·해석음·대안·근거 점수를 한영 HTML과 JSON에 확률 오해 없이 보존한다. |
| 572 | `EngineAnalysisTests.test_six_nine_html_keeps_quality_and_only_hides_mixed_bass` | 한영 HTML에서 6/9 주 코드·대안은 보존하고 원본 믹스의 베이스만 숨긴다. |
| 599 | `EngineAnalysisTests.test_chord_context_and_event_labels_are_html_escaped` | 코드 진단 문구와 후보 운지에 포함된 특수문자가 HTML로 실행되지 않는다. |
| 620 | `EngineAnalysisTests.test_legacy_chord_export_infers_consistent_source_and_selected_offset` | 이전 결과도 출처와 선택 시각을 행·안내에 똑같이 적용하며 원본 딕셔너리는 바꾸지 않는다. |
| 644 | `EngineAnalysisTests.test_unknown_only_export_has_localized_hint_and_never_invents_a_voicing` | 전체 미확정 분석은 언어별 이유 안내를 보여 주되 코드·운지·신뢰도를 꾸미지 않는다. |

## `tests/test_input_ui.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 24 | `hidden_input_application` | 실제 창·장치 검사·예약 작업을 사용하지 않고 입력 화면을 검사한다. |
| 44 | `widget_texts` | 하위 위젯의 표시 문자열을 재귀 수집해 제거된 컨트롤을 확인한다. |
| 57 | `InputUiTests.test_frozen_chord_self_test_checks_evidence_without_accuracy_claims` | EXE 진단은 확장화음과 대안·단음 거부를 확인하되 실제 곡 정확도를 주장하지 않는다. |
| 67 | `InputUiTests.test_reference_only_url_controls_are_absent_in_both_languages` | 언어를 바꿔도 URL 칸·브라우저 버튼·YouTube 재생 유도가 재생성되지 않는다. |
| 88 | `InputUiTests.test_analysis_dispatch_does_not_require_or_forward_url_state` | URL 상태 없이 분석이 시작되고 과거 상태가 남아도 작업 요청에 전달하지 않는다. |

## `tests/test_recorder.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 28 | `_FakeRecorder.__init__` | 반환 블록 생성기와 선택적인 중지·실패 동작을 저장한다. |
| 43 | `_FakeRecorder.__enter__` | 가짜 녹음 컨텍스트가 열렸음을 기록한다. |
| 48 | `_FakeRecorder.__exit__` | 오류 유무와 관계없이 가짜 녹음 컨텍스트가 닫혔음을 기록한다. |
| 52 | `_FakeRecorder.record` | 요청 프레임 수를 기록하고 구성된 블록 또는 오류를 반환한다. |
| 65 | `_FakeMicrophone.__init__` | 테스트에서 돌려줄 가짜 녹음 컨텍스트를 저장한다. |
| 70 | `_FakeMicrophone.recorder` | 요청된 스트림 설정을 기록하고 가짜 컨텍스트를 반환한다. |
| 78 | `_fake_soundcard` | get_microphone 호출을 추적하는 가짜 soundcard 모듈을 만든다. |
| 87 | `_fake_soundcard.<local>.get_microphone` | 장치 조회 인자를 기록하고 지정된 마이크 또는 오류를 돌려준다. |
| 99 | `RecorderTests.test_existing_destination_survives_capture_attempt` | 설명 누락 |
| 112 | `RecorderTests.test_normalize_capture_block_makes_stereo_float32` | 1차원·모노·다채널 입력을 예측 가능한 스테레오 float32로 바꾼다. |
| 126 | `RecorderTests.test_normalize_capture_block_rejects_invalid_shapes` | 프레임·채널 형태가 아닌 배열과 채널 없는 배열을 명확히 거부한다. |
| 133 | `RecorderTests.test_monitor_delivers_normalized_block_and_stops_from_callback` | 실시간 모니터는 정규화 블록과 샘플률을 전달하고 중지 뒤 스트림을 닫는다. |
| 141 | `RecorderTests.test_monitor_delivers_normalized_block_and_stops_from_callback.<local>.receive` | 첫 블록을 보관한 뒤 모니터 루프에 중지를 요청한다. |
| 169 | `RecorderTests.test_monitor_drops_block_when_cancelled_during_blocking_read` | record 대기 중 들어온 중지 요청은 낡은 블록 콜백을 발생시키지 않는다. |
| 179 | `RecorderTests.test_monitor_drops_block_when_cancelled_during_blocking_read.<local>.receive` | 취소 뒤 잘못 전달된 블록이 있는지 확인하도록 목록에 추가한다. |
| 189 | `RecorderTests.test_monitor_with_preexisting_stop_does_not_open_device` | 이미 중지된 모니터 요청은 오디오 장치를 열지 않고 즉시 끝난다. |
| 195 | `RecorderTests.test_monitor_with_preexisting_stop_does_not_open_device.<local>.receive` | 사전 중지된 호출에서는 실행되면 안 되는 콜백이다. |
| 204 | `RecorderTests.test_monitor_reports_missing_and_unopenable_devices` | 사라진 장치와 장치 조회 실패를 번역된 RecordingError로 구분한다. |
| 237 | `RecorderTests.test_monitor_wraps_stream_failure_and_closes_context` | 스트림 읽기 오류를 사용자용 실패로 감싸면서 컨텍스트를 반드시 닫는다. |
| 252 | `RecorderTests.test_wav_recording_reuses_mono_normalization` | 기존 WAV 녹음도 모노 블록을 스테레오 PCM으로 쓰는 공통 경로를 사용한다. |

## `tests/test_reference_compare.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 36 | `_tone` | 지정 주파수와 진폭을 합친 결정론적 합성 파형을 만든다. |
| 46 | `_manual_frame` | 임의 주파수 격자와 매끄러운 파워 분포를 공개 SpectrumFrame으로 포장한다. |
| 63 | `ReferenceProfileTests.test_profile_is_json_ready_finite_and_bounded` | 긴 PCM도 384개 이하 프레임으로 고정 길이 JSON 프로필을 만들어야 한다. |
| 80 | `ReferenceProfileTests.test_antiphase_stereo_preserves_the_reference_power` | 좌우 역상은 mono 합에서 상쇄되더라도 채널별 파워 프로필에서 보존돼야 한다. |
| 90 | `ReferenceProfileTests.test_reference_gain_changes_do_not_change_tone_shape` | 같은 파형의 전체 입력 게인만 달라지면 정규화 프로필은 동일해야 한다. |
| 99 | `ReferenceProfileTests.test_silence_nonfinite_and_invalid_settings_are_rejected` | 무음·비유한 PCM과 허용 범위를 벗어난 설정은 안전한 공개 오류를 내야 한다. |
| 117 | `ReferenceProfileTests.test_reference_quiet_gate_uses_practical_rms_threshold` | -75 dBFS 이하의 기준 잡음은 거부하고 그 위의 유효 신호는 분석해야 한다. |
| 128 | `ReferenceProfileTests.test_low_rate_profile_marks_unavailable_bands_without_reversed_ranges` | 8 kHz 표본률에서 Treble/Air는 뒤집힌 범위 없이 비가용으로 기록해야 한다. |
| 140 | `LiveComparisonTests.setUp` | 각 테스트에 동일한 두 톤 기준 프로필을 준비한다. |
| 146 | `LiveComparisonTests.test_live_gain_changes_leave_comparison_unchanged` | 현재 입력의 전체 게인만 바뀌면 모든 상대 곡선과 대역 차이는 같아야 한다. |
| 165 | `LiveComparisonTests.test_identical_pcm_has_zero_curve_and_band_deltas_at_supported_rates` | 같은 PCM의 양쪽 경로는 FFT 누설을 포함한 전체 차이 곡선에서 일치해야 한다. |
| 184 | `LiveComparisonTests.test_band_delta_sign_and_value_follow_normalized_energy_ratio` | 한 대역의 진폭을 두 배로 바꾸면 정규화 에너지 비율의 dB와 부호가 맞아야 한다. |
| 193 | `LiveComparisonTests.test_nyquist_and_antiphase_pcm_use_the_same_channel_power_convention` | 나이퀴스트 성분과 좌우 역상이 있어도 양쪽 단측 FFT 보정은 같아야 한다. |
| 203 | `LiveComparisonTests.test_quiet_live_noise_is_rejected_and_weak_valid_tones_remain_comparable` | 미약한 잡음의 정규화 확대를 막고 관측 가능한 약한 톤의 대역 차이는 보존한다. |
| 221 | `LiveComparisonTests.test_different_live_grid_and_rate_are_projected_to_reference_grid` | 다른 표본률·FFT 격자도 공통 로그 셀에 투영되어 유한한 비교를 반환해야 한다. |
| 237 | `LiveComparisonTests.test_smooth_spectrum_is_stable_across_different_input_grids` | 같은 매끄러운 스펙트럼을 다른 선형 격자로 주면 대역 결과가 거의 같아야 한다. |
| 243 | `LiveComparisonTests.test_smooth_spectrum_is_stable_across_different_input_grids.<local>.shape` | 두 봉우리를 가진 양의 매끄러운 테스트 파워 분포를 계산한다. |
| 257 | `LiveComparisonTests.test_wrong_schema_nonfinite_frame_and_silence_are_rejected` | 손상된 프로필 schema·비유한 실시간 값·무음 프레임은 공개 오류로 거부해야 한다. |

## `tests/test_separator.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 27 | `_FakeCuda.__init__` | 테스트할 CUDA 사용 가능 여부와 호출 기록을 초기화한다. |
| 34 | `_FakeCuda.is_available` | 설정된 CUDA 사용 가능 여부를 반환한다. |
| 38 | `_FakeCuda.device_count` | CUDA 사용 가능 여부에 따라 가상 GPU 개수를 반환한다. |
| 42 | `_FakeCuda.get_device_properties` | 가상 GPU의 이름·VRAM·연산 능력 정보를 반환한다. |
| 51 | `_FakeCuda.mem_get_info` | 가상 GPU의 여유 메모리와 전체 메모리를 바이트로 반환한다. |
| 55 | `_FakeCuda.synchronize` | 가상 CUDA 동기화 호출 횟수를 기록한다. |
| 59 | `_FakeCuda.reset_peak_memory_stats` | 가상 CUDA 최대 메모리 통계 초기화 호출을 기록한다. |
| 63 | `_FakeCuda.max_memory_allocated` | 테스트에서 확인할 고정 최대 GPU 메모리 사용량을 반환한다. |
| 67 | `_FakeCuda.empty_cache` | 가상 CUDA 캐시 정리 호출 횟수를 기록한다. |
| 75 | `_FakeTensor.__init__` | 텐서가 감쌀 float32 배열을 저장한다. |
| 79 | `_FakeTensor.detach` | 그래프가 없는 동일한 가상 텐서를 반환한다. |
| 83 | `_FakeTensor.to` | 장치 전송을 흉내 내고 동일한 가상 텐서를 반환한다. |
| 87 | `_FakeTensor.numpy` | 가상 텐서가 가진 NumPy 배열을 반환한다. |
| 95 | `_FakeInferenceMode.__init__` | 호출 횟수를 기록할 가상 PyTorch 모듈을 저장한다. |
| 99 | `_FakeInferenceMode.__enter__` | 추론 문맥 진입 횟수를 늘리고 자신을 반환한다. |
| 104 | `_FakeInferenceMode.__exit__` | 추론 문맥 종료를 정상 처리한다. |
| 112 | `_FakeTorch.__init__` | 가상 버전·CUDA 런타임과 호출 기록을 초기화한다. |
| 121 | `_FakeTorch.set_num_threads` | CPU 스레드 설정값을 테스트 기록으로 보존한다. |
| 125 | `_FakeTorch.from_numpy` | NumPy 배열을 가상 텐서로 감싸 반환한다. |
| 129 | `_FakeTorch.inference_mode` | 추론 전용 실행 여부를 검증할 문맥 관리자를 반환한다. |
| 139 | `_FakeSeparator.__init__` | 선택된 실행 장치를 기록하고 guitar 출력 모델을 준비한다. |
| 146 | `_FakeSeparator.separate_tensor` | 입력 레벨을 유지한 guitar stem을 반환해 파일 경로 전체를 검증한다. |
| 162 | `_FakeSixStemSeparator.__init__` | 고정 6-stem 모델 정보와 진행 콜백을 준비한다. |
| 172 | `_FakeSixStemSeparator.separate_tensor` | 각 stem을 구별할 수 있도록 입력에 서로 다른 배율을 적용한다. |
| 185 | `_FakeFiveStemSeparator.__init__` | 6-stem 초기화 뒤 모델 소스 목록에서 piano를 제거한다. |
| 191 | `_write_test_wav` | 분리 진행률·취소 검증용으로 짧은 비무음 스테레오 PCM 파일을 만든다. |
| 201 | `_fake_separation_modules` | 분리기 생성과 콜백 테스트에 쓸 가상 Demucs·PyTorch 모듈을 묶는다. |
| 210 | `_fake_torch` | 장치 결정과 런타임 진단에 필요한 최소 PyTorch 모듈을 만든다. |
| 218 | `SeparatorDeviceTests.test_cpu_preference_always_resolves_to_cpu` | CUDA가 있어도 명시적 CPU 설정은 CPU를 유지해야 한다. |
| 222 | `SeparatorDeviceTests.test_auto_prefers_cuda_and_falls_back_to_cpu` | 자동 설정은 CUDA를 우선하고 사용할 수 없으면 CPU로 내려가야 한다. |
| 227 | `SeparatorDeviceTests.test_explicit_unavailable_cuda_has_clear_error` | 사용할 수 없는 CUDA를 명시하면 한영 안내가 포함된 분리 오류를 내야 한다. |
| 235 | `SeparatorDeviceTests.test_invalid_preference_is_rejected` | 지원 목록에 없는 장치 이름은 조용히 CPU로 바꾸지 않고 거부해야 한다. |
| 240 | `SeparatorDeviceTests.test_runtime_status_reports_gpu_build_memory_and_resolution` | 개발자 진단이 CUDA 빌드·GPU·VRAM·연산 능력과 실제 장치를 모두 보여야 한다. |
| 262 | `SeparatorDeviceTests.test_runtime_status_keeps_explicit_cuda_failure_visible` | 진단 화면에서는 명시적 CUDA 실패를 숨기지 않고 오류 설명으로 보존해야 한다. |
| 277 | `SeparatorDeviceTests.test_cuda_separation_uses_inference_mode_and_reports_timings` | CUDA 분리가 추론 문맥·메모리 정리를 사용하고 결과 진단에 실행 시간을 남겨야 한다. |
| 327 | `SeparatorMultiStemTests.test_local_files_only_is_forwarded_to_model_loader` | 스트리밍 API의 캐시 전용 옵션이 실제 모델 로딩 지점까지 전달되어야 한다. |
| 332 | `SeparatorMultiStemTests.test_local_files_only_is_forwarded_to_model_loader.<local>.LoadingSeparator.__init__` | 모델 로딩 뒤 테스트용 6-stem 입출력을 준비한다. |
| 349 | `SeparatorMultiStemTests.test_selected_stems_are_streamed_as_independent_stereo_arrays` | 요청한 guitar·piano 배열과 6-stem 진단을 한 조각 콜백으로 반환해야 한다. |
| 373 | `SeparatorMultiStemTests.test_model_missing_any_of_six_sources_is_rejected_before_inference` | htdemucs_6s라고 해도 필수 소스가 빠졌으면 부분 결과를 사용하지 않아야 한다. |
| 384 | `SeparatorMultiStemTests.test_unknown_or_empty_stem_requests_are_rejected_without_model_loading` | 잘못된 요청은 모델 다운로드·초기화 전에 명확히 실패해야 한다. |
| 395 | `SeparatorMultiStemTests.test_converted_stem_owns_its_samples_and_rejects_nonfinite_values` | 콜백이 보관한 배열은 원래 텐서 변경과 독립적이며 유효한 샘플만 포함한다. |
| 405 | `SeparatorMultiStemTests.test_truncated_wav_is_rejected_instead_of_reporting_full_duration` | WAV 헤더가 실제 데이터보다 길면 일부 조각만 처리한 결과를 성공으로 보고하지 않는다. |
| 417 | `SeparatorMultiStemTests.test_multichunk_tail_keeps_every_input_frame` | 마지막 짧은 조각도 버리거나 늘리지 않고 입력과 같은 길이로 전달해야 한다. |
| 434 | `SeparatorProgressTests.test_invalid_guitar_output_cannot_publish_a_partial_or_nonfinite_wav` | 설명 누락 |
| 450 | `SeparatorProgressTests.test_truncated_guitar_input_is_rejected_and_partial_output_removed` | WAV 헤더보다 짧거나 프레임 중간이 잘린 입력은 성공 처리하지 않고 출력을 정리한다. |
| 469 | `SeparatorProgressTests.test_guitar_multichunk_tail_preserves_all_frames` | 마지막 짧은 기타 조각도 정확한 길이로 저장하고 정상 완료 정보를 유지한다. |
| 485 | `SeparatorProgressTests.test_windowless_download_progress_tracks_bytes_without_standard_streams` | stdout·stderr가 None인 GUI 환경에서도 실제 다운로드량이 표시되어야 한다. |
| 497 | `SeparatorProgressTests.test_unknown_download_total_does_not_invent_percentage` | 총 파일 크기를 모를 때는 수신 바이트만 표시하고 단계값을 올리지 않아야 한다. |
| 506 | `SeparatorProgressTests.test_download_cancellation_uses_supported_interrupt` | 다운로드 콜백 취소는 Hugging Face가 정리하는 KeyboardInterrupt로 전달되어야 한다. |
| 513 | `SeparatorProgressTests.test_segment_events_update_inside_first_chunk` | 30초 조각 하나가 끝나기 전에도 내부 분할 완료마다 진행률이 증가해야 한다. |
| 528 | `SeparatorProgressTests.test_cancel_between_internal_segments_removes_partial_file` | 내부 블록 완료 후 취소하면 다음 블록 전에 멈추고 미완성 stem을 제거해야 한다. |
| 542 | `SeparatorProgressTests.test_cancel_before_model_import_leaves_output_absent` | 시작 전 취소 요청은 모델 다운로드나 출력 파일 생성 전에 처리되어야 한다. |
| 553 | `SeparatorProgressTests.test_model_failure_preserves_type_and_does_not_claim_network_failure` | 일반 모델 초기화 오류의 원인을 그대로 남기고 인터넷 연결 문제로 단정하지 않아야 한다. |
| 558 | `SeparatorProgressTests.test_model_failure_preserves_type_and_does_not_claim_network_failure.<local>.FailingSeparator.__init__` | 상속된 로딩 지점을 호출해 오류 변환 경로를 검증한다. |
| 575 | `SeparatorProgressTests.test_model_error_classification_uses_exception_chain` | 상위 래퍼가 있어도 네트워크·캐시·메모리의 구체적인 예외 원인을 찾아야 한다. |
| 585 | `SeparatorProgressTests.test_multimodel_progress_ignores_duplicates_and_waits_for_every_model` | 여러 모델의 겹침 블록은 중복 집계하지 않고 모든 모델 완료 후에만 끝나야 한다. |
| 603 | `SeparatorProgressTests.test_hf_loader_uses_complete_cache_without_network_download` | 캐시가 완전하면 YAML·가중치를 네트워크 호출 없이 읽고 로딩 단계를 알려야 한다. |
| 631 | `SeparatorProgressTests.test_hf_loader_downloads_missing_file_with_progress_class` | 가중치 캐시가 없을 때만 다운로드를 수행하고 공식 tqdm 확장 인자를 넘겨야 한다. |
| 663 | `SeparatorProgressTests.test_hf_loader_cache_only_never_retries_missing_manifest_or_weights` | 캐시 전용 실행은 YAML 또는 가중치가 없을 때 네트워크 재시도 없이 실패해야 한다. |
| 692 | `SeparatorProgressTests.test_hf_loader_preserves_network_failure_without_legacy_fallback` | HF 연결 실패가 legacy 다운로드의 stdout 예외로 덮이지 않고 그대로 전달되어야 한다. |
| 709 | `SeparatorProgressTests.test_installed_demucs_api_accepts_progress_model_loader_override` | 설치된 실제 Demucs API에서 로더 주입·샘플레이트·콜백 인자가 호환되어야 한다. |
| 718 | `SeparatorProgressTests.test_installed_demucs_api_accepts_progress_model_loader_override.<local>.mocked_inference` | 실제 API의 초기화 결과를 검증하고 모델 연산 없이 입력을 되돌린다. |

## `tests/test_spectrum.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 24 | `_bin_sine` | FFT bin 중심에 정확히 놓이는 위상 0의 결정론적 사인파를 만든다. |
| 31 | `_manual_frame` | 평활화 수치 계약을 직접 검증할 작은 스펙트럼 프레임을 만든다. |
| 57 | `SpectrumAnalysisTests.test_bin_centered_sine_has_calibrated_frequency_and_levels` | 정확한 bin 사인파의 주파수와 peak·RMS·스펙트럼 dBFS가 보정돼야 한다. |
| 77 | `SpectrumAnalysisTests.test_two_tones_keep_their_six_decibel_level_difference` | 진폭이 두 배인 bin 중심 성분은 약 6.02 dB 더 크게 표시돼야 한다. |
| 96 | `SpectrumAnalysisTests.test_antiphase_stereo_does_not_cancel_the_power_spectrum` | 좌우 역상은 표시 파형이 상쇄돼도 채널 파워 FFT에서는 사라지면 안 된다. |
| 110 | `SpectrumAnalysisTests.test_short_and_long_inputs_use_left_padding_and_latest_samples` | 짧은 블록은 왼쪽을 0으로 채우고 긴 블록은 마지막 FFT 구간만 사용해야 한다. |
| 128 | `SpectrumAnalysisTests.test_silence_and_nonfinite_samples_always_produce_finite_output` | 무음은 유한한 표시 하한을 사용하고 NaN·무한대 입력은 안전하게 정리해야 한다. |
| 148 | `SpectrumAnalysisTests.test_frequency_range_is_inclusive_and_capped_at_nyquist` | 선택 주파수의 양 끝을 포함하되 최대값은 나이퀴스트를 넘지 않아야 한다. |
| 162 | `SpectrumAnalysisTests.test_invalid_pcm_and_analysis_settings_are_rejected` | 빈 입력·잘못된 차원·복소 PCM과 유효하지 않은 분석 설정은 거부해야 한다. |
| 186 | `SpectrumSmootherTests.test_two_frames_are_averaged_in_linear_power` | dB 산술 평균이 아니라 선형 파워와 RMS 제곱 평균을 사용해야 한다. |
| 202 | `SpectrumSmootherTests.test_history_is_bounded_and_evicts_the_oldest_frame` | 설정된 프레임 수를 넘으면 가장 오래된 파워는 평균에서 빠져야 한다. |
| 218 | `SpectrumSmootherTests.test_reset_and_frequency_grid_change_clear_history` | 명시적 초기화와 서로 다른 주파수 격자는 이전 프레임을 섞지 않아야 한다. |
| 238 | `SpectrumSmootherTests.test_history_copies_frames_and_rejects_invalid_values` | 호출자 배열 변경은 이력에 소급되지 않고 잘못된 프레임은 거부돼야 한다. |

## `tests/test_stem_removal.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 25 | `_write_source` | 경로 검증에 사용할 작은 입력 파일을 만든다. |
| 30 | `_fake_decode` | FFmpeg 없이 분리기에 전달할 최소 stereo PCM 파일을 만든다. |
| 48 | `_separation_info` | 공개 결과 사전에 옮겨지는 가상 분리 진단 정보를 만든다. |
| 70 | `_fake_chunk_separator` | 한 번의 모델 실행에서 결정론적인 6-stem 조각을 전달하는 가짜 함수를 만든다. |
| 77 | `_fake_chunk_separator.<local>.run` | 선택된 stem의 결정론적인 조각을 콜백에 전달하고 가상 진단을 반환한다. |
| 105 | `_read_pcm` | 결과 WAV의 float 환산 샘플과 기본 PCM 형식을 읽는다. |
| 118 | `StemRemovalMixTests.test_selected_stems_are_removed_in_one_pass_and_result_is_json_safe` | 기타·피아노를 제외한 네 stem의 정확한 합을 새 PCM16 WAV로 기록해야 한다. |
| 144 | `StemRemovalMixTests.test_clipping_mix_is_normalized_once_without_changing_balance` | 남은 stem 합이 0 dBFS를 넘을 때만 동일 게인으로 낮춰 클리핑을 막아야 한다. |
| 161 | `StemRemovalMixTests.test_progress_is_monotonic_and_finishes_at_one_hundred` | 디코딩·분리·출력 진행률은 뒤로 가지 않고 성공 시 100으로 끝나야 한다. |
| 166 | `StemRemovalMixTests.test_progress_is_monotonic_and_finishes_at_one_hundred.<local>.decode_with_progress` | 실제 디코더와 같은 3·12 진행 이벤트를 기록한다. |
| 194 | `StemRemovalSafetyTests.test_dangling_destination_entry_is_not_followed` | 존재 여부는 링크 대상이 아니라 지정한 파일 이름 자체에서 검사해야 한다. |
| 206 | `StemRemovalSafetyTests.test_invalid_stem_selections_are_rejected_before_processing` | 빈 목록·알 수 없는 이름·전체 제거는 유용한 출력이 없어 거부해야 한다. |
| 217 | `StemRemovalSafetyTests.test_source_and_existing_destination_are_never_overwritten` | 원본과 기존 사용자 파일을 출력 대상으로 지정해도 바이트가 바뀌지 않아야 한다. |
| 231 | `StemRemovalSafetyTests.test_non_wav_destination_and_short_or_invalid_ranges_are_rejected` | 출력 형식과 3초 미만·역방향·비정상 시간은 FFmpeg 실행 전에 실패해야 한다. |
| 244 | `StemRemovalSafetyTests.test_request_is_capped_at_twenty_minutes_and_parent_is_created` | 긴 끝 시간은 20분으로 제한하고 명시한 새 출력 폴더를 안전하게 만들어야 한다. |
| 249 | `StemRemovalSafetyTests.test_request_is_capped_at_twenty_minutes_and_parent_is_created.<local>.capture_decode` | 디코더로 전달된 제한 시간을 기록한다. |
| 265 | `StemRemovalSafetyTests.test_cancellation_removes_partial_output_and_preserves_no_final_file` | 첫 합산 조각 뒤 취소되어도 최종·partial WAV가 남지 않아야 한다. |
| 269 | `StemRemovalSafetyTests.test_cancellation_removes_partial_output_and_preserves_no_final_file.<local>.cancelling_separator` | 한 조각을 전달한 뒤 Demucs 취소 예외를 발생시킨다. |
| 288 | `StemRemovalSafetyTests.test_output_failure_removes_the_adjacent_partial_file` | PCM 기록 실패 시 같은 폴더의 partial 파일을 지우고 최종 파일을 만들지 않아야 한다. |
| 305 | `StemRemovalSafetyTests.test_destination_race_uses_atomic_create_and_preserves_the_new_file` | 처리 도중 같은 목적지가 생겨도 원자적 확정 연산이 이를 덮어쓰지 않아야 한다. |
| 330 | `StemRemovalSafetyTests.test_windows_commit_needs_no_hard_links_and_refuses_existing_file` | Windows에서는 하드 링크를 지원하지 않는 저장소에도 기존 파일 보호를 유지한다. |
| 346 | `StemRemovalSafetyTests.test_temporary_cleanup_finishes_before_final_output_is_committed` | 임시 오디오 정리에 실패하면 저장 성공을 실패로 뒤집거나 최종 파일을 남기지 않는다. |
| 351 | `StemRemovalSafetyTests.test_temporary_cleanup_finishes_before_final_output_is_committed.<local>.cleanup_fails_after_removing_files` | 실제 임시 파일을 정리한 뒤 파일 시스템 오류를 흉내 낸다. |
| 370 | `StemRemovalSafetyTests.test_final_progress_callback_failure_does_not_hide_saved_output` | 결과 확정 이후 UI 알림 오류가 나도 이미 저장한 파일과 성공 결과를 유지한다. |
| 374 | `StemRemovalSafetyTests.test_final_progress_callback_failure_does_not_hide_saved_output.<local>.failing_completion` | 완료 이벤트 처리에서만 예외를 발생시킨다. |
| 392 | `StemRemovalSafetyTests.test_cancellation_during_wav_write_removes_adjacent_partial` | 합산 완료 뒤 WAV 저장 중 취소도 미완성 출력과 최종 파일을 모두 남기지 않는다. |
| 397 | `StemRemovalSafetyTests.test_cancellation_during_wav_write_removes_adjacent_partial.<local>.cancel_while_writing` | PCM 블록 기록이 시작되면 취소 상태로 바꾼다. |
| 417 | `StemRemovalSafetyTests.test_finite_stem_sum_cannot_overflow_the_float32_temporary_mix` | 비정상적으로 큰 유한 모델 출력도 float32 무한대로 저장되기 전에 거부한다. |
| 431 | `StemRemovalSafetyTests.test_parent_creation_error_respects_the_requested_language` | 출력 폴더 생성 오류는 영어 UI에서 영어 문장을 먼저 보여야 한다. |
| 448 | `StemRemovalDecodeTests.test_bundled_ffmpeg_decodes_selected_segment_to_stereo_pcm16` | 모노 48kHz 입력의 선택 구간은 정확한 44.1kHz 스테레오 PCM16이 되어야 한다. |
| 464 | `StemRemovalDecodeTests.test_invalid_input_leaves_no_decoded_output` | 디코딩할 수 없는 파일은 명확한 오류를 주고 임시 WAV를 남기지 않는다. |

## `tests/test_stem_removal_ui.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 26 | `hidden_application` | 장치 검사·예약 콜백을 막은 숨은 최소 크기 앱을 테스트에 제공한다. |
| 55 | `StemRemovalLayoutTests.test_new_source_clears_previous_result_and_progress_in_both_languages` | 새 곡을 고르면 이전 곡의 완료 결과·진행률·경과 시간과 상태를 한영 모두 비운다. |
| 103 | `StemRemovalLayoutTests.test_source_selection_cannot_reset_an_active_stem_worker` | 작업 중 직접 선택 콜백이 호출돼도 입력과 진행 상태를 바꾸지 않아야 한다. |
| 123 | `StemRemovalLayoutTests.test_every_stem_control_fits_canvas_width_in_both_languages` | 최소 창에서 파일 버튼·여섯 선택 항목·범위·가속 입력이 가로로 잘리지 않아야 한다. |
| 175 | `StemRemovalLayoutTests.test_outer_workspace_keeps_existing_result_tabs_uncluttered_at_960x600` | 악기 제거는 상위 작업 탭에 두고 긴 폼은 내부 스크롤로 접근 가능해야 한다. |
| 211 | `StemRemovalLayoutTests.test_language_rebuild_preserves_stem_form_result_and_selected_workspace` | 한영 전환이 경로·제거 선택·결과와 현재 악기 제거 탭을 잃지 않아야 한다. |
| 258 | `StemRemovalValidationTests.test_default_destination_avoids_dangling_path_entries` | 권한에 의존하지 않는 링크 모형으로 끊어진 링크도 기본 이름 충돌로 확인한다. |
| 274 | `StemRemovalValidationTests.test_validation_rejects_dangling_output_entries_in_both_languages` | 출력 대상이 끊어진 링크인 경우에도 한영 검증이 작업 시작 전에 거부해야 한다. |
| 295 | `StemRemovalValidationTests.test_validation_resolves_parent_without_following_output_entry` | 출력의 부모만 정규화하고 최종 항목을 따라가지 않는 검증 순서를 유지한다. |
| 317 | `StemRemovalValidationTests.test_validation_blocks_unsafe_paths_and_invalid_stem_counts` | 원본·기존 출력 덮어쓰기와 0개·6개 선택을 코어 호출 전에 거부해야 한다. |
| 354 | `StemRemovalValidationTests.test_valid_request_clamps_explicit_range_to_twenty_minutes` | 유효한 새 WAV 요청은 안정적인 stem 코드와 최대 20분 범위로 전달돼야 한다. |
| 379 | `StemRemovalWorkerTests.test_worker_only_queues_progress_and_main_thread_renders_result` | 모델 작업자는 Tk를 만지지 않고 메인 이벤트 처리 뒤에만 화면을 바꿔야 한다. |
| 437 | `StemRemovalWorkerTests.test_start_cancel_and_every_other_long_task_are_mutually_exclusive` | 악기 제거와 분석·녹음·스펙트럼·하드웨어 검사가 동시에 시작되지 않아야 한다. |
| 479 | `StemRemovalWorkerTests.test_cancel_event_is_silent_and_close_signals_stem_worker` | 사용자 취소는 오류 팝업을 띄우지 않고 창 닫기도 같은 취소 신호를 보내야 한다. |
| 499 | `StemRemovalWorkerTests.test_finished_worker_stays_busy_until_ui_applies_terminal_event` | 완료 큐를 읽기 전 새 작업이 이전 결과에 덮이는 경쟁을 막아야 한다. |
| 516 | `StemRemovalWorkerTests.test_close_waits_for_worker_cleanup_without_processing_late_ui_events` | 창을 숨긴 뒤 작업자의 임시 파일 정리가 끝나야 프로세스가 종료돼야 한다. |
| 540 | `StemRemovalTranslationTests.test_core_stem_labels_and_safety_notices_are_bilingual` | 버튼·악기명·로컬 처리·실험 한계가 어느 언어에서도 키로 노출되면 안 된다. |

## `tests/test_stem_diagnostics.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 23 | `fake_removal` | 실제 모델 없이 진행률·취소·유효한 3초 WAV를 진단 함수에 제공한다. |
| 45 | `StemDiagnosticsTests.setUp` | 각 테스트에 새 입력·보고서 경로와 캐시된 가상 런타임을 준비한다. |
| 59 | `StemDiagnosticsTests.report` | 생성된 JSON 진단을 읽어 검증할 수 있게 반환한다. |
| 63 | `StemDiagnosticsTests.test_success_checks_pcm_and_cleans_temporary_audio` | 정상 출력 전체 길이·피크·진행률을 검증하고 테스트 WAV는 지워야 한다. |
| 84 | `StemDiagnosticsTests.test_expected_cancel_is_verified_and_no_audio_remains` | 요청한 실제 진행 경계에서 취소되면 출력이 없고 성공한 취소 진단이어야 한다. |
| 94 | `StemDiagnosticsTests.test_existing_report_and_source_are_not_overwritten` | 기존 JSON과 입력을 보고서 경로로 지정해도 내용이 바뀌지 않아야 한다. |
| 104 | `StemDiagnosticsTests.test_invalid_ranges_do_not_start_or_create_report` | 유한하지 않은 시간·취소율과 허용 범위 밖 입력은 진단 시작 전에 거부한다. |
| 112 | `StemDiagnosticsTests.test_missing_cache_does_not_download_or_start_inference` | 캐시가 없는 진단은 모델 다운로드를 시도하지 않고 필요한 조건을 기록한다. |
| 120 | `StemDiagnosticsTests.test_error_message_never_leaks_private_paths` | 실패 예외 메시지의 개인 경로를 기록하지 않고 오류 타입과 정리 여부만 남긴다. |
| 130 | `StemDiagnosticsTests.test_progress_regression_cannot_pass` | 유효한 WAV가 만들어져도 진행률이 역행하면 진단이 실패해야 한다. |
| 132 | `StemDiagnosticsTests.test_progress_regression_cannot_pass.<local>.regress` | 초기 진행을 먼저 보내 정상 경로의 0퍼센트가 역행하도록 만든다. |
| 140 | `StemDiagnosticsTests.test_truncated_wav_output_cannot_pass` | 헤더는 정상이지만 실제 PCM이 잘린 결과는 실패하고 임시 출력도 정리한다. |
| 142 | `StemDiagnosticsTests.test_truncated_wav_output_cannot_pass.<local>.truncate` | 정상 가상 결과의 마지막 PCM 프레임을 제거한다. |
| 154 | `StemDiagnosticsTests.test_unrequested_cancellation_is_not_success` | 정상 완료 진단에서 뜻하지 않은 취소가 나면 성공으로 표시하지 않는다. |
| 160 | `StemDiagnosticsTests.test_cli_options_route_without_gui` | 실행 파일 진입점에서 진단 인수를 전달할 때 Tk 창을 만들지 않아야 한다. |
| 171 | `StemDiagnosticsTests.test_incomplete_cli_options_do_not_open_gui` | 필수 인수가 빠진 진단 호출도 GUI로 잘못 전환하지 않는다. |

## `tests/test_native_dsp.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 29 | `_signal` | 사인과 약한 광대역 성분이 섞인 재현 가능한 PCM을 만든다. |
| 38 | `_assert_frame` | 독립 FFT 구현의 반올림을 허용하며 모든 공개 프레임 값을 비교한다. |
| 52 | `InputPreparationTests.test_aligned_contiguous_float32_does_not_allocate_input_sized_copy` | 캡처의 native float32 배열은 읽기 전용인 경우에도 같은 메모리로 전달한다. |
| 66 | `InputPreparationTests.test_strided_and_unaligned_float32_are_copied_to_safe_layout` | stride와 정렬이 맞지 않는 float32는 정밀도를 유지하며 안전한 배열로 준비한다. |
| 81 | `InputPreparationTests.test_other_dtypes_and_non_native_endian_keep_double_conversion` | 기존 float64 정밀도를 낮추지 않고 다른 dtype도 기존 double 경로로 보낸다. |
| 99 | `PythonStreamingTests.test_arbitrary_chunks_match_every_complete_fft_window` | 부분 블록을 잃지 않고 완성된 모든 구간을 순서대로 평활화해야 한다. |
| 121 | `PythonStreamingTests.test_partial_buffer_copies_input_and_reset_clears_it` | 호출자 배열 수정이나 reset 이전 부분 데이터가 다음 구간에 섞이면 안 된다. |
| 138 | `PythonStreamingTests.test_close_is_idempotent_and_rejects_future_work` | 중복 close는 안전하지만 닫힌 엔진의 push와 reset은 거부해야 한다. |
| 151 | `PythonStreamingTests.test_stream_counters_track_partial_multiple_windows_reset_and_ownership` | 입력 수와 실제 완성 창 수는 반환 프레임 수와 구분하고 reset에서 함께 비운다. |
| 173 | `PythonStreamingTests.test_counter_overflow_preserves_pending_history_and_statistics` | 거대한 실행 없이 uint64 카운터 경계를 설정해 overflow 사전 거부를 검증한다. |
| 197 | `PythonStreamingTests.test_invalid_shapes_and_types_do_not_consume_pending_pcm` | 잘못된 PCM을 거부한 뒤에도 이미 모은 유효 부분 블록을 보존해야 한다. |
| 212 | `PythonStreamingTests.test_oversized_block_is_rejected_before_contiguous_allocation` | 큰 broadcast 배열은 C ABI 상한 검사로 즉시 거부하고 부분 PCM을 보존해야 한다. |
| 232 | `NativeSelectionTests.test_auto_missing_library_falls_back_and_explicit_cpp_fails` | 자동 선택만 DLL 실패를 NumPy로 대체하고 명시적 C++ 요청은 오류를 알려야 한다. |
| 243 | `NativeSelectionTests.test_unsupported_native_fft_retains_general_numpy_support` | 기존 NumPy가 허용하는 홀수 FFT 설정은 자동 대체 후에도 사용할 수 있어야 한다. |
| 254 | `NativeSelectionTests.test_explicit_numpy_does_not_load_native_library` | 명시적 NumPy 선택은 DLL 검색과 로드를 전혀 수행하지 않아야 한다. |
| 263 | `NativeSelectionTests.test_common_invalid_configurations_are_not_silently_repaired` | 불리언·빈 주파수 구간 등 공통 입력 오류는 자동 모드에서도 거부해야 한다. |
| 278 | `NativeSelectionTests.test_dll_search_uses_only_absolute_trusted_resource_paths` | 검색 후보는 모듈 또는 동결 번들의 resources 안에만 있어야 한다. |
| 290 | `NativeSelectionTests.test_load_errors_do_not_expose_private_paths` | 운영체제 로더의 개인 경로는 공개 런타임 진단에 복사하지 않아야 한다. |
| 305 | `NativeSelectionTests.test_abi_mismatch_and_missing_symbols_are_rejected` | 다른 ABI 또는 불완전한 내보내기를 가진 DLL을 사용하지 않아야 한다. |
| 322 | `NativeSelectionTests.test_failed_native_output_initialization_releases_context_once` | 컨텍스트 생성 후 잘못된 bin 수나 짧은 격자 복사는 핸들을 한 번만 해제해야 한다. |
| 337 | `NativeSelectionTests.test_abi_one_library_is_explicitly_rejected_and_auto_uses_numpy` | ABI 1 DLL에 새 함수를 호출하지 않고 strict 오류와 자동 대체를 구분한다. |
| 359 | `NativeSelectionTests.test_abi_two_library_requires_all_new_symbols` | ABI 번호만 올리고 float32·통계 함수를 누락한 DLL도 안전하게 거부한다. |
| 381 | `NativeParityTests.test_native_runtime_reports_verified_abi` | 빌드된 DLL은 fallback이 아닌 실제 C++ ABI로 보고되어야 한다. |
| 389 | `NativeParityTests.test_float32_direct_pointer_and_caller_pcm_are_preserved` | 정렬된 float32는 원본 포인터를 사용하고 C++ 정규화는 호출자 PCM을 바꾸지 않는다. |
| 410 | `NativeParityTests.test_float32_layouts_and_mixed_precision_stream_match_numpy` | 부분 창 사이 dtype 전환과 endian·정렬·stride의 차이가 같은 수치를 내야 한다. |
| 440 | `NativeParityTests.test_stream_counters_reset_query_ownership_and_close` | 실제 native 누적량은 완성 창 여러 개와 꼬리를 세고 조회 결과를 재사용하지 않는다. |
| 463 | `NativeParityTests.test_float32_c_abi_rejections_stats_capacity_and_mixed_pushes` | 새 C 진입점도 모든 사전 거부에서 PCM·이력·카운터·출력 경계를 보존해야 한다. |
| 524 | `NativeParityTests.test_multichannel_rates_history_and_multiple_windows_match_numpy` | 여러 설정과 임의 블록 경계에서도 native와 NumPy 결과가 일치해야 한다. |
| 546 | `NativeParityTests.test_extreme_supported_configurations_and_history_rollover_match` | 최대 FFT·채널·평활 이력 경계와 순환 이력 교체 이후의 수치를 비교한다. |
| 566 | `NativeParityTests.test_dc_nyquist_clipping_and_noncontiguous_pcm_match` | DC 제거·Nyquist 보정·클리핑·비연속 배열을 같은 의미로 처리해야 한다. |
| 585 | `NativeParityTests.test_c_abi_invalid_creation_null_handles_and_frequency_capacity` | 직접 C ABI에서도 설정 상한·NULL 및 주파수 출력 용량을 안전하게 검사해야 한다. |
| 627 | `NativeParityTests.test_c_abi_rejections_do_not_mutate_pending_history_or_outputs` | 부족한 용량·NULL·프레임 상한 오류는 누적 입력과 이력 및 출력 경계를 보존해야 한다. |
| 679 | `NativeParityTests.test_antiphase_silence_floor_and_nonfinite_normalization_match` | 역상·무음·표시 하한 및 비유한 PCM 처리는 기존 DSP와 같아야 한다. |
| 696 | `NativeParityTests.test_bin_sine_has_calibrated_levels_and_crest` | 정확한 FFT bin 사인파의 RMS·Peak 및 약 3.01 dB 크레스트를 보존해야 한다. |
| 709 | `NativeParityTests.test_output_ownership_partial_copy_and_reset` | 반환 프레임과 부분 PCM은 후속 호출·입력 수정·reset에 소급 변경되지 않아야 한다. |
| 731 | `NativeParityTests.test_invalid_input_does_not_change_state_and_close_is_safe` | 입력 검증 실패는 누적 상태를 보존하고 닫힌 컨텍스트는 다시 진입하지 않아야 한다. |
| 748 | `NativeParityTests.test_concurrent_close_and_push_are_serialized` | ctypes가 GIL을 해제해도 close와 push가 같은 native handle에서 경합하면 안 된다. |
| 753 | `NativeParityTests.test_concurrent_close_and_push_are_serialized.<local>.feed` | 종료 시점까지 짧은 PCM을 공급하고 명시적인 닫힘 오류만 허용한다. |

## `tests/test_native_integration.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 27 | `_application` | Tk 창이나 오디오 장치 없이 작업자와 이벤트에 필요한 최소 앱 상태를 만든다. |
| 49 | `_events` | 작업자 이벤트를 순서대로 회수해 중복 종료와 잘못된 갱신을 검사한다. |
| 60 | `NativeWorkerIntegrationTests.test_actual_cpp_auto_factory_receives_mock_capture_stream` | 실제 DLL과 자동 선택 경로를 통과한 합성 캡처 스트림이 NumPy 기준과 같아야 한다. |
| 75 | `NativeWorkerIntegrationTests.test_actual_cpp_auto_factory_receives_mock_capture_stream.<local>.capture` | 실제 장치 접근 없이 역상 PCM을 불규칙한 마지막 블록과 함께 공급한다. |
| 92 | `NativeWorkerIntegrationTests.test_irregular_blocks_use_one_engine_and_latest_frame_queue` | 작은 PCM 조각이 누적되고 여러 FFT 구간의 최신 결과 하나만 UI 큐에 남아야 한다. |
| 109 | `NativeWorkerIntegrationTests.test_irregular_blocks_use_one_engine_and_latest_frame_queue.<local>.capture` | 장치 대신 결정론적인 불규칙 PCM 조각을 기존 콜백으로 전달한다. |
| 134 | `NativeWorkerIntegrationTests.test_configuration_change_closes_old_engine_and_discards_partial_pcm` | 입력 채널과 표본율이 바뀌면 이전 부분 PCM을 섞지 않고 새 컨텍스트를 만들어야 한다. |
| 140 | `NativeWorkerIntegrationTests.test_configuration_change_closes_old_engine_and_discards_partial_pcm.<local>.capture` | 서로 다른 스트림 설정의 합성 블록을 순차적으로 입력한다. |
| 153 | `NativeWorkerIntegrationTests.test_capture_failure_closes_engine_before_terminal_event` | 캡처 예외에서도 컨텍스트를 해제하고 종료 대신 오류 이벤트 하나만 보내야 한다. |
| 160 | `NativeWorkerIntegrationTests.test_capture_failure_closes_engine_before_terminal_event.<local>.capture` | 첫 블록 뒤 장치 연결 해제를 흉내 낸다. |
| 172 | `NativeWorkerIntegrationTests.test_engine_failure_and_close_failure_emit_only_one_error` | DSP 처리와 정리가 모두 실패해도 최초 오류를 보존하고 종료 이벤트를 중복하지 않는다. |
| 179 | `NativeWorkerIntegrationTests.test_engine_failure_and_close_failure_emit_only_one_error.<local>.capture` | 처리 오류를 유발하는 합성 입력을 캡처 콜백에 보낸다. |
| 190 | `NativeWorkerIntegrationTests.test_stop_during_push_prevents_late_output_and_frees_engine` | 진행 중인 DSP에서 중지 요청을 받으면 완료 프레임을 UI에 넣지 않고 정리한다. |
| 195 | `NativeWorkerIntegrationTests.test_stop_during_push_prevents_late_output_and_frees_engine.<local>.push` | DSP 작업 도중 중지 요청이 들어온 상황을 재현한다. |
| 200 | `NativeWorkerIntegrationTests.test_stop_during_push_prevents_late_output_and_frees_engine.<local>.capture` | 중지 직후 도착한 콜백이 추가 DSP에 진입하지 않는지 검사한다. |
| 212 | `NativeWorkerIntegrationTests.test_no_pcm_does_not_initialize_dsp` | 첫 PCM 없이 종료된 세션에는 불필요한 네이티브 컨텍스트를 만들지 않는다. |
| 224 | `LiveDspDiagnosticsTests.test_partial_input_reports_stats_and_times_only_push` | FFT 미완성 입력도 진단을 보내며 최초 생성과 통계 조회는 시간에서 제외한다. |
| 234 | `LiveDspDiagnosticsTests.test_partial_input_reports_stats_and_times_only_push.<local>.clock` | 결정론적인 push 시작·끝 시각을 제공해 측정 범위를 검증한다. |
| 239 | `LiveDspDiagnosticsTests.test_partial_input_reports_stats_and_times_only_push.<local>.capture` | FFT 창보다 작은 합성 입력 하나만 전달한다. |
| 259 | `LiveDspDiagnosticsTests.test_diagnostics_snapshot_is_copied_and_queue_stays_bounded` | 작업자 딕셔너리 변경이나 많은 부분 입력이 대기 중 UI 진단을 변조하거나 쌓지 않는다. |
| 270 | `LiveDspDiagnosticsTests.test_ui_applies_partial_stats_without_drawing_or_duplicate_frame_comparison` | 부분 버퍼의 숫자만 갱신하고 이미 그린 FFT 프레임은 다시 비교하지 않는다. |
| 286 | `LiveDspDiagnosticsTests.test_stale_stopping_closed_and_finished_stats_are_ignored` | 이전 세션이나 중지·종료 이후 진단이 마지막 정상 측정치를 덮지 않아야 한다. |
| 300 | `LiveDspDiagnosticsTests.test_diagnostics_text_is_bounded_but_export_keeps_exact_numbers` | 아주 긴 세션과 느린 push는 짧게 표시하되 저장할 원래 숫자는 그대로 유지한다. |
| 318 | `NativeBackendDisplayTests.test_backend_event_is_applied_only_on_ui_drain` | 큐에 넣는 동작은 Tk 변수를 건드리지 않고 UI 이벤트 처리에서만 선택을 표시한다. |
| 327 | `NativeBackendDisplayTests.test_stale_stopping_closed_and_invalid_backend_events_are_ignored` | 이전 세션·중지 이후·창 종료·잘못된 엔진 명칭이 현재 화면을 덮지 않아야 한다. |
| 340 | `NativeBackendDisplayTests.test_fallback_labels_are_localized_and_do_not_expose_raw_errors` | 대체 경로는 한영의 짧은 범주만 보여 주며 예외 속 개인 경로를 노출하지 않는다. |
| 354 | `NativeBackendDisplayTests.test_restart_clears_previous_backend_before_first_pcm` | 재시작 후 첫 입력을 받기 전에는 지난 세션의 C++ 사용 표시를 남기지 않는다. |
| 382 | `NativeSelfTestIntegrationTests.test_self_test_reports_explicit_fallback_without_claiming_native_parity` | DLL 없는 소스 실행은 대체 smoke를 검사하되 네이티브 동등성 통과라고 쓰지 않는다. |
| 397 | `NativeSelfTestIntegrationTests.test_actual_native_self_test_checks_cpp_when_library_is_present` | 실제 DLL이 제공된 환경에서는 자체 진단이 C++ 경로와 NumPy의 수치를 비교한다. |
| 413 | `NativeSelfTestIntegrationTests.test_developer_block_includes_native_cpp_and_header` | 개발자 DSP 블록에 Python 연결부와 실제 C++ 원문 및 공개 ABI가 포함돼야 한다. |
| 426 | `NativeBackendLayoutTests.test_backend_labels_fit_minimum_window_without_clipping_heading_or_footer` | 960×600 한영 화면에서 C++와 긴 대체 문구 전체가 제목 및 고정 진행 영역과 함께 보여야 한다. |
| 482 | `NativeBackendLayoutTests.test_language_rebuild_preserves_last_backend_and_localizes_reason` | 캡처 종료 뒤 언어 전환으로 UI를 다시 만들어도 마지막 엔진과 대체 이유가 보존돼야 한다. |
| 519 | `NativeBackendLayoutTests.test_failure_status_does_not_only_blame_input_connection` | DSP 오류도 같은 실패 이벤트를 쓰므로 안내가 장치 연결만 원인으로 단정하지 않아야 한다. |

## `tests/test_voicing_display.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 20 | `_known_event` | 역위와 운지 후보를 가진 명확한 테스트 이벤트를 만든다. |
| 43 | `DisplayTests.test_source_metadata_and_concert_chord_survive_without_evidence` | 구형 메타데이터를 정규화하고 후보와 근거를 코드표에 넣지 않는다. |
| 63 | `DisplayTests.test_short_events_and_partial_last_measure` | 같은 박의 변화와 마지막 불완전 마디도 누락하지 않는다. |

## `tests/test_voicing.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 23 | `_synth_chord` | 테스트 코드의 기본음과 약한 고조파를 가진 스테레오 신호를 합성한다. |
| 39 | `_synth_picked_chord` | 엇갈린 발음·감쇠·배음과 약한 잡음을 포함한 6초 스트럼 또는 아르페지오를 만든다. |
| 60 | `VoicingAnalysisTests.test_temporal_alternatives_obey_the_same_minimum_evidence_gate` | 시간 평활화에 제공하는 대안도 대표 코드와 같은 최소 근거 점수를 통과해야 한다. |
| 76 | `VoicingAnalysisTests.test_transient_extension_does_not_delete_repeated_local_core_evidence` | 단발 확장음이 매 창에서 직접 관측한 기본 화음을 후보 목록에서 지우지 않는다. |
| 102 | `VoicingAnalysisTests.test_temporal_pool_cannot_copy_missing_tones_or_bridge_silence` | 인접 화음의 구성음을 복사하지 않고 무음 및 다른 실제 화음의 경계를 보존한다. |
| 124 | `VoicingAnalysisTests.test_dense_chromatic_and_random_nonchord_sets_stay_unknown` | 균일한 12음과 코드 템플릿이 없는 무작위 3음은 시간 풀 확장으로 화음이 되지 않는다. |
| 143 | `VoicingAnalysisTests.test_major_minor_and_power_chords` | C, Am, E5의 코드 유형과 근음이 예상값으로 판정되어야 한다. |
| 159 | `VoicingAnalysisTests.test_inversion_uses_lowest_audible_pitch` | 낮은 E가 포함된 C 코드는 C/E 역위 후보로 표시되어야 한다. |
| 168 | `VoicingAnalysisTests.test_rearticulated_low_root_survives_beneath_a_sustained_upper_triad` | 설명 누락 |
| 188 | `VoicingAnalysisTests.test_clear_seventh_chords_preserve_quality` | 실제로 포함된 장7·단7·도미넌트7 음을 3화음으로 뭉개지 않아야 한다. |
| 198 | `VoicingAnalysisTests.test_extended_chords_preserve_all_heard_tones` | 분명히 들리는 6·9·감7·반감7·서스펜디드 음을 더 작은 코드로 버리지 않는다. |
| 214 | `VoicingAnalysisTests.test_all_templates_transpose_across_twelve_roots` | 41종 코드의 12개 근음 합성 입력 모두가 단순 전조에 같은 판정을 유지한다. |
| 224 | `VoicingAnalysisTests.test_templates_require_all_tones_except_selected_extended_perfect_fifths` | 선택된 7·9화음의 완전5도만 생략 가능하며 근음·3도·확장음은 필수다. |
| 245 | `VoicingAnalysisTests.test_bass_suffix_removal_preserves_six_nine_chord_names` | 역위 베이스를 숨길 때 6/9 코드의 본래 슬래시나 다른 본문은 지우지 않는다. |
| 254 | `VoicingAnalysisTests.test_dense_extensions_preserve_seven_required_pitch_classes` | 7음 13화음은 구성음 표시를 여섯 음으로 자르거나 임의의 기타 운지를 만들지 않는다. |
| 265 | `VoicingAnalysisTests.test_new_extensions_work_above_the_root_octave` | 추가된 9·11·13 및 변화음이 근음보다 높은 옥타브에 있어도 같은 코드를 보존한다. |
| 275 | `VoicingAnalysisTests.test_missing_tones_in_new_audio_do_not_create_complete_extensions` | 새 확장 화음의 근음이나 끝 구성음을 뺀 음원에서 빠진 음을 추측으로 채우지 않는다. |
| 292 | `VoicingAnalysisTests.test_extended_picked_chords_keep_their_extensions` | 스트럼과 아르페지오에서도 반복해서 들리는 9음과 반감7을 보존한다. |
| 302 | `VoicingAnalysisTests.test_identical_pitch_sets_expose_other_harmonic_interpretations` | C6·Am7과 감7·증화음의 동음 구성 해석을 하나의 확정 답처럼 숨기지 않는다. |
| 321 | `VoicingAnalysisTests.test_absent_extension_and_missing_root_are_not_invented` | 7화음에 9음을 추가하거나 근음 없는 음집합에 들리지 않은 C를 만들어내지 않는다. |
| 336 | `VoicingAnalysisTests.test_same_chord_with_new_bass_keeps_separate_inversion_events` | C에서 C/E로 바뀌는 실제 베이스 변화는 같은 코드 이름 때문에 합쳐지지 않는다. |
| 345 | `VoicingAnalysisTests.test_event_evidence_is_serializable_and_has_local_window_support` | 표시 근거는 실제 관측음·템플릿 음·창 개수를 포함하고 확률 주장 없이 직렬화된다. |
| 358 | `VoicingAnalysisTests.test_weak_clean_chords_keep_pitch_identity` | 작지만 잡음과 구분되는 같은 화음은 음량 정규화 없이 같은 이름을 유지해야 한다. |
| 370 | `VoicingAnalysisTests.test_plucked_strums_and_arpeggios_keep_stable_harmony` | 현별 발음 시차와 작은 잡음이 있어도 지속되는 명확한 C·Am·G7의 정체를 유지한다. |
| 382 | `VoicingAnalysisTests.test_missing_template_competitors_do_not_imply_perfect_confidence` | 대안이 없는 분명한 2음 코드에도 거부 점수 센티널에서 만들어진 100%를 주지 않는다. |
| 388 | `VoicingAnalysisTests.test_temporal_smoothing_rejects_isolated_label_without_copying_neighbors` | 단발 B와 미확정 창을 이웃 C로 복사하지 않고 각각 미확정으로 유지한다. |
| 402 | `VoicingAnalysisTests.test_antiphase_stereo_does_not_cancel_chords` | 완전히 반대 위상의 좌우 채널도 평균 소거되지 않고 코드를 검출해야 한다. |
| 414 | `VoicingAnalysisTests.test_single_note_harmonics_do_not_invent_power_chord` | 한 음의 배음을 여러 실제 음으로 오인해 E5 또는 C5를 만들어서는 안 된다. |
| 428 | `VoicingAnalysisTests.test_noise_and_nonchord_dyad_remain_unknown` | 광대역 잡음과 C-D 두 음은 필요한 코드 구성음이 없는 상태로 남아야 한다. |
| 442 | `VoicingAnalysisTests.test_tuning_reference_is_actually_used` | A=432 Hz 음원을 해당 기준으로 분석하면 올바른 C 코드를 유지해야 한다. |
| 448 | `VoicingAnalysisTests.test_common_sample_rates_keep_clear_chord_identity` | 8·44.1·48 kHz에서도 같은 명확한 Cmaj7이 샘플레이트에 따라 바뀌지 않아야 한다. |
| 457 | `VoicingAnalysisTests.test_smoothing_does_not_fill_silent_gap_with_chord` | 같은 코드 사이 무음은 이웃 라벨 복사로 가짜 코드 구간이 되어서는 안 된다. |
| 465 | `VoicingAnalysisTests.test_diagnostics_explain_silence_and_consistent_frame_counts` | 실패 이유와 실제 입력 레벨 및 창 개수는 JSON에서 확인할 수 있어야 한다. |
| 478 | `VoicingAnalysisTests.test_timeline_preserves_three_chord_order` | C→G→Am 연결은 시간 순서가 유지된 세 대표 화음으로 나타나야 한다. |
| 501 | `VoicingAnalysisTests.test_event_limit_keeps_unknown_time_gaps_and_complete_timeline` | 상한으로 후보가 생략되어도 전체 길이와 실제 미확정 시간대는 삭제되지 않는다. |
| 525 | `VoicingAnalysisTests.test_candidate_shapes_are_explicitly_not_detected` | 연주 후보 운지는 실제 음원에서 검출한 것처럼 표시되면 안 된다. |
| 532 | `VoicingAnalysisTests.test_default_timeline_keeps_more_than_96_events` | 페이지 표시를 위해 기본 분석 결과는 예전 96개 상한 이상을 보존해야 한다. |
| 545 | `VoicingAnalysisTests.test_extended_shapes_are_integrated_without_omitted_tones` | 확장 코드에도 모든 구성음이 있는 이론 운지를 연결하며 7음 화음은 꾸미지 않는다. |
| 553 | `VoicingAnalysisTests.test_silence_is_unknown_and_result_is_deterministic` | 무음은 unknown이며 같은 입력은 직렬화 결과까지 완전히 같아야 한다. |
| 564 | `VoicingAnalysisTests.test_invalid_pcm_is_rejected` | 채널 차원이 없거나 지나치게 낮은 샘플레이트 입력은 거부해야 한다. |

## `tools/collect_licenses.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 13 | `_requirement_names` | requirements.txt에서 옵션과 주석을 제외한 배포판 이름을 읽는다. |
| 24 | `_license_files` | 설치 배포판 안에서 LICENSE·COPYING·NOTICE 계열 파일을 찾는다. |
| 42 | `collect` | 라이선스 파일을 구성요소별 폴더로 복사하고 사람이 읽는 목록을 쓴다. |
| 93 | `main` | 명령행 경로를 해석하여 라이선스 수집 작업을 실행한다. |

## `tools/build_native.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 21 | `build` | 고정 버전·대상·최적화 옵션으로 빌드하고 재현용 비식별 메타데이터를 저장한다. |
| 73 | `main` | 다운로드나 전역 PATH 변경 없이 사용자가 지정한 컴파일러만 실행한다. |

## `tools/benchmark_voicing.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 44 | `synthesize` | 동일한 정답 음에 서로 다른 배음·발음 시차·감쇠·약한 잡음을 적용한다. |
| 63 | `summarize` | 가장 긴 확정 구간의 이름과 대안 포함 여부를 정답과 비교한다. |
| 83 | `load_baseline` | 명시한 로컬 Git 리비전에서 이전 분석기만 메모리로 읽는다. |
| 92 | `main` | 고정된 984개 코드·36개 비화음 대조 사례를 실행하고 새 JSON 보고서를 만든다. |

## `tools/verify_native.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 19 | `verify_dtype` | 하나의 입력 정밀도에서 실제 native 결과와 누적 카운터를 매 블록 비교한다. |
| 68 | `verify` | float32 직접 입력과 기존 float64 입력을 실제 ABI 2에서 각각 검증한다. |
| 82 | `benchmark` | 생성·캡처를 제외한 동일 float32 PCM의 bridge 포함 push 지연 분포를 측정한다. |
| 123 | `main` | 네이티브 사용을 강제 검증하고 선택적으로 로컬 벤치마크 JSON을 저장한다. |

## `tools/generate_function_reference.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 70 | `_function_rows` | 한 소스 파일에서 함수 줄 번호·정규 이름·설명을 소스 순으로 모은다. |
| 75 | `_function_rows.<local>.walk` | 클래스와 중첩 함수의 이름 경로를 유지하며 AST 본문을 순회한다. |
| 90 | `generate` | 모든 배포 모듈의 함수 설명을 버전이 적힌 단일 문서로 저장한다. |
| 118 | `main` | 현재 프로젝트 기준 함수 색인을 기본 파일명으로 생성한다. |

## `tools/write_manifest.py`

| 줄 | 함수 | 설명 |
|---:|---|---|
| 13 | `assert_distributable_file` | Keep private media, downloaded weights, generated caches and account files out. |
| 23 | `_sha256` | 큰 바이너리도 메모리를 많이 쓰지 않고 SHA-256을 계산한다. |
| 32 | `write_manifest` | 배포 루트 아래 모든 일반 파일을 정렬해 재현 가능한 목록으로 저장한다. |
| 54 | `main` | 명령행 인수로 받은 배포 루트와 버전에 대해 manifest를 생성한다. |

---

총 함수 수: **1564**
