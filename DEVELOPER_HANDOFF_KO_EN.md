# ToneMatch TMP v0.1.27 · 개발 인수인계 / Developer handoff

## v0.1.27
The grid owns practice input. A held bar records an implicit first slot separately from the resolved harmony. Changing meter or blocks invalidates playback preparation. Original comparison limits both peak and RMS during monitoring. MR source copy is independent of direct mixer input. An authorized linked source belongs to its mixer unless borrowed from analysis.

개인 IR은 ZIP을 풀지 않고 읽습니다. 사용자 홈의 ToneMatchTMP/IR/library.zip이 있으면 기본 선택을 제안합니다. 실제 기타 녹음의 정답률과 합성 IR 검사는 구분합니다. Neural Capture 보정값은 내장 앰프 매개변수가 아닙니다.

Powered by [TONE3000](https://www.tone3000.com/). The release ships with no API identifier. For a separately registered integration, review [API requirements](https://www.tone3000.com/api) and [terms](https://www.tone3000.com/api/terms), including provider attribution, branding, cross-promotion and applicable approval requirements before rollout. Set only an authorized public application ID in `TONEMATCH_TONE3000_CLIENT_ID` where device authorization is supported. Do not ship private keys. API tests use simulated responses and no user uploads.

## v0.1.26

- 스크롤바 트랙을 Tk 테마의 단색 요소로 채운다. 작은 이미지 한 장을 전체 트랙에 반복하면 Windows에서 탭 이동 시 다시 그리기 비용이 커진다. 손잡이 가운데는 긴 반복 구간을 사용하고 최소 크기는 별도로 지정한다.
- The native test uses isolated source windows with no audio. See [timings and conditions](parent-session-runs/v0-1-26/tab-performance.json) for two before and two after runs. Timings include event dispatch, UI draining and a GDI flush. Actual screen presentation was not measured.
- The [developer generator](parent-session-runs/v0-1-26/render-help-pick.cjs) uses Node and sharp to generate the packaged transparent PNG. Tk selects a normal/active pair at 18–64 pixels with no run-time image processing dependency. Keep the source and frozen resources identical.

## v0.1.25

- 결과 탭 선택은 복사 버튼의 활성 상태를 바꾼다. 공통 제목, 요약, 여백과 저장 버튼의 위치는 탭 선택에 의존하지 않는다. 창 크기와 글자 줄바꿈에 따른 조정은 유지한다.
- Keep image references on the Tk root through language changes. The themed thumb and trough preserve the Tk class bindings for wheel, drag and paging. Avoid classic text scrollbars in new panels.
- EQ 설정은 측정한 대역 차이를 안내한다. 장비 제어나 자동 EQ는 제공하지 않는다. 실제 화면과 DPI별 마우스 조작은 별도 검증이 필요하다.

## v0.1.24

- 바로가기의 EXE가 업데이트 대상을 정하기 전에 화면을 그린다. 확인 중에는 버전을 가리고 후보 검증과 다운로드에서는 해당 후보를 표시한다. 이전 설치본의 화면을 바꾸려면 설치본을 한 번 갱신한다.
- MR 만들기와 톤 분석은 분리 장치를 자동 선택한다. CPU용 배포본에서 GPU 사용을 약속하지 않는다. AFx-Rep으로 분석하고 결과를 불러올 때 분류 정보도 복원한다.
- RecentResults stores four successful analyses across both modes in recent-analyses.sqlite3 under the writable app data root. SQL transactions prune on startup, access and idle checks. Revisions update the same row without resetting its completion time. Only this database is pruned. Do not attach history to telemetry or feedback. Manual imports are independent.
- Keep the updater target together with its progress event. A verified fallback can be a different version from the download candidate.

## v0.1.23

- 연주 예시의 윗음과 아랫음에 맞춰 오선 위치와 TAB 시작점을 결정한다. 코드표의 마디·구간 선택은 재생 커서와 독립적이다. 합성된 빈 구간은 원본 이벤트가 없어 수정할 수 없다.
- Preserve the event selection across redraws and after undo. Save the original events, correction map and lyrics together. When a user selects a sustained event they edit its full time range.

## v0.1.22

- 코드 분석은 Chordino 기본, ChordFormer, madmom, madmom + Chordino만 허용한다. 이전 식별자는 과거 결과와 회귀 검증용이다. 톤 작업은 AFx-Rep 모델이나 신호가 없으면 원인을 안내한다. 설치 시 tone-engines를 사용하고 이전 chord-engines의 같은 모델도 SHA-256과 크기가 일치하면 재사용한다.
- 사용자 리포트는 피드백 작성과 버전별 개선 내역을 연결한다. 개인별 서버 상태를 추정하지 않는다. 반주 WAV의 허용 링크는 기존 도구 동의와 단일 주소 검증을 거친다.
- 화면은 마디를 연속 표시한다. JSON의 bar_lyrics는 마디 번호별 사용자 입력이며 피드백으로 전달하지 않는다. 코드를 바꾸면 연주 예시가 유효 코드와 튜닝을 다시 읽는다.
- Keep the default chart chord-only. Print overflow carries chord changes. TAB and staff are single-chord examples. The label above each diagram is the playing chord. Show concert pitch as a secondary label when transposed.
- A private three-page score check sampled the first simultaneous attack of 35 labeled measures. String/fret matches were 45/72 for the generated shape, 48/72 for the first chords-db position and 50/72 for the combined selector. All reference positions were included in 16, 14 and 17 measures respectively. Accounting for extra strings, no first attack matched exactly. This is an in-sample partial-position comparison using supplied symbols. There was no matched recording, no melodic transcription and no claim of general accuracy.
- See THIRD_PARTY_NOTICES.txt for the chords-db MIT notice. Keep the score, private study inputs and setup caches outside distribution. Native UI and playback remain deferred.

## v0.1.21

YouTube 링크는 최초 동의와 해시 검증을 거친 외부 도구만 사용한다. 영상 주소의 추가 정보는 버리고 재생목록·쿠키·실시간 영상은 사용하지 않는다. 임시 파일은 정상 종료 시 삭제한다. 실제 영상 성공률을 보장하지 않는다.

Keep the tool release pins, consent version and notice in sync. Never bundle downloader binaries, login tokens or temporary media. Link tests use simulated transfers and a separate local metadata fixture.

전체 믹스에서 추정한 고정 템포는 chord_voicing.grid_bpm에 둔다. 미확정이면 120을 적용하고, 기존 결과는 features.bpm을 사용할 수 있다. 직접 입력한 설정을 우선한다. 연주 표기는 실음에서 전체 줄 튜닝과 카포를 뺀다. 화면과 PDF용 복사본에서만 적용하며 코드 판정, 수정 데이터와 재생 시각은 유지한다. 부분 튜닝과 변속 추적은 지원하지 않는다.

For tone analysis on a mixed source, the optional StemBank consumes the same six aligned channels as the guitar extractor. Transfer ownership only on success. Reuse requires matching file identity, time bounds and compute request. Keep removal independent of solo and gain. Test partial bars, fractional changes and pitch conversion including slash bass. Live layout, playback and installation still require separate permission.

## v0.1.20

코드 판정과 표시를 분리했다. 화면은 실제 글자 폭을 재고 4·2·1열 중 하나를 고른다. 기존 코드표 데이터의 4열 구조와 PDF 페이지를 그대로 유지한다. 재생 위치는 분석 구간 기준이며 같은 구간이 다음 페이지에 이어질 때 중복 예고하지 않는다. 기능 옆 도움말은 앱에 포함된다. 판정 모델과 임계값을 바꾸지 않았고 실곡 정확도를 다시 측정하지 않았다.

ChartReader indexes excerpt-relative cues when results or settings change. Keep the raw beat offsets, unknown gaps and manual edits when updating the chart. Local help topics contain paired Korean and English strings. Keep their button callbacks independent of processing commands. When visual checks are authorized, check 960×600 and high DPI, keyboard focus, language changes, a later chord in the same bar, and popup dismissal while editing.

## v0.1.19

선택형 AFx-Rep은 기존 TMP의 기타 신호만 사용한다. 음색 후보와 코드표의 근거를 분리한다. 모델이 손상됐거나 오프라인에서 캐시를 쓸 수 없으면 TMP로 돌리고, 취소 요청은 전파한다. 변경한 파일과 자료 출처는 THIRD_PARTY_NOTICES.txt에서 확인한다.

The optional effect matcher uses a fixed bridge-pickup library. Evaluate it against neck-pickup recordings and preserve the separate full-mix chord path. Review [the paired study](https://github.com/JH-Prime/ToneMatchTMP/blob/v0.1.19/parent-session-runs/v0-1-19/session-summary.md) before changing the reference bank or its thresholds.

## v0.1.18

전체 믹스의 코드 분석에서 ChordFormer 단독과 기존 세 엔진을 더한 조합을 선택할 수 있다. 코드명 중심에서는 기존 방식과 근음이 일치하면 기존 화음을 유지한다. ChordFormer가 근음을 변경하려면 기존 엔진 중 하나 이상의 지지가 필요하다. 기타 믹서의 별도 FFT 분석과 이전 설정은 그대로 유지한다. MuQ-BTC는 구간 예측 연구에만 사용했다. [검증 기록](https://github.com/JH-Prime/ToneMatchTMP/blob/v0.1.18/parent-session-runs/v0-1-18/session-summary.md)

Use the complete mix for the two optional ChordFormer choices. Keep guitar stem FFT separate. The root selector defers to a unanimous legacy root. The detail selector changes an existing label only when another estimator supports the new root. Unavailable assets fail visibly. An unknown interval can fall back to an observed candidate. No MuQ-BTC classifier is shipped or emulated.

## 피드백 / Feedback

피드백은 메인 화면과 기타 믹서에서 연다. 일반 오류는 음원 선택 전에도 작성할 수 있다. 선택한 구간의 원본 판정은 chord_voicing.events에서, 사용자 제안은 chord_corrections에서 읽는다. 추천 용도는 드롭다운 안에서만 표시하며 기존 설정의 엔진을 유지한다. 접수처 미설정 시 사용자가 미리 본 JSON을 복사해 개인 대화로 전달할 수 있다. 배포본의 실제 비공개 제출은 운영 접수처 검증을 기다린다. [접수 서버 운영](https://github.com/JH-Prime/ToneMatchTMP/blob/v0.1.17/feedback_service/README_KO.md)

The desktop and private broker share the validation contract in feedback.py. The broker has a separate deployment and receipt database. Keep credentials on the operator's server. The desktop previews the serialized body and requires consent for submission. Version 0.1.17 scores the additional stem evidence as an experiment. The decision rule stays out of the runtime because it lost correct labels on the controlled guitar samples. [Paired results](https://github.com/JH-Prime/ToneMatchTMP/blob/v0.1.17/parent-session-runs/v0-1-17/accuracy-study.json)

## v0.1.16

믹서에서 분석할 때는 `StemBank.analyze_guitar`가 기존 기타 PCM을 읽고, `MixerSession`이 결과를 보관합니다. 이벤트의 구간 상대 시각에 원본 선택 시작 시각을 한 번 합산해 표시합니다. 메인 코드표의 데이터와 사용자 수정은 메인 창에서 관리합니다. [직접 FFT 경로 검증](https://github.com/JH-Prime/ToneMatchTMP/blob/v0.1.16/parent-session-runs/v0-1-16/guitar-source-study.json)

FFT now combines a 1.2-second spectrum with repeated independent peaks from 0.4-second subwindows. Regression coverage includes a rearticulated bass under a sustained triad, its absent-root control, inversions, noise and single-note harmonics. Compare against the tagged v0.1.15 detector using identical decoded PCM. Reserve *You were a puppet master* and GuitarSet players 03–05 when interpreting this patch's tuning results. The two full songs reached 51.17% root agreement and 21.55% strict agreement. Future precision work should record both wrong and abstained time, particularly when fallback methods add more labels. [Paired recording metrics](https://github.com/JH-Prime/ToneMatchTMP/blob/v0.1.16/parent-session-runs/v0-1-16/real-summary.json) · [Standalone and hybrid evaluation](https://github.com/JH-Prime/ToneMatchTMP/blob/v0.1.16/parent-session-runs/v0-1-16/method-comparison.json)

### v0.1.16 분석 결과 해석 / Reading the results

원본 코드 분석에서 근음 중심·코드명 중심 중 하나와 방식을 선택한다. 동시 선택한 엔진은 같은 구간의 후보를 보존하며, 채택한 표기는 한 엔진이 실제로 내놓은 기호다. 저장 결과는 분석 방식과 우선순위를 보존한다. 내장 CQT/FFT 또는 외부 엔진 한 가지만 쓰면 두 우선순위가 같은 구간 판정을 공유한다. 근음 중심 표시를 쓸 때도 직접 편집한 코드의 근음이 우선한다.

The product selector uses eight methods and two priorities. The three-engine combination scored 80.01% root / 58.83% strict with root priority, and 77.51% / 61.52% with chord priority on two full mixes. On 180 GuitarSet performances the same choices scored 80.33% / 49.09% and 78.14% / 50.46%. The aggregates were known when the priority rules were chosen. Keep a new recording set for blind evaluation. The older fusion experiment and its scorer live in the method comparison linked above. The product selection and its input hashes are recorded separately. [Production selector results](https://github.com/JH-Prime/ToneMatchTMP/blob/v0.1.16/parent-session-runs/v0-1-16/selector-study.json)

## v0.1.15

개발 녹음에서 원인을 추적하고 후보 판정기를 고정한 뒤 나머지 녹음을 검증한다. The comparison uses the v0.1.14 tagged detector, byte-identical inputs and the preceding release's interval scorer. The 95 percent target uses supported reference time including abstentions. [v0.1.15 QA](QA_REPORT_v0.1.15.json)

## v0.1.14

코드 변화 위치, 구성음 단서 및 불확실한 후보의 표시를 검증합니다. The release QA separates paired public recording measurements, score-derived controls and guarded software checks. [v0.1.14 QA](QA_REPORT_v0.1.14.json)

## v0.1.13 release record

v0.1.13 published 2026-11-24 19:59:02 Asia/Seoul. The 574 guarded cases, frozen cadence diagnostics, live HTTPS, isolated cache installation, repair, and offline reuse passed. Verified three public downloads. [Developer release](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.13)

## 2–5–1 연습 반주 / Practice cadences

2–5–1 연습은 기존 4/4 프로젝트의 마디로 생성합니다. 한 키는 4마디,
12키는 완전4도 순환 48마디입니다. 현재 프로젝트 설정을 이어받고 기존 코드표를
교체하기 전에 확인합니다. EXE 자체 진단에서 장·단조와 12키 저장·복원을 확인합니다.

Cadence generation uses normal 4/4 project bars. The existing chart, save and
renderer paths handle both four-bar exercises and 48-bar cycles.
See the [source review](parent-session-runs/v0-1-13/review.md) and [QA](QA_REPORT_v0.1.13.json).

## Practice accompaniment / 연습 반주

`practice_chart.py` validates bounded 4/4 charts, transposition, project files and
local prompt creation. `practice_audio.py` renders aligned synthesized parts and
exports them using the same mix as playback. `practice_ui.py` owns the practice
window, workers and temporary audio. Playback uses the existing WavPlayer with
optional pre-roll, and the main app arbitrates access alongside recording,
device monitoring and stem playback.

코드표와 연습 데이터는 기존 분석 결과와 별도로 저장됩니다. EXE 자체 진단은
합성 코드표를 이조·저장·재열기하고, WAV와 MP3를 생성해 장치 출력 없이 검증합니다.
테스트 결과와 개발자 ZIP의 검증 내역은 [v0.1.12 QA](QA_REPORT_v0.1.12.json)를 확인하세요.

[v0.1.12](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.12) published 2026-11-23 19:50:09 Asia/Seoul. The 556 guarded cases, real packaged HTTPS, silent practice diagnostic, ZIP install/offline cache, and three public-byte hashes passed. The immutable archive carries its source-acceptance QA snapshot.

## v0.1.11 updater repair history

## Portable HTTPS repair / 포터블 HTTPS 복구

The bundled Python runtime could not create an SSL context because its
adjacent `codex-rejected-cas.pem` was missing from v0.1.08 and v0.1.10.
PyInstaller now includes the build runtime's resource when present.
The packaged offline self-test checks certificate and hostname verification.
Run the EXE with `--self-test-update-https <report.json>` for an explicit
online metadata and ZIP prefix check without opening the app window.
Update failures leave one sanitized `last-failure.json` under the installation's
update cache when its lock and directory are available.

실제 원인은 GitHub 연결 전에 필요한 TLS 정책 파일이 빠진 것이었습니다.
이전 공개 ZIP은 보존하고, 영향을 받은 로컬 포터블 설치는 새 ZIP 또는
원본 런타임에 맞는 파일 복구로 전환합니다. 이전 ZIP 검증의 로컬 전송
시험에는 frozen HTTPS 경로가 포함되지 않았습니다.
검증 기록은 [v0.1.11 QA](QA_REPORT_v0.1.11.json)에 있습니다.

[v0.1.11](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.11) was published at 2026-11-22 20:01:13 Asia/Seoul. The frozen certificate and hostname checks, actual HTTPS, archive update, offline reuse and public downloads passed.
The old embedded updater verified the complete public archive in an isolated probe before the local v0.1.08 resource was restored. The original EXE and historical manifest match their previous bytes.

## v0.1.10 startup animation history

## Source acceptance / 소스 검증 완료 — 2026-11-17 KST

Implemented under the [approved v0.1.10 plan](plan/20261116-230144--work-plan--v0-1-10-startup-animation--v01.md).
The shared Tk startup surface shows dark ToneMatch TMP branding and a mint procedural
waveform after heavy imports. Its 25 reused Canvas items use a 33ms timer. The approximately
700ms intro overlaps update checking; continue, close and successful handoff bypass the wait.
Actual transfer/verification progress remains distinct from decoration. One root owns the
transition, with explicit timer cancellation and close-protocol restoration on teardown.

Frozen Windows presentation and portable-update eligibility are separate. Packaged, unknown
identity and `--skip-update` paths can show the intro without constructing portable update work.
Source execution, diagnostics and frozen multiprocessing dispatch bypass presentation.
Updater cancellation precedence, verified handoff, offline fallback and original data paths
are preserved. No media, new framework or audio/device work drives the animation.

The guarded source receipt `work/v110-headless.json` records **526 passes in 78.525 seconds**,
zero failures/errors/skips and **92 deferred GUI cases**, with hard Tk/Toplevel guards.
Independent review found that an expired intro could call quit before mainloop began.
A deterministic red regression reproduced it; completion now always uses the scheduled
`after` path, including zero remaining duration. Re-review passed 53 focused tests:
17 lifecycle, 3 waveform, 16 updater and 17 package-runtime. No unresolved material finding
was reported. These tests are included in the source suite, not 53 additional unique cases.

[QA_REPORT_v0.1.10.json](QA_REPORT_v0.1.10.json) is the new source acceptance record.
Accepted tagged source: `ede0666bd23e10a404908ce85254585bec25dff6`. The [developer release](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.10) is published;
all three public assets were downloaded and verified at 2026-11-19 19:47:53 Asia/Seoul. Frozen diagnostics,
5,500 manifest files, 127 build inputs, full archive update installation and offline
cache reuse pass. The EXE is NotSigned; 17 build warnings are unchanged. Final QA records
these external checks; the immutable archive retains its original source-acceptance QA snapshot. Windows fixed version is 0.1.10.0 and
the Store mapping is 1.1.10.0, without claiming a Store package or release.
Native UI smoothness, DPI layout, listening and actual-song accuracy remain unverified.

The intended public developer patch must use explicit `Development` mode and be disclosed
as unsigned, not Store certified, with SmartScreen unresolved. `SigningInput` stays the default.
The user deferred SignPath and Store enrollment; verified technical preparation and both
free routes remain future policy. Preserve enrollment guidance, earlier tags, QA and releases.
가입·서명·Store 인증은 사용자 선택으로 보류하며 삭제된 요구가 아닙니다. 구현·무창 검증은
완료했고 빌드·ZIP·공개 파일 검증과 개발자 게시도 완료했습니다. 실제 화면·음원 재생·패키지 설치는 미검증입니다.

## Preserved v0.1.09 preparation / 보존된 준비 기록 — 2026-11-15 KST

The following current/follow-up wording and verification belong to v0.1.09.

User approved both free signing routes and their application to all future builds.
See AGENTS.md and DISTRIBUTION_KO.md. Default builds prepare SigningInput; explicit
Development mode makes unsigned development ZIPs. Never overwrite released artifacts.
SignPath verifies only our root EXE initially, then the finalizer rebuilds integrity
metadata from its verified bytes. Keep the Portable-Dev ZIP name for existing clients;
signature state is determined by actual verification, not that historical filename.

Store runtime uses native package identity; unknown API state disables the portable
updater and selects user storage. Packaged runtime uses LocalState and early Numba cache
configuration. MSIX Store version is app-major+1, minor, patch, 0. Validation-only identity
is nonpublishable. Real Store identity, installation and certification remain pending.

Current source and build verification is recorded only in QA_REPORT_v0.1.09.json.
The accepted runtime/build source is `a4ec3590c5492b6ddadccad2e310206853e4ee14`.
504 guarded headless tests pass (92 GUI cases deferred), frozen diagnostics pass,
and full-runtime MakeAppx validation plus 4,904 package-content hash checks pass.
The unsigned signing input binds 5,499 files. Service accounts are not ready, as
confirmed by the user; use distribution/ENROLLMENT_KO.md for the concrete next steps.
Keep the validation-only MSIX local and nonpublishable. Later QA/documentation updates
record these external checks without mutating the tested staging artifacts.
No new trusted release is published until real signing passes. No paid service, normal
UI launch, audio playback or installation is authorized. Startup animation and damaged
portable-cache repair remain follow-ups. Current plan:
plan/20261114-204042--work-plan--free-signing-store-distribution--v01.md.

## Released v0.1.08 / 게시 기록 — 2026-11-11 KST

Source reference: 2026-11-09 KST. [Developer prerelease](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.08) published at **2026-11-11 21:44:09 KST**.
Source/frozen, fresh archive, exact-ZIP updater installation and offline reuse gates pass.
All three public assets passed unauthenticated actual-byte verification at **2026-11-11 21:45:22 KST**.
ZIP: 349753311 bytes; 5482 manifest files; 115 verified source inputs.
Immutable source/tag commit: `b829b446f1aef52a552927e7a022bce9639e9941`; ZIP SHA-256: `d0de3a7d09db5b51eb379d1387439fa57373da54da428bf5481c6371e94002da`.
[QA](QA_REPORT_v0.1.08.json) remains the immutable source/frozen snapshot in the release.
External archive/public receipts and this later documentation-only commit record completed delivery;
do not rewrite the source, tag, ZIP, QA or historical release records.

1. The shared merger includes the sorted unique observed pitch-class set in unknown-event identity.
   C followed by D remains unresolved but retains separate local evidence. Equal sets still merge;
   known-chord identity, classification thresholds, CQT harmonic rejection and FFT extraction are
   unchanged. More evidence intervals can reach the existing 4096-event budget sooner; omitted
   detail remains explicit as `output_limit`, never fabricated simultaneous notes or confirmed chords.
2. Chart navigation uses actual ordered bars, preserving pickup/negative downbeat numbering,
   relative seeking, loops, page crossings and endpoint clamping. Missing/stale selection starts
   at the first visible bar. No Tk window was used for these controller regressions.
3. Recording terminal events retire the job before availability updates. A non-None recording
   worker still owns its queued terminal event even after the thread stops; do not replace it until
   consumption. This prevents an old completion from clearing a new recording. Active stop behavior
   and locks for other operations remain. Keep retirement out of general result rendering.
4. JSON import requires a nonblank event symbol before result replacement, including original
   events hidden by manual corrections. Valid legacy, unknown and edited results still reopen;
   failed import preserves the current result/media link and does not infer a missing chord.

Final guarded source suite: 456 tests pass in 77.003 seconds, zero failures/errors/skips; 92 GUI cases
are deferred. Comparisons against immutable v0.1.07 (`e8142f80151d5d92b05bc6c3e5c091934e63a093`)
pass: precision62 correct/incorrect seconds 76.117 / 1.516243, harmonic31 38.4 / 3.725, unchanged.
Uncertainty32 adds zero newly correct/incorrect recognized seconds; trace11 retains symbol agreement
`0.9935761046556986`. The new C-to-D synthetic checks cover both methods and evidence persistence
through edits, restoration, JSON, HTML and PDF. Frozen music diagnostics independently pass
`uncertain_note_changes_preserved` and `invalid_symbol_rejected`. The build has 17 warnings in the
same optional collection/import, platform and deprecation categories as v0.1.07; required checks pass.

Local Room 335 full-file (252.6098866 seconds) and 30–90-second workflows pass progress/cancellation,
unchanged source and edit/reopen/export checks for both methods. Full CQT/FFT coverage is 0.4322 /
0.4323, with 550 / 358 events and no output truncation. Excerpt coverage is 0.4809 / 0.5051.
These operational measures are not annotated song accuracy or a method ranking. Never upload or
package the sample, exports or private paths. No real UI, audible output, physical printing,
clean-machine or CUDA validation is claimed. GUI font requests remain Malgun Gothic / Arial Narrow;
the bundled PDF font and native ABI 2 remain unchanged. No dependency or inference model was added.

Deferred updater issue: a damaged installed version is rejected safely, but downloading that same
version does not repair its existing cache directory and can repeat. Keep the safe fallback intact.
Recovery is the original EXE with `--skip-update`, or a complete verified newer ZIP extracted into a
separate folder; preserve settings, results and old releases. Do not claim automated cache repair or
post-launch health rollback. This patch does not change the updater trust boundary.

Exact-ZIP verification, production-updater installation/offline reuse and public asset byte hashes
are accepted. Preserve all existing tags/assets and the QA snapshot. Subsequent patches use v0.1.09.

이번 패치는 미확정 관측음 보존, 마디 이동, 녹음 종료·재시작 상태, 잘못된 JSON의 사전 거부를
보완합니다. 소스·실행파일·ZIP·업데이트 설치·게시·공개 파일 검증을 완료했습니다. 전체 음원 분석과
CQT/FFT·분수/sus/확장화음·수동 수정·믹서·16마디 PDF를 유지하며 실제 곡 정답률 향상을
주장하지 않습니다. 아래 과거 계약·날짜·해시는 역사로 보존합니다.

## Archived v0.1.07 handoff

## Current v0.1.07 / 현행 — 2026-11-05 KST

Published at 2026-11-04 21:49:33 Asia/Seoul:
[v0.1.07 developer prerelease](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.07).
The immutable tag points to `e8142f80151d5d92b05bc6c3e5c091934e63a093`.
Fresh extraction verified 5,479 manifest files and 112 source inputs. Production updater installation
of the exact ZIP, installed hidden EXE diagnostic and offline cache reuse all passed. Unauthenticated
public readback on 2026-11-05 matched all three asset sizes and hashes. Final independent source and
release-consistency reviews completed without a blocker. See BUILD_HISTORY for delivery evidence.
Normal GUI handoff and clean-machine execution remain untested; successful process creation is not
a child-health acknowledgement. Recover from a later runtime failure using the original EXE with
--skip-update. Keep v0.1.06 for rollback; do not replace either published tag or archive.

Source verification passed: guarded433 tests (GUI92 deferred), precision62, harmonics31,
uncertainty32 and trace11. Frozen self-test also passed, including actual ZIP/tamper diagnostic
and CQT harmonic/power controls. [QA_REPORT_v0.1.07.json](QA_REPORT_v0.1.07.json) preserves the
source/frozen acceptance state included in the immutable ZIP; the release receipt and later
BUILD_HISTORY publication record complete those gates. Baseline v0.1.06 is immutable at
`7563242b054065f8893a6c6e344046e188e0b947`.

CQT only: a >=0.45-second power5 evidence region may abstain when an observed root and at
least two fifth-class partials agree with one harmonic series within0.02cents. This is a
conservative identity test, not a frequency-resolution guarantee. Uncertain fits preserve
the original interpretation. Exact just-intonation coincidence can be indistinguishable.
Post-smoothing removes only an already-abstained isolated power candidate when both immediate
observations explicitly rejected that root; other candidates and known labels are retained.
voicing.py and the native ABI are unchanged. Failed noisy-candidate evidence was retained
before the narrow repair; no comparison gate was weakened.

Updater ownership is split between auto_update.py (metadata, integrity, extraction, cache)
and update_startup.py (worker/controller, progress, handoff). app.main invokes it only for
normal frozen Windows startup, before creating a working session. Diagnostics bypass it.
The core never launches a process. Cache directories are installation-specific; original
portable data context and an external Numba cache are passed to the child. Use an argument
list, PyInstaller environment reset and DLL-directory reset for the new runtime.

Release assets must match the fixed repository/name, published numeric version and SHA-256.
Offline cached updates are revalidated. A directory lacking a cache pointer must match a newly
verified archive before activation; its self-declared manifest alone is insufficient.
Recovery uses the original EXE with --skip-update. This unsigned developer channel includes
prereleases and performs no administrator, service or registry changes.

Modulo audit found no random modulo reduction; template scores rotate consistently.
Exact-tie primary ordering is a separate known ambiguity, not calibrated probability.
No new dependencies, model downloads or user audio uploads were introduced.
Subsequent patches advance to v0.1.08; never replace released assets.

## Archived v0.1.06 handoff

## Current v0.1.06 / 현행 — 2026-11-01 KST

Delivery completed at 2026-11-01 16:59:32 Asia/Seoul. Fresh ZIP verification passed with 5,470 files
and 106 source inputs, bound to immutable tag commit `7563242b054065f8893a6c6e344046e188e0b947`.
Unauthenticated readback matched all three published assets. See the newest BUILD_HISTORY record
and [v0.1.06 release](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.06).
Do not replace the tag/assets; subsequent fixes use v0.1.07. The stage descriptions below preserve
the source/frozen acceptance record included in the immutable archive.

Source, local real-file and frozen executable verification passed. Independent archive and publication
remain separate acceptance stages; consult [QA_REPORT_v0.1.06.json](QA_REPORT_v0.1.06.json) and the latest
BUILD_HISTORY entry before claiming delivery. No real-song accuracy measurement is available.

CQT now requires resolved peaks and sufficient per-note evidence before octave folding. A diffuse
profile is rejected before peak picking can make noise appear tonal. Keep the median interpretation
first: the bounded 70th-percentile fallback is considered only when the median contains no observed
pitches. It must not extend a supported chord or complete a sustained dyad with a passing note.
Return `low_signal` directly; its missing optional `observed_pitch_classes` field is valid.

The shared classifier permits an absent perfect fifth only for `7`, `maj7`, `min7`, `9`, `maj9`,
and `min9`. Require root, third and all named extensions; retain strict altered-fifth and bare-triad
requirements. Scalar/vector scores must agree. Never serialize the absent fifth as an observed or
required pitch class. Manual corrections, unknown primary labels and alternatives retain their contracts.

FFT `_independent_pitch_peaks` is exactly the v0.1.05 function. The attempted residual-envelope
low-bass gain was deferred after a resonant single tone plus a weak unrelated tone produced a false
chord. Keep the low-bass fixtures and weak-anchor controls; do not reintroduce that inference or claim
the deferred gain shipped. No new dependency, model, UI or C++ ABI is introduced.

Accepted source evidence against immutable v0.1.05 commit `83e88c10f62f6b174b2f95cf0e68b751a14f4db0`:

- 387 guarded headless tests passed; 92 native GUI cases remain deferred.
- 62 precision cases passed all per-case gates: correct duration 55.743 → 76.117 seconds;
  incorrect duration 29.090243 → 23.116243 seconds; newly correct 14.4 and newly incorrect 0 seconds.
- 32 uncertainty cases passed with zero newly correct/incorrect recognized seconds.
- Eleven trace sequences retained strict duration-weighted symbol agreement `0.9935761046556986`.

The local 252.6098866-second Room 335 file and 30–90 second excerpt passed both methods' progress,
cancellation, unchanged-input, edit/reopen and HTML/PDF checks. Full-file recognized coverage is
CQT `0.4322` (previously `0.4951`) and FFT `0.4323` (previously `0.3587`); excerpt coverage is
`0.4809` and `0.5051`, respectively. More CQT abstention on this file is not proof of better accuracy.
No ground-truth annotation supports an accuracy comparison or ranking of the methods.

These are development fixtures, not independent song annotations. Derive synthetic boundaries from
integer frame counts and keep strict annotation validation. Comparisons must bind their baseline and
unchanged source hashes. Retain failed attempts separately; only accepted matching receipts belong
in a release. Frozen diagnostics must also pass `fft_harmonic_rejection` and `omitted_fifth_reopen`.
Finish hidden runtime, clean-commit archive binding, fresh-extraction and public digest checks before
publication. Preserve v0.1.05 assets and original results for rollback. No playback, visible windows,
hardware exercise or physical printing is part of this run; never package private audio or private paths.

이번 버전은 CQT 근거 판정과 일부 7·9화음의 5도 생략 처리, 조용한 구간 오류를 보완합니다.
FFT 저음 복구 실험은 오인식 때문에 보류했습니다. 합성 시험 수치를 실제 곡 정답률로 표시하지
마세요. 소스 통과와 실행파일·ZIP·게시 완료는 별도 상태이며, 최신 QA와 외부 릴리스 증거로 확인합니다.

## Historical v0.1.05 / 이전 — 2026-10-17 KST

The current/next-version wording and results below are preserved records from that release.

Source and frozen executable checks passed on 2026-10-18. Fresh-archive validation and publication
remain separate release gates, with a source-commit-bound receipt and public asset digest readback.
Both gates passed: v0.1.05 was published at 2026-10-18 23:46:38 KST; unauthenticated readback matched all three assets.
Immutable source/tag commit: `83e88c10f62f6b174b2f95cf0e68b751a14f4db0`. The fresh ZIP has 5,464 manifest files and 101 source inputs.
Use QA_REPORT_v0.1.05.json and the newest BUILD_HISTORY entry for current evidence; older versions below
are historical and must not be reused as proof of this patch. Do not replace the published v0.1.04 tag/assets.

Unknown primary events retain `chord_type='unknown'` and `symbol='?'`. Preserve measured pitch classes
and at most three locally supported alternatives without promoting them to accepted chords.
The optional `evidence.uncertainty_reason` enum is `low_signal`, `insufficient_tonal_evidence`,
`weak_match`, `temporal_instability`, `unobserved_gap`, or `output_limit`; validate it on JSON import.
Missing legacy metadata remains generically unresolved. A quiet signal is not the music-theory label N.C.
Group unresolved evidence locally rather than merging unrelated candidates into one song-wide guess.

CQT retries are bounded: only an unresolved observation with existing candidates may be checked at
0.3/1.0-second widths within the existing harmonic boundaries, reusing the current CQT matrix.
Both widths must agree on the complete root/type/slash symbol already in the primary candidates.
Required tones must be present in the primary observed-note evidence, stronger support gates apply,
and the existing temporal filter still decides acceptance. Similar/clipped widths are not independent
confirmation; no recursive retry, cross-method fallback, or automatic neighboring-chord fill is added.
`reanalysis_recovered` is operational metadata, not a confidence or calibrated probability.
FFT retains candidate/reason metadata but does **not** receive this alternate-length retry pass.

CQT output is bounded to 4096 events. Preserve time coverage and mark limit-induced omissions with
`output_limit`, not silence or weak evidence. Manual corrections remain separate; their effective view
clears stale automatic evidence, while undo/original restoration keeps raw analysis intact.
UI, HTML, PDF, chart normalization and JSON reopen must agree. No fingerings are reintroduced.

Final source checks: 348 guarded headless tests passed in 63.350 seconds; 92 native GUI cases deferred.
The 32-case CQT/FFT comparison passed with zero newly correct and zero newly incorrect recognized seconds.
The eleven-sequence trace corpus retained duration-weighted strict symbol agreement
`0.993576104655699`, unchanged from v0.1.04. These development fixtures do not prove an accuracy gain
or a universal absence of false positives. Room 335 CQT: duration `252.6098866213` seconds,
recognized coverage `0.4951` unchanged, unresolved candidate evidence `2.25` seconds, recovered observations `0`.
The real-file FFT receipt `v105-actual-fft.json` passed: full-file coverage `0.3587` unchanged,
349 events, `113.10` candidate-bearing unknown seconds and `48.91` unknown-without-candidate seconds.
The 30-90 second excerpt has 83 events, `0.4242` coverage, `25.5` candidate and `9.3` empty-unknown seconds.
Progress, cancellation, unchanged source and JSON edit/reopen/HTML/PDF checks passed on both ranges.
Room 335 has no verified chord annotation: runtime, coverage and candidates are operational measures only.
No speedup, real-song accuracy, or guaranteed recovery claim is authorized by these observations.
The Python/NumPy/librosa path and C++ ABI 2 remain; no new dependency or native rewrite is introduced.

Use `tools/verify_headless.py` with warnings as errors; its Tk/Toplevel guard prevents windows.
Only after that receipt passes may a no-screen build use `build.ps1 -SkipTests`; disclose all deferred
native UI tests. Never start playback, a browser or visible app to verify this user's current request.
Check the frozen CQT/FFT workflow and reopened uncertainty exports, then verify a newly extracted ZIP
and public asset digests before changing publication state to complete. Keep private audio and paths out.
The frozen `music_workflow` contract now also requires `uncertainty_reopen_exports`: candidate/reason
metadata must survive validated JSON reopening and HTML/PDF export without promoted primary labels.

미확정은 곡에 코드가 없다는 뜻이 아닙니다. 후보는 아래에 제시하되 본문 `?`를 임의 코드로
바꾸지 마세요. 재검토 후에도 근거가 부족하면 미확정을 유지합니다. 소스 구현과 배포 검증은
별도 단계입니다. 소스·실행파일은 통과했고 ZIP·게시는 외부 릴리스 증거를 확인하세요. 롤백은 보관한 v0.1.04 폴더와
원본 결과를 사용하며, 이후 공개 수정은 v0.1.06으로 진행합니다.

## Historical v0.1.04 / 이전 — 2026-10-11 KST

Use QA_REPORT_v0.1.04.json and the newest BUILD_HISTORY entry; older sections are historical.
CQT uses 0.6-second evidence, 0.05-second observation hops and bounded 120-observation batches.
Phase-safe normalized STFT novelty supplies boundaries only, never replaces CQT pitch evidence.
Keep endpoint observations, duration-weighted emissions, slash-symbol merging and exact tie behavior.
Vectorized templates match the scalar reference; no dependency or C++ ABI change was needed.
Device job retirement belongs in terminal queue handling, not _show_result, which also refreshes saved results.
Idle chords-only permits the modeler selector; tone controls remain inapplicable and active operations lock selection.
tools/verify_headless.py is the no-screen gate: Tk construction is forbidden; 92 native UI cases are deferred.
Use tools/verify_chord_trace.py for annotated synthetic metrics, not real-song accuracy claims.
Use tools/verify_qc_chords.py for private local samples; never upload media, filenames or private paths.
Keep the immutable v0.1.03 archive; it was verified locally but not published by this work.
No database/settings migration is introduced. Rollback uses an untouched older portable folder and saved results.
The v0.1.04 package/publication gates remain separate from source verification; consult current QA status.

코드 전용 분석은 장비와 독립적입니다. 실제 곡 검출 비율과 정답률을 구별하고,
화면 조작 없는 검증을 실제 클릭·배치 검증으로 표현하지 마세요.

## Historical v0.1.03 / 이전 — 2026-10-10 KST

Current evidence: QA_REPORT_v0.1.03.json and newest BUILD_HISTORY entry; sections below are historical.
engine.analyze_file(chord_method='cqt'|'fft') validates before decode. Both use original PCM;
legacy voicing defaults remain unchanged. song_chords normalizes FFT event tuples to mutable lists
at the integration boundary so immediate manual correction/PDF works, not only JSON reopen.
Method metadata is validated and preserved; missing legacy identity stays neutral, never fabricated CQT.
Dark purpose/transport styles and ko/en fonts are tested with real Tk at multiple scales.
Catalog browsing entrypoint is removed, internal device data/recipes remain. No new FFT library or ABI.
Video auto-generated captions informed moving-bass/section-gap regressions, not an accuracy claim.
Use tools/verify_qc_chords.py --method cqt|fft for authorized local samples; public receipts contain
aggregate metrics only. Coverage is not accuracy. Never package private audio or model weights.
Frozen music_workflow now requires fft and method_reopen as well as previous checks.
Next patch after publication: 0.1.04. Rollback uses untouched v0.1.02 assets.

현재 계약은 이 절입니다. CQT/FFT 선택·코드 즉시 수정·내보내기·화면을 함께 검증하고,
분류 점수나 검출 비율을 정답률로 표현하지 마세요. 새 FFT/C++ 재작성은 이번 범위가 아닙니다.

## Historical v0.1.02 / 이전 — 2026-10-09 KST

Use README, QA_REPORT_v0.1.02.json and the newest BUILD_HISTORY entry for current evidence.
Below v0.1.01/v0.0.x facts are historical. Do not overwrite published tags or assets.
QC inventory: 689 official factual entries (318 native, 164 capture, 150 plugin, 57 announced).
Only eligible native devices appear in six curated manual-setup templates; never invent QC knob values.
Chords-only bypasses AI and tone extraction; preserve empty features/recipes across reopening/localization.
Tuning repair passes 12 controlled detuned cases. Room 335 coverage is unchanged, not measured accuracy.
Verify with warnings-as-errors unittest discovery, build.ps1, frozen music_workflow and a fresh ZIP extraction.
tools/verify_qc_chords.py accepts an authorized private source and emits only aggregate diagnostics.
No user audio or weights belong in Git or release assets. Existing C++ ABI 2 is unchanged.
Next published repair version is 0.1.03. Roll back by reopening the preserved v0.1.01 portable folder;
keep old analysis JSONs because new purpose/device types need v0.1.02.

현행 근거는 v0.1.02 QA와 최신 빌드 이력입니다. 아래 이전 릴리스의 검증을 새 검증으로 인용하지 마세요.
코드 정확도·장비별 노브 값·분리 품질 개선은 입증되지 않았으며, 신규 UI와 경로의 동작을 검증합니다.

## Historical handoff / 이전 인수인계 — 2026-10-06 KST

현행 계약은 이 절·README·QA_REPORT_v0.1.01.json·BUILD_HISTORY.md입니다.
아래 v0.0.x 본문은 역사 자료이며 이전 버전 명령·검증·기타 우선 화성 동작은
현행의 증거가 아닙니다. 다음 버그 수정 버전은 0.1.02이며 게시된 자산을 교체하지 않습니다.

This section supersedes the historical v0.0.x text below. Use version 0.1.01,
requirements-dev.txt for tests, and QA_REPORT_v0.1.01.json for current evidence.
Future published fixes advance to 0.1.02; never overwrite released artifacts.

1. Original selected mixture always feeds song_chords.py (real librosa CQT).
   Guitar separation still feeds tone recipes/Reference only. Code symbols retain slash/sus/
   extensions with evidence/candidates, no automatic fingering or separated-audio controls.
2. PlaybackSession/WavPlayer own decoded PCM and output-worker lifetimes. No autoplay.
   Frame-based seek/loop and chart following are not hardware-clock audible synchronization.
3. chord_edits keeps originals immutable. Manual corrections are separate, clear stale acoustic
   scores, persist in JSON, and require explicit source relinking after bounded reopen.
4. StemBank stores six aligned float32 stems on disk, with common headroom. Mixer sessions own
   bank lifetime across play/export/cancel. Mute wins over solo. Export snapshots controls;
   original comparison affects monitoring only. Individual exports ignore fader/mute/solo.
5. chart_pdf exports effective chords as A4 sixteen-bar chart/detail pages with bundled OFL
   Nanum Gothic. Existing output is never overwritten. Explicit preview opens the viewer only.
6. C++ ABI 2 remains for live DSP. Source self-test and frozen self-test must include
   music_workflow.ok (CQT, corrections, PCM/WAV, PDF/font and PortAudio runtime).

Use the README build commands from the source root. build.ps1 checks native parity, all tests,
licenses, PyInstaller, frozen diagnostics, manifest and archive. The ZIP must include the new
modules, requirements-dev.txt, resources/fonts and OFL notice. SciPy/numba/LLVM, libsndfile,
PortAudio and ReportLab must work in the frozen build; source success alone is insufficient.
No user media/model weights/private paths in source, diagnostics or release assets.

Current validation is recorded explicitly in QA; earlier results are not reused.
No reference-annotated real-song accuracy, perceptual separation improvement, audible output,
first download, offline, CUDA, fresh-PC or physical printing claim follows from synthetic tests.
The selected CQT frontend remains heuristic, not Chord AI replication or trained Bayesian analysis.
PDF visual review and hidden Tk tests are separate from live interactive listening.

For rollback, keep original results/audio and use a previous release in a separate folder.
Do not modify old JSON to erase original predictions or migrate caches destructively.
Runtime logs may include user-selected paths: review before sharing.

## Historical v0.0.13 handoff / 이전 인수인계 (현행 지침 아님)

이 문서는 v0.0.13 개발 스냅샷을 다른 Windows PC나 새 개발 세션에서 이어서
작업하기 위한 기준 문서입니다. 소스, `QA_REPORT_v0.0.13.json`과
`BUILD_HISTORY.md`가 상태의 근거이며 빌드 기준일은 2026-10-04 KST입니다.
서명되지 않은 CPU 포터블 개발자 프리릴리스입니다.

This handoff covers the v0.0.13 development snapshot. Source,
`QA_REPORT_v0.0.13.json` and `BUILD_HISTORY.md` define its state.
The build reference date is 2026-10-04 KST. This is an unsigned CPU portable
developer prerelease.

v0.0.13은 `코드·보이싱` 결과에 한 줄 4마디·한 페이지 16마디 차트와 수동
BPM·박 수·첫 강박 보정을 추가합니다. 기존 41종 오디오 화음 후보와 독립
`코드·스케일 사전`은 유지하고 이론상 기타 운지는 38종 × 12근음으로 넓힙니다.
기본 이벤트 상한은 96→4096으로 올리되 이를 정확도 향상 수치로 표현하지 않습니다.
수동 마디 격자·이론상 운지는 검출된 정답 악보나 실제 연주 위치가 아닙니다.
YouTube URL 입력·자동 추출은 없고 권한 있는 로컬 파일·녹음 입력은 유지합니다.

Version 0.0.13 adds four-by-four, 16-bar chart pages to `Chord & voicing`, with
editable BPM, beats per bar and first-downbeat offset. The existing 41-quality
audio vocabulary and independent guide remain. Theoretical standard-EADGBE shapes
cover 38 qualities in all 12 roots. The default event limit rises from 96 to
4,096 to preserve detected changes, not to claim better accuracy. A manual grid
and theoretical fingering are not a detected score or performance. No YouTube URL
input or automatic extraction is provided.

10월 4일 316개 전체 회귀·compileall·소스/EXE 자체 진단을 통과했고, 10월 5일
최종 EXE의 캐시 CPU 모델 전체 곡 처리·취소·원본 보존 및 새 ZIP의 4,503개 파일·
56개 빌드 입력·새 EXE 실행 검사를 통과했습니다. 최종 문서 반영 후 ZIP을 게시 전 재검사합니다.
숨김 코드표 UI도 한·영·960×600/1080×720·120/150% 배율·설정 펼침과 실제 곡의
165개 이벤트/12페이지 보존을 확인했습니다. 정답 채보·수동 화면·청감 검증은 아닙니다.
The October 4 build passed 316 tests, compileall and source/frozen self-tests.
October 5 checks passed cached-CPU full-song processing/cancellation, source
preservation and fresh extraction of 4,503 manifest files with 56 matching build
inputs and a new EXE self-test. Final documents are repackaged and reverified
before publication. Hidden KO/EN chart tests include 960×600/1080×720 at 120/150%
scaling, expanded settings and all 165 actual-input events across 12 pages.
These do not establish transcription accuracy or manual visual/listening quality.

### 이전 v0.0.12 검증 기록 / Historical v0.0.12 validation

10월 2일 자동 테스트 282개(`-W error`)·소스/EXE 자체 진단과 10월 3일 실제
CPU 모델 전체 곡 제거·취소, 새 압축 해제 무결성·EXE 검증을 통과했습니다.
The October 2 build passed 282 tests and source/frozen self-tests. October 3
checks passed real cached-CPU full-song removal, cancellation, fresh-extract
integrity and a new EXE self-test. See `QA_REPORT_v0.0.12.json` and its build-history section.
v0.0.12 합성 비교는 41유형 × 12근음 × 2음색의 984개에서 대표 이름 일치 984개,
v0.0.11 비교본은 480개이며 두 버전 모두 비화음 대조 36개를 거부했습니다.
The v0.0.12 fixed 984-case synthetic comparison matches 984 expected primary labels versus
480 in v0.0.11; both reject all 36 controls. This is not real-song accuracy.
정답 주석 없는 Room 335 실행이나 검출 구간 비율은 채보 정답률이 아닙니다.
An unannotated Room 335 run or its supported-window coverage cannot establish
real-song transcription accuracy. Exact physical guitar fingering remains ambiguous.

GUI 없는 진단은 수동 UI·청감·첫 다운로드·네트워크 차단·CUDA·실제 캡처를
검증했다고 뜻하지 않습니다. 음원·출력·원시 로그·모델 가중치는 공개 산출물에서 제외합니다.
A headless pass does not validate manual UI operation, listening quality, first
download, network-disabled use, CUDA or live capture. User media, output, raw logs
and model weights must not enter public artifacts.

> 게시 전 최종 ZIP을 새로 검사해 manifest·소스·DLL·고지·SHA-256 일치를 확인합니다.
> `ToneMatchTMP-v0.0.13-SHA256SUMS.txt`는 ZIP 해시, `MANIFEST.json`은 내부 파일의 기준입니다.
> Publication requires a fresh final ZIP check. The sibling checksum file covers the ZIP;
> `MANIFEST.json` covers its contents.

---

## 한국어

### 1. 제품 범위와 변하지 않아야 할 계약

- 앱 버전: `0.0.13`
- 대상 장치: Fender Tone Master Pro
- 대상 펌웨어/모델 가이드: `1.8.58` / `Rev. J (2026-07)`
- 플랫폼: 64-bit Windows, Python 3.12 계열
- 입력: 로컬 오디오·영상, Windows PC 재생음/오디오 입력 녹음, 또는 선택한 WASAPI 입력/loopback의 원시 실시간 스펙트럼
- 길이: 최소 3초, 시작 지점부터 최대 20분. 끝 `0`/빈칸은 전체 항목을 뜻하되 20분에서 제한
- 풀믹스: Demucs `htdemucs_6s`로 분리한 guitar stem만 톤 특징·Reference·레시피에 사용; 코드 전용 원본 믹스 화성 참고는 별도 경로
- 기타 단독 파일: 사용자 선택으로 AI 분리 생략
- 악기 제거: 별도 작업 탭에서 Demucs 6-stem 중 1~5개를 제외하고 나머지를 새 44.1 kHz stereo PCM16 WAV 하나로 합산; 원본·기존 출력 비덮어쓰기
- 사전: 음원과 독립적인 세 번째 `코드·스케일 사전` 탭, 41코드·12스케일·장음계/자연단음계 다이어토닉의 12근음 참고
- 마디 차트: 분석 안의 4×4/16마디 표시, 수동 BPM·박 수·첫 강박 상대 초 보정, 미확정·마디 내 변화 보존; 자동 강박 검출 아님
- 출력: 상위 3개 Tone Master Pro 레시피, JSON, 독립형 HTML, 클립보드 텍스트, 코드·보이싱 후보·관측 근거, 레벨 정규화 Reference와 실시간 Current의 6밴드·주파수 차이
- 기기 제어: Tone Master Pro/Pro Control 자동 쓰기 없음. 사용자가 값을 수동 적용
- 네트워크: 오디오 업로드·YouTube URL 입력·추출 없음. 앱이 직접 받는 콘텐츠는 첫 AI 모델뿐이며 이전 `reference_url` 메타데이터는 호환성용으로만 유지

Neural DSP Quad Cortex, Line 6 Helix Family와 예약 장치 슬롯은 UI 확장용이며 현재 레시피 생성은 지원하지 않습니다.

버전 경계는 다음처럼 유지합니다.

- `0.0.02`: 한국어/English 전환, 확장형 장치 선택, 최대 20분 분석, Demucs guitar stem, PC 재생음/오디오 입력 녹음과 취소
- `0.0.03`: 포터블 개발 ZIP과 한·영 인수인계, 로그·빌드 이력 전달, NumPy 기반 코드/보이싱 분석(실험)
- `0.0.04`: 자동/CPU/CUDA 분리 선택, GPU·VRAM·추론 벤치마크 진단, NumPy 네이티브 최적화, 출력 경로별 Amp/Cab 체인 정정
- `0.0.05`: 선택한 WASAPI 입력/loopback의 원시 파형·20 Hz~20 kHz 로그 스펙트럼·RMS/Peak dBFS·중심 주파수, 채널별 FFT power, 4프레임 평활화와 bounded 최신 프레임 전달
- `0.0.06`: 분석한 로컬/분리 guitar PCM의 레벨 정규화 Reference 저장, 기존 실시간 모니터를 Current로 재사용, 6밴드와 주파수별 `Δ(Current−Reference)` 비교, 수치 진행률·경과 시간·실제 다운로드/내부 블록 진행, 콘솔 없는 출력 오류와 모델 오류 안내 수정
- `0.0.07`: 코드 후보의 반복 근거·잡음·배음·역상 처리 보완, 약한 기타 stem의 원본 믹스 화성 참고, 출처·원본 시각·미확정·진단 표시, 작은 작업 영역과 완료 상태 UI 보완
- `0.0.08`: 실시간 PCM 누적·채널별 FFT·4프레임 평활화의 C++17 엔진, C ABI 1·ctypes 브리지, 실제 백엔드와 NumPy 폴백
- `0.0.09`: 톤 분석/악기 제거 작업 탭과 선택 악기 제거 WAV 저장, C ABI 2 float32 직접 입력과 float64 경로 유지, 엔진 입력/완성 창/잔여 frame 진단, 실시간 DSP push ms 표시
- `0.0.10`: 새 악기 제거 입력의 상태 초기화, 끊어진 출력 링크 보호, 기타 분리의 잘린 WAV 검사·정리, 실제 모델 제거·취소·진행률·원본 보존용 GUI 없는 진단·임시 음원 정리·경로 비공개 JSON
- `0.0.11`: 코드·보이싱 후보와 관측 근거·대안 표시 보완, 분석 입력과 무관한 참고용 YouTube UI 제거
- `0.0.12`: 오디오 코드 41종, 코드·스케일 사전, 12근음의 건반·도수·음이름, 12스케일 및 장음계·자연단음계 다이어토닉 3·7화음
- `0.0.13`: 4×4/16마디 코드 차트, 수동 격자 보정·JSON 설정 저장, 38종 × 12근음 이론상 기타 운지, 기본 4,096개 이벤트 보존과 채보 알고리즘 조사

v0.0.03에서 도입된 보이싱 결과는 톤 레시피와 별도의 참고 진단입니다. 완전한 다성음 채보, 타브 생성 또는 연주 정확도 판정으로 표현하지 않습니다.

### v0.0.13 마디 차트·기타 운지·연구 계약

- `chord_chart.py`는 오디오 재분석 없이 이벤트를 4마디씩 4줄로 나누는 순수
  표시 모델입니다. 일정 템포·박 수·첫 강박을 자동 검출하거나 코드 시각을
  양자화하지 않습니다. 마디 안의 모든 변화, 공백/미확정, 못갖춘 앞부분을 보존합니다.
- 기존 `features.bpm`이 20~300이면 초깃값으로 쓰고 아니면 120입니다. 기본
  박 수는 4, 첫 강박은 분석 구간 기준 0초입니다. 원본 시작 30초에서 첫 강박
  2초는 원본 32초입니다. 곡 중간의 템포·박자 변화는 자동 추적하지 않습니다.
- UI 적용값은 결과 JSON의 `chord_chart_settings`에 보존합니다. HTML과
  클립보드는 기존 전체 상세 타임라인이며 16마디 페이지 내보내기가 아닙니다.
- 기존 6종 E/A형과 `guitar_shapes.py`의 추가 32종 탐색을 합쳐 38종 × 12근음의
  완전 구성음 후보를 지원합니다. 표준 EADGBE, 프렛 0~15, 양의 프렛 max−min≤3,
  대략 네 손가락/바레 제한입니다. 반환은 `detected: false`이며 실제 손가락
  번호나 편안함을 보장하지 않습니다. 7개 구성음의 13·maj13·min13은 6현에 모두
  넣을 수 없어 완전 운지가 비어 있지만 오디오·건반 사전에서는 계속 지원합니다.
- `original_mix`에서는 기타 운지와 기타 저음/역위 주장을 계속 숨깁니다.
  41종 화음은 실제 오디오 후보에 연결되어 있지만 악기별 전용 채보 모델은 아닙니다.
- `analyze_voicings` 기본 상한 96→4096은 이미 검출된 이벤트 보존입니다.
  명시적 상한·잘림 진단은 유지하고 이벤트 수·근거 비율을 정답률로 부르지 않습니다.
- NNLS/Chordino나 새 신경망을 통합하지 않았습니다. 조사한 알고리즘·라이선스·
  독립 정답 기반 평가 계획은 [TRANSCRIPTION_RESEARCH_KO.md](TRANSCRIPTION_RESEARCH_KO.md)를
  확인하며 연구 후보를 구현 완료 기능으로 표시하지 않습니다.

### v0.0.12 도입 코드·스케일 사전과 확장 코드 계약 · 현행 유지

세 번째 바깥 `코드·스케일 사전` 탭은 음원 없이 근음·분류·유형을 선택하고
구성음·도수·건반도를 살펴보는 읽기 전용 기능입니다. 오디오 코드 결과 탭의
미확정 구간을 채우거나 톤 특징·Reference·레시피를 바꾸지 않습니다.

- 41코드 × 12근음 = 492개 이론 코드입니다. 기존 20종에 7sus2, 11·maj11·min11,
  13·maj13·min13, minmaj7·minmaj9, 6add9·min6add9, 7b5·7sharp5·7b9·7sharp9·
  7sharp11·7b13, maj7sharp5·maj7sharp11, add11·minadd11을 추가합니다.
- 12스케일 × 12근음 = 144개 음계입니다. major/Ionian, natural minor/Aeolian,
  major/minor pentatonic, harmonic minor, ascending melodic minor, Dorian,
  Phrygian, Lydian, Mixolydian, Locrian, six-note minor blues를 포함합니다.
  펜타토닉은 코드 유형이 아니라 음계이며 사전은 스케일 자동 검출기가 아닙니다.
- 장음계·자연단음계는 각 도수의 3화음·7화음을 보여 줍니다. 모든 근음에서 총
  336개 화음 관계입니다. 자연단음계 v는 단3화음이며 화성단음계 V로 대체하지 않습니다.
- C♯ 장음계의 E♯·B♯, E♭ 자연단음계의 C♭처럼 이론적 철자를 유지합니다.
  감7화음의 ♭♭7도 보존하고 9·11·13도는 14·17·21 반음으로 상위 옥타브에 표시합니다.
  이는 기본 배치 예시이며 실제 역위·생략음·기타 운지의 검출 결과가 아닙니다.
- `harmony_reference.py`의 `*_options`와 `get_*_reference`는 한국어·영어
  JSON 호환 사전을 반환합니다. 코드 구성음은 `voicing.CHORD_INTERVALS`와
  일치해야 하며 반환된 목록 수정이 공유 정의를 바꾸지 않아야 합니다.
- 6/9의 내부 슬래시를 slash-bass로 잘못 제거하지 않습니다. 근거 점수·확장음
  표시는 기존 불확실성 경계를 유지하며 실제 곡 정확도는 독립적 정답과 별도로 평가합니다.
- 참고: [펜타토닉](https://hub.yamaha.com/guitars/g-how-to/a-guitarists-guide-to-major-and-minor-pentatonic-scales/),
  [단음계](https://musictheory.pugetsound.edu/mt21c/MinorScales.html),
  [다이어토닉 7화음](https://musictheory.pugetsound.edu/mt21c/RomanNumeralsOfDiatonicSeventhChords.html).

### v0.0.11 코드·보이싱과 입력 경계 · 역사 기록

아래 20유형·480개 비교와 Room 335 수치는 v0.0.11 당시 기록이며 현행 검증이 아닙니다.

템플릿은 9→20종으로 확장했고 작은 코드에 유리했던 점수를 구성음 설명력과
복잡도 비용으로 바꿨습니다. C6/Am7 같은 동음 구성 해석을 대안으로 노출하고
검출음·해석음·역위 구간을 구분합니다. `alternatives`와 `evidence`는 v1 스키마의
추가 필드이며 구형 결과의 템플릿 음을 관측음으로 다시 이름 붙이지 않습니다.
480개 고정 합성 비교는 대표 이름 186→480개 일치, 비화음 등 36개 거부입니다.
실제 Room 335는 약한 기타 stem 때문에 원본 믹스 참고를 선택했고 근거 창은
68/421(16.15%)로 미확정이 많습니다. 검출 구간의 정답률은 측정하지 않았습니다.

코드 근거 점수는 보정된 정확도 확률이 아니며 대안 후보는 모호함을 드러내기 위한
정보입니다. 원본 믹스에서는 기타 운지·저음/역위 등을 확정하지 않습니다.
`실험` 표기 제거는 정확한 채보 보증이 아니며 실제 곡 정확도에는 독립적인
시간 정렬 정답과 평가 기준이 필요합니다.
YouTube 참고 URL UI를 제거하고 로컬 파일·권한 있는 녹음 입력을 유지합니다.
저작권 허가와 플랫폼 조건은 별개입니다.
[YouTube 이용약관](https://www.youtube.com/static?template=terms)과
[API 개발자 정책](https://developers.google.com/youtube/terms/developer-policies)의
다운로드·오디오 분리 제한을 우회하는 통합 기능을 추가하지 않습니다.
이전 `reference_url` 엔진 인자·리포트는 호환성용 메타데이터이며 다운로드 경로가
아닙니다. 녹음을 사이트 다운로드 제한의 우회 방법으로 안내하지 않습니다.

### 2. 현재 처리 흐름

톤 특징과 레시피 생성은 기존 흐름을 유지하며, v0.0.07의 원본 믹스 참고는 코드 진단에만 분기합니다.

```text
[로컬 오디오/영상]
          또는
[SoundCard + WASAPI loopback/오디오 입력 → 임시 44.1 kHz PCM16 WAV]
          ↓
[FFmpeg: 선택 구간, 최대 20분]
          ↓
[auto/CPU/CUDA 결정 → 풀믹스이면 Demucs htdemucs_6s → 30초 외부 조각별 guitar stem]
          ↓
[22.05 kHz 분석 PCM → NumPy 네이티브 DSP 특징 + Reference 스펙트럼 + 코드/보이싱 근거]
          ↓
[픽업·출력 보정 → 18개 템플릿 매칭 → 경로별 Amp/Cab을 갖춘 TMP 레시피 3개]
          ↓
[GUI / JSON / HTML / 텍스트]
```

AI 분리용 혼합 WAV와 guitar stem은 `TemporaryDirectory` 안에서 만들어지고 분석 후 삭제됩니다. 작업 체크포인트나 중간 stem 불러오기는 구현돼 있지 않으므로 취소·오류·PC 이동 후에는 분석을 처음부터 다시 실행해야 합니다. 재사용되는 것은 완전히 다운로드된 AI 모델 캐시뿐입니다.

코드 근거가 부족하거나 분리 기타가 매우 약하면 `engine._analyze_chord_sources`가 원본의 동일 선택 구간을 별도로 디코딩해 화성 후보를 비교할 수 있습니다. 그 결과가 선택되어도 위 도식의 톤 특징·Reference·픽업 보정·레시피 입력은 원래 기타 PCM 그대로입니다. 톤 분석이 불가능한 무음은 계속 오류이며, 매우 약하지만 분석 가능한 stem은 경고와 함께 구분합니다.

v0.0.06의 분석 진행 표시는 전체 단계 가중 %와 경과 `mm:ss`를 개발자 옵션 없이 보여줍니다. 경과 시간 확인은 250 ms Tk 타이머이며 진행률은 실제 처리 콜백에서만 바뀝니다. 전체 %는 디코딩·모델 준비·분리·DSP·결과 조립에 배정한 단계 값으로, 남은 실행 시간의 비율이나 ETA가 아닙니다. 모델 다운로드는 수신 바이트와 총량을 알 때의 파일 %를, 분리는 30초 외부 조각 안의 Demucs 내부 완료 블록을 기준으로 환산한 음원 처리 초를 표시합니다. 추론 도중 시간만으로 %를 올리지 않으며 다운로드 콜백이나 내부 블록 경계에서 취소를 확인하므로 현재 블록·네트워크 대기 중에는 반영이 늦어질 수 있습니다. 완료·오류·취소 후 마지막 수치와 경과 시간을 보존합니다.

v0.0.05 실시간 스펙트럼은 위 경로와 분리되어 있습니다.

```text
[선택한 WASAPI 오디오 입력 또는 PC 재생음 loopback]
          ↓ 44.1 kHz · 2채널 · 2,048-frame 블록(초당 약 21.5개)
[채널별 Hann FFT power → 채널 평균 → 20 Hz~20 kHz bin]
          ↓
[최근 4프레임 선형 power 평활화 · 최신 파형 · RMS/Peak dBFS · 중심 주파수]
          ↓
[용량 1 bounded 최신 프레임 큐]
          ↓ Tk UI 50 ms polling(약 20 Hz)
[파형 / 로그 스펙트럼 / 수치]
```

이 신호는 선택 장치의 원시 입력입니다. Demucs, 파일용 DSP 특징, 템플릿 매칭이나 레시피 생성에 연결되지 않습니다.

v0.0.06 Reference Compare는 두 기존 경로를 다음처럼 결합합니다.

```text
[최종 분석 PCM → 활성 프레임의 채널별 FFT power → 전체 레벨 정규화 Reference]
          ↓ 분석 결과에 저장
[6밴드 Reference | Current | Δ 표 + 0 dB 중심 주파수 차이 그래프]
          ↑ 공통 주파수 그리드 보간 · Current 전체 power 정규화
[v0.0.05 bounded 큐의 최신 실시간 SpectrumFrame]
```

Current용 두 번째 장치 스트림을 만들지 않습니다. Δ 부호는 항상 `Current−Reference`이며,
입력 게인이 아니라 정규화된 톤 형상을 비교합니다. 이 값은 통계적 정확도 또는 Match %가
아니며, 자동 EQ/TMP 파라미터나 프리셋 쓰기로 연결하지 않습니다.

### 3. 모듈 지도

| 파일 | 책임 |
|---|---|
| `app.py` | Tkinter 톤 분석/악기 제거 작업 탭, 언어/장치/입력·연산 선택, 비동기 GPU/VRAM 진단, 녹음·분석·제거·스펙트럼 작업 스레드, 수치 진행률·경과 시간, 콘솔 없는 출력 보호, Canvas 표시, 취소, 내보내기, 자체 진단 |
| `engine.py` | 최대 20분 FFmpeg 디코딩, DSP 특징, AI 분리 호출, 템플릿 매칭, 출력 경로별 Amp/Cab과 결과 구조 |
| `separator.py` | Demucs/PyTorch 자동/CPU/CUDA 선택·폴백, 명시 safetensors 캐시 우선 로더와 실제 다운로드/내부 블록 진행, 원인별 모델 오류, GPU/VRAM 진단, 추론 벤치마크, 30초 외부 조각별 guitar stem 생성과 선택 stem 배열 콜백 |
| `stem_diagnostics.py` | CPU·완전한 로컬 모델 캐시 전용 실제 제거·취소 진단, 경로·소스 해시 제외 JSON, 임시 WAV 검사·정리 |
| `stem_removal.py` | 제거/유지 파트와 입력 검증, FFmpeg 디코딩, 남길 stem 합산·전역 peak 검사, 원자적 비덮어쓰기 PCM16 WAV 저장, 취소·임시 파일 정리 |
| `native_dsp.py`, `native/tonematch_dsp.cpp`, `.h` | C ABI 2 float32/float64 실시간 PCM·FFT·평활화 엔진, 실제 C++/NumPy 선택과 입력/완성 창/잔여 frame 카운터 |
| `recorder.py` | SoundCard 기반 WASAPI loopback·오디오 입력 목록, PCM16 녹음과 실시간 2,048-frame float32 블록 전달 |
| `spectrum.py` | 입력 정규화, 채널별 FFT power, 20 Hz~20 kHz 스펙트럼·dBFS·중심 주파수 계산과 4프레임 평활화 |
| `reference_compare.py` | 분석 PCM의 레벨 정규화 Reference 프로필, 6밴드 집계, 실시간 Current 보간과 `Δ(Current−Reference)` 계산 |
| `harmony_reference.py` | 41코드·12스케일의 이론 도수·음이름과 장음계/자연단음계 다이어토닉, 12근음 건반 사전 자료(음원 분석과 독립) |
| `chord_chart.py` | 수동 격자의 4×4/16마디 표시 모델, 모든 변화·미확정·앞부분·원본 시각 보존 |
| `guitar_shapes.py` | 완전 구성음·프렛 범위·바레 근사 제한을 지키는 표준 기타 이론 운지 탐색 |
| `voicing.py` | 캐시와 NumPy 벡터 연산 기반 피치 클래스·코드/대안 후보·저음/음역 근거 추정(톤 매칭과 분리) |
| `catalog.py` | 앱/펌웨어 버전, 변경 기록, 18개 TMP 톤 템플릿 |
| `i18n.py` | 한국어/영어 UI·오류·진행 문자열과 안정적인 선택 코드 변환 |
| `devices.py` | 멀티이펙터 프로필, 지원 여부와 언어별 표시 |
| `report.py` | 언어별 텍스트/HTML 결과 |
| `debug_info.py` | 처리 블록, 진행률 매핑과 EXE 내 클릭형 소스 뷰 |
| `tests/` | DSP, 다국어, 스펙트럼·녹음 스트림·Tk 표시, 개발자 모드와 패키지 회귀 테스트 |
| `ToneMatchTMP.spec` | PyInstaller 데이터·바이너리·숨은 import·버전 리소스 |
| `build.ps1` | 테스트 후 깨끗한 PyInstaller 빌드 |

`DEVELOPMENT_KO.md`는 v0.0.13 구현 구조 요약이고, `FUNCTION_REFERENCE_KO.md`는 배포 소스의 모든 함수와 한국어 docstring을 자동 색인합니다. 새 PC 재구성과 릴리스 판정은 이 문서를 우선합니다.

#### v0.0.03 도입 코드/보이싱 API와 v0.0.07 도입 계약(현행 유지)

- 공개 API: `analyze_voicings(samples, sample_rate, ...)`와 `voicing_analysis_dict(analysis)`; 튜닝 기준과 이벤트 상한 인자는 소스 시그니처를 기준으로 확인
- 입력: 기본은 엔진이 준비한 22.05 kHz 기타 분석 버퍼. 원본 화성 참고는 별도 동일 구간 PCM이며 출처를 반드시 보존
- 방법: 채널별 스펙트럼으로 역상 상쇄 방지, 독립 피치 피크·잡음/배음 억제, 12-bin pitch class/chroma, 제한된 템플릿과 반복되는 시간 근거
- 출력: 시간 이벤트별 `root_pc`, `chord_type`, 피치 클래스와 0~1 근거 신뢰도; 기타 소스만 `bass_pc`, 음역·간격·운지 후보 제공
- 안정 코드: core에는 C/도 같은 번역 문자열보다 `root_pc=0..11`과 `major/minor/power5/.../unknown`을 저장
- 보수 정책: 3도가 없으면 장·단조를 추측하지 않고 `power5`/`unknown` 처리. 임계값이나 1·2위 점수 차가 작으면 `unknown`
- 금지 표현: string/fret/open/barre shape, 확정 타브, 완전 채보. 같은 음높이 집합에서 물리적 운지는 유일하게 복원되지 않음
- 결정론: 후보 동점 정렬과 반올림 규칙을 고정하고 같은 입력의 JSON이 매번 같아야 함

바깥 `tonematch-tmp-recipe/v1` 결과의 `chord_voicing` 필드가 독립 `tonematch-voicing/v1` 객체를 담습니다. 이후 필드 의미를 깨는 변경은 보이싱 스키마 버전과 바깥 스키마 호환성을 함께 검토합니다.

v0.0.07은 `analysis_source`를 `guitar_stem`/`provided_audio`/`original_mix`로 구분합니다. `original_mix`는 건반·베이스 등도 포함한 화성 참고이므로 기타 운지, 최저음·역위, 음역·간격과 slash-bass 표시를 제거합니다. JSON에 `source_start_seconds`, 미확정 이벤트, 활성/근거 프레임·신호 레벨 진단과 보조 분석 선택 이유를 남기고 GUI/HTML은 원본 파일 시각으로 표시합니다. `i18n.voicing_context_lines`의 공통 한국어·영어 안내를 사용하고 HTML 이스케이프를 유지합니다. 후보가 없으면 이유와 구간 선택 안내를 제공하며 코드 정답률·위쪽 톤 매칭 %와 혼동하지 않습니다. 원본 재분석의 예상 가능한 실패는 기타 결과를 유지하되 취소는 전파해야 합니다.

화면은 Windows 작업 영역을 고려해 시작 크기를 정하고, 입력 폼과 하단 분석 영역을 분리합니다. 긴 완료/오류 문구는 높이가 제한된 스크롤 Text에서 표시하고 결과 제목과 동작 버튼을 별도 행에 배치합니다. 폼의 실제 내용 높이로 스크롤 범위를 제한하여 작은 창에서 아래로 밀리는 문제를 방지합니다. 숨긴 Tk 배치 테스트와 실제 EXE 시각 확인을 각각 기록하세요.

#### v0.0.04 연산·Amp/Cab 계약

- `auto`는 CUDA 가용성을 런타임에 확인해 CUDA 또는 CPU를 선택하고, CUDA가 없으면 CPU로 폴백합니다. 명시적 `cuda` 요청을 임의로 CPU 결과로 바꾸지 않습니다.
- 진단은 CUDA 빌드, GPU 이름·연산 능력, 총/여유 VRAM을 표시하고 분석 결과에는 실제 장치, 전체/조각별 추론 시간, 실시간 배수와 최대 GPU 메모리를 남깁니다.
- 포터블 EXE는 CPU 런타임을 포함합니다. `requirements-cuda126.txt`와 `enable_cuda.ps1`은 호환 NVIDIA PC에서만 사용하는 별도 소스 개발 경로입니다.
- 이번 릴리스 PC에는 CUDA GPU가 없어 실제 GPU Demucs 추론과 VRAM 값은 하드웨어 검증하지 못했습니다. mock 회귀 테스트와 CPU 폴백을 실제 GPU 검증으로 표현하지 않습니다.
- FRFR/헤드폰/USB/PA는 Amp Only + Cabinet, 실제 캐비닛용 파워앰프는 Amp Only, 기타 앰프 전면 입력은 Amp/Cab 없음입니다. FRFR Cabinet의 로우/하이 컷을 별도 EQ로 중복하지 않습니다.
- Python은 UI·AI·레시피 기준 구현입니다. C++은 후속 실시간 오디오 콜백, 링 버퍼, FFT와 ASIO 경계로 한정할 계획이며 v0.0.04에는 구현되지 않았습니다.

#### v0.0.05 실시간 스펙트럼 계약

- 선택한 `soundcard` WASAPI 오디오 입력 또는 PC 재생음 loopback을 공유 모드로 열며, 다른 장치의 신호를 자동 합성하거나 바꾸지 않습니다.
- 캡처는 44.1 kHz, 2채널, 2,048-frame 블록이므로 이론상 초당 약 21.5개 블록입니다. UI는 별도로 50 ms마다 bounded 큐를 poll해 약 20 Hz로 최신 프레임을 그립니다.
- 파형은 최신 블록의 채널 평균입니다. 스펙트럼은 좌우 역상 성분이 사라지지 않도록 채널별 Hann-window FFT power를 계산한 뒤 채널 power를 평균하고 20 Hz~20 kHz 로그 축에 표시합니다.
- 스펙트럼과 RMS는 최근 4프레임의 선형 power 평균, Peak는 같은 창의 최댓값, 중심 주파수는 평활화된 power의 가중중심입니다. 무음·NaN·무한대는 유한한 표시값으로 정규화합니다.
- 작업 스레드와 UI 사이의 `Queue(maxsize=1)`는 이전 화면 프레임을 최신값으로 교체합니다. 세션 ID와 중지 이벤트로 종료 뒤 낡은 프레임을 무시하고, 화면에는 마지막 정상 프레임을 유지합니다.
- 스펙트럼 실행은 녹음, 파일/AI 분석, 하드웨어 재검사와 언어 UI 재구성과 상호 배타적입니다.
- 이것은 원시 입력 시각화이며 Demucs 기타 분리, `ToneFeatures`, 코드/보이싱, 템플릿 매칭이나 레시피 출력과 연결되지 않습니다.
- v0.0.05의 DSP는 Python/NumPy 기준 구현이며 v0.0.08에서 PCM/FFT/평활화를 C++ 우선 경로로 분리합니다. SoundCard/WASAPI 공유 모드 캡처는 유지하므로 C++ 장치 콜백, ASIO, WASAPI Exclusive 또는 하드 실시간 엔진을 구현하거나 검증했다고 표현하지 않습니다.

#### v0.0.06 Reference Compare 계약

- Reference는 `engine.analyze_file`이 실제 분석한 신호에서 생성합니다. 풀믹스는 분리된 guitar stem, 분리 생략은 디코딩한 로컬/녹음 PCM입니다. v0.0.11부터 URL 입력·브라우저 버튼이 없으며 과거 `reference_url`은 호환성용 출처 메타데이터로만 유지합니다.
- 긴 신호의 제한된 활성 프레임에서 채널별 Hann FFT power를 누적하고 전체 power를 정규화한 안정적인 프로필을 분석 결과에 저장합니다.
- Current는 새 캡처가 아니라 기존 Live Spectrum의 최신 프레임이며, 샘플레이트가 다르면 Reference 그리드에 보간한 뒤 별도로 전체 power를 정규화합니다.
- 고정 대역은 Low, Low Mid, Mid, Presence, Treble, Air입니다. 표와 차이 그래프의 Δ는 항상 `Current−Reference`이고, 양수는 Current가 더 강함을 뜻합니다.
- 무음·NaN·무한대와 공통 나이퀴스트 밖을 안전하게 처리하고 Reference가 없을 때 비교 결과를 꾸며내지 않습니다.
- 실시간 Brightness·Body·Gain·Compression·Ambience·Match % 미터, 자동 EQ/TMP 추천·적용, 기기 프리셋 쓰기, C++/ASIO/WASAPI Exclusive는 v0.0.06 범위가 아닙니다.

#### v0.0.10 안정성·GUI 없는 진단 계약

- 새 악기 제거 입력을 선택하면 이전 결과·진행률·경과 상태를 지웁니다.
- 끊어진 출력 심볼릭 링크도 기존 항목으로 처리해 기본 이름 선택과 UI 검증이
  저장 계층의 비덮어쓰기 계약과 일치하게 합니다.
- 기타 분리는 WAV 헤더보다 짧은 PCM payload를 오류로 처리하고 중간 파일을 정리합니다.
- `--stem-self-test-source PATH --stem-self-test-output JSON`은 GUI 없이
  실제 모델로 CPU 기타+피아노 제거를 실행합니다. 일반 `--self-test-output`과 별개입니다.
- `--stem-self-test-seconds 0`(기본값)은 전체 음원(최대 20분)입니다.
  `--stem-self-test-cancel-at PERCENT`는 보고된 진행률에서 취소를 요청하며
  블록·네트워크 대기에 따라 지연될 수 있습니다.
- 진단용 WAV는 임시 폴더에서 검사 뒤 지웁니다. JSON에는 소스·출력 파일명이나
  소스 해시·모델 캐시 경로를 기록하지 않습니다. `stem_diagnostics.py`의
  `tonematch-stem-self-test/v1` 보고서이며 기존 JSON은 덮어쓰지 않습니다.
  완전한 로컬 모델 캐시만 사용하고 없거나 불완전하면 다운로드 없이 실패합니다.
  GUI 없는 실행을 수동 UI·청감 검증으로 부르지 않습니다.

```powershell
& .\ToneMatchTMP-v0.0.13.exe --stem-self-test-source C:\Audio\sample.mp3 --stem-self-test-output .\stem-check-v0.0.13.json
& .\ToneMatchTMP-v0.0.13.exe --stem-self-test-source C:\Audio\sample.mp3 --stem-self-test-output .\stem-cancel-v0.0.13.json --stem-self-test-seconds 31 --stem-self-test-cancel-at 35
```

#### v0.0.09 C++ 입력·진단 계약

- `native_dsp.py`는 번들 DLL의 C ABI 2를 요구합니다. ABI 1 DLL은 명시적 `backend="cpp"`에서 오류이며 `auto`에서는 실제 사유와 함께 NumPy 폴백입니다. 다른 버전의 DLL·브리지를 섞지 않습니다.
- 정렬된 native-endian C-contiguous float32 배열은 `tm_dsp_push_f32`에 전달하며 종전 Python float64 upcast 복사를 생략합니다. float64 `tm_dsp_push`도 유지합니다. 다른 dtype·배치는 정규화가 필요할 수 있습니다.
- 엔진 진단 `input_frames`는 수락된 입력 frame, `completed_windows`는 처리한 완성 FFT 창, `pending_frames`는 미완성 창에 남은 frame입니다. reset은 누적 카운터와 부분 입력을 함께 지웁니다.
- 실시간 화면은 실제 백엔드와 DSP push 처리 시간(ms), 완성 창과 잔여 frame을 표시합니다. 이 시간은 처리 호출 범위이며 캡처·AI·UI 그리기나 오디오 왕복 지연이 아닙니다.
- Python 출력 복사·잠금·SoundCard 공유 캡처는 남아 있습니다. 전체 zero-copy, lock-free, C++ 장치 I/O 또는 하드 실시간 엔진으로 표현하지 않습니다. AI·오프라인 톤·Reference·코드·레시피 변경도 아닙니다.
- 이전 버전의 성능·테스트 수치는 역사로만 유지합니다. ABI 2 실제 실행, float32/float64 parity, 부분 입력·진단·reset·ABI 불일치 회귀와 이번 빌드의 패키지를 별도로 검증합니다.

#### v0.0.09 선택 악기 제거 계약

바깥쪽 `톤 분석`/`악기 제거` 작업 탭에서 기능을 선택합니다. 악기 제거는 로컬
오디오·영상과 새 `.wav` 경로, 시작/끝, 자동/CPU/CUDA, 제거할 1~5개를 받습니다.
선택 코드는 `vocals`, `drums`, `bass`, `guitar`, `piano`, `other`이며 아무것도
선택하지 않거나 6개를 전부 선택하면 실행하지 않습니다. 최소 3초·최대 20분,
끝 `0`/빈칸의 제한 규칙은 파일 분석과 같습니다.

`stem_removal.remove_stems_from_file(...)`는 FFmpeg로 임시 44.1 kHz stereo
PCM16을 디코딩하고 `separator.separate_stem_chunks(...)`로 남길 stem 배열을
조각별 소비합니다. 합산은 float64, 임시 mix는 float32이며 최종 결과는 PCM16입니다.
전체 합산 peak가 1보다 클 때만 `0.999 / peak`를 전 구간에 적용해 클리핑을
방지합니다. 개별 stem 결과 파일은 만들지 않습니다.

완성 WAV를 출력과 같은 폴더에 임시 저장한 뒤 Windows에서 비덮어쓰기
`os.rename`으로 확정합니다. 다른 OS에서는 `os.link`를 사용합니다. 원본·기존
출력 또는 처리 도중 생긴 목적지 파일을 덮어쓰면 안 됩니다. 완료·오류·취소 때
디코딩·mix·partial을 정리하고, 확정 저장 이후 UI 콜백 오류로 성공을 뒤집지 않습니다.

톤 분석과 같은 공식 `htdemucs_6s` 로더·사용자 캐시를 공유하고, 첫 모델 다운로드만
네트워크를 사용합니다. 음원/출력은 로컬에 남깁니다. 진행률은 단계/처리 콜백 기반이며
경과 시간과 구분합니다. 현재 추론 블록이나 네트워크 대기는 취소를 지연시킬 수 있고
중간 체크포인트는 없습니다. 분석·녹음·모니터·하드웨어 검사·언어 재구성과 상호
배타적으로 실행하며 worker는 큐를 통해 Tk 메인 스레드에 결과를 전달합니다.

결과 사전은 별도 `tonematch-tmp-stem-removal/v1` 스키마이며 파트·구간·형식·실제
장치·추론 시간·정규화 정보를 담습니다. 모델의 `piano` 추정은 모든 건반/신스
분류가 아니며 `other`에도 건반 소리가 남을 수 있습니다. 누출·소리 손실·인공음과
위상/어택/잔향 변화가 가능하므로 Logic Pro와 동일한 모델·분리 품질을 주장하지 않습니다.

### 4. 다른 PC에서 개발 환경 재구성

권장 폴더 구조:

```text
C:\ToneMatchTMP-dev\ToneMatchTMP-v0.0.13\
├─ .venv\                 새 PC에서 다시 생성
├─ ToneMatchTMP-v0.0.13.exe
└─ source\                자체 완결된 개발 프로젝트
   ├─ app.py
   ├─ requirements.txt
   ├─ build.ps1
   ├─ resources\             ffmpeg.exe + tonematch_dsp.dll
   ├─ native\                C++ 소스·헤더
   ├─ native_dsp.py
   ├─ tools\build_native.py
   ├─ tests\
   └─ ...
```

`build.ps1`는 프로젝트의 형제 위치인 `..\.venv`를 찾습니다. 압축에 `.venv`가 있더라도 사용하지 마세요. Python 가상환경에는 원래 PC의 절대 경로와 네이티브 바이너리가 들어가므로 새 PC에서 다시 만드는 것이 안전합니다.

```powershell
Set-Location C:\ToneMatchTMP-dev\ToneMatchTMP-v0.0.13
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r .\source\requirements.txt

Set-Location .\source
& ..\.venv\Scripts\python.exe -m unittest discover -s tests -v
& ..\.venv\Scripts\python.exe app.py
```

이 스냅샷을 만든 환경의 핵심 버전은 다음과 같습니다. `requirements.txt`와 최종 빌드 환경도 같은 범위를 고정해야 합니다.

| 구성요소 | 확인 버전 |
|---|---:|
| Python | 3.12.14, x64 |
| NumPy | 2.2.6 |
| PyInstaller | 6.15.0 |
| Demucs | 4.1.0 |
| PyTorch | 2.13.0, CPU 경로 |
| SoundCard | 0.4.5 |
| FFmpeg | 9.0.1 Essentials |

공개 소스 저장소는 `https://github.com/JH-Prime/ToneMatchTMP`입니다. Git clone에는 대용량 `resources\ffmpeg.exe`가 없으므로 포터블 ZIP의 같은 파일을 복사한 뒤 실행·빌드합니다. ZIP을 기준으로 작업한다면 원본 ZIP과 SHA-256을 보존하고 `source` 폴더를 Git 작업 폴더로 사용하세요.

위 표는 포터블 CPU 기준입니다. 호환 NVIDIA PC에서 CUDA 소스 환경을 만들 때는 기본 테스트를 먼저 통과한 뒤 `source`에서 `.\enable_cuda.ps1`을 실행합니다. 이 스크립트는 `requirements-cuda126.txt`에 고정된 PyTorch CUDA 런타임을 설치합니다. 설치 후 `torch.cuda.is_available()`과 앱 성능 진단을 확인하고 전체 테스트·빌드를 다시 수행하세요. NVIDIA 드라이버·GPU·PyTorch 빌드가 호환되지 않으면 CPU 환경으로 돌아가야 합니다.

### 5. 첫 AI 모델 다운로드와 PC 간 캐시 이동

`separator.py`는 `adefossez/HTDemucs-6s`의 `htdemucs_6s` YAML·`safetensors`를 표준 Hugging Face 캐시에 받습니다.

`_load_hf_separator_model`은 각 파일을 `local_files_only=True`로 먼저 확인하고 누락 파일만 공식 저장소에서 받습니다. Demucs의 범용 로더 대신 이 명시 로더를 사용하여 Hugging Face 오류를 숨긴 채 구형 모델 다운로드로 바뀌는 폴백을 제거했습니다. 다운로드용 `tqdm`은 콘솔 출력 없이 실제 바이트를 앱 콜백에 전달합니다. 총량 없는 수신은 바이트만 표시하며 캐시 확인·파일 수신·메모리 로딩을 구분합니다.

`app.py`는 외부 라이브러리 import 전에 `sys.stdout`·`sys.stderr`가 `None`일 때만 안전한 스트림을 연결합니다. 콘솔 없는 EXE의 `'NoneType' object has no attribute 'write'`는 네트워크 상태와 무관한 출력 오류일 수 있으므로 인터넷 미연결로 단정하면 안 됩니다. 모델 준비 예외는 체인을 따라 서버·네트워크, 캐시 권한·디스크, 메모리 부족, 기타 모델·런타임 오류로 나눕니다. 릴리스 검증에서는 단순 자체 진단뿐 아니라 모델 준비를 실제로 실행하는 EXE 분석도 확인하고 그 결과를 `QA_REPORT_v0.0.13.json`과 `BUILD_HISTORY.md`에 남깁니다.

기본 위치:

```text
%USERPROFILE%\.cache\huggingface\hub\models--adefossez--HTDemucs-6s
```

`HF_HOME`을 지정했을 때:

```text
%HF_HOME%\hub\models--adefossez--HTDemucs-6s
```

`HF_HUB_CACHE` 또는 `HUGGINGFACE_HUB_CACHE`를 직접 지정한 경우에는 해당 hub 경로가 우선합니다.

별도 드라이브에 캐시를 둘 예:

```powershell
$env:HF_HOME = "D:\ToneMatchTMP-model-cache"
& .\ToneMatchTMP-v0.0.13.exe
```

다른 PC에서 재다운로드하지 않으려면 모델의 배포 조건을 먼저 확인하고 `models--adefossez--HTDemucs-6s` 전체(`blobs`, `refs`, `snapshots` 포함)를 새 PC의 대응 경로로 복사합니다. 부분 다운로드나 실행 중이던 분석을 다른 PC에서 이어받는 기능은 보장하지 않습니다. 캐시 복사가 불완전하면 지우고 온라인 상태에서 다시 받는 편이 안전합니다.

모델 가중치는 포터블 개발 ZIP에 기본 포함하지 않습니다. 사용자 캐시, 토큰, 프록시 자격 증명도 압축에 넣지 마세요.

### 6. PC 재생음 녹음·실시간 스펙트럼·Reference Compare 점검

- `recorder.py`는 `soundcard.all_microphones(include_loopback=True)`로 입력과 loopback을 함께 열거합니다.
- `PC 재생음`은 실제 브라우저가 출력하는 장치와 같은 loopback 항목을 선택해야 합니다.
- 샘플 형식은 44.1 kHz, 16-bit, stereo이며 3초 미만은 폐기하고 20분에서 제한합니다.
- 알림음과 다른 앱의 소리도 함께 캡처될 수 있습니다.
- DRM·보호 경로 우회나 스트림 다운로드를 구현하지 않습니다.
- 녹음 장치가 없으면 Windows 오디오 드라이버, 출력 장치 활성화와 SoundCard 포함 여부를 확인합니다.
- `실시간 스펙트럼` 탭에서 같은 장치 목록의 입력/loopback을 선택하고 시작·중지가 되는지, 파형과 로그 20 Hz~20 kHz 스펙트럼, RMS/Peak dBFS와 중심 주파수가 바뀌는지 확인합니다.
- 캡처는 2,048-frame 블록(44.1 kHz에서 약 21.5 fps), UI는 50 ms polling(약 20 Hz)입니다. bounded 큐가 최신 프레임 하나만 유지하고 중지 뒤 마지막 화면이 남는지 장시간 점검합니다.
- 스펙트럼 표시가 원시 입력이며 Demucs 분리·레시피 출력과 연결되지 않고, 스펙트럼 실행 중 녹음·분석·하드웨어 재검사·언어 전환이 잠기는지 확인합니다.
- 파일 분석 뒤 Reference가 결과에 생기고 같은 bounded 실시간 프레임이 Current로 표시되는지, 6밴드와 주파수 그래프의 Δ 부호가 `Current−Reference`인지 확인합니다.
- 입력 게인을 바꿔도 전체 레벨 정규화 뒤 톤 형상 차이가 유지되는지, Reference가 없거나 Current가 무음일 때 잘못된 Match %나 자동 EQ 추천을 만들지 않는지 확인합니다.

### 7. 테스트·자체 진단·빌드

```powershell
# 회귀 테스트
& ..\.venv\Scripts\python.exe -m unittest discover -s tests -v

# 소스 자체 진단
& ..\.venv\Scripts\python.exe app.py --self-test-output .\self-test-v0.0.13.json

# 테스트 후 PyInstaller 빌드
.\build.ps1 -ZigPath C:\Tools\zig-0.15.2\zig.exe

# 필요할 때만 테스트를 이미 통과한 동일 소스로 재빌드
.\build.ps1 -ZigPath C:\Tools\zig-0.15.2\zig.exe -SkipTests
```

최종 배포 전에 최소한 다음 수동 검증을 수행합니다.

1. 기타 단독 WAV에서 AI 분리 생략, 모델 다운로드 없이 추천 3개 생성
2. 짧은 풀믹스에서 첫 모델 다운로드, guitar stem 분리와 추천 3개 생성
3. 모델 캐시가 있는 상태에서 네트워크 없이 같은 경로 재실행
4. WASAPI loopback으로 3초 이상 PC 재생음 녹음 후 분석
5. 최대 20분 제한, 끝 `0`/빈칸, 비정상 시간 입력과 취소 동작
6. 한국어↔English 전환 후 UI, 오류, JSON과 HTML 언어 확인
7. 지원하지 않는 장치에서 분석 버튼/오류 처리 확인
8. JSON·HTML 특수문자 이스케이프와 Tone Master Pro 수동 적용 안내 확인
9. 단음, 메이저/마이너 트라이어드, 전위와 무음에서 코드·보이싱 후보·관측 근거·대안 및 낮은 근거 처리 확인
10. 자동/CPU 선택과 CUDA 미지원 폴백, 장치·VRAM 진단과 마지막 분석 벤치마크 표시 확인
11. 세 출력 경로에서 Amp/Cab 포함 규칙, 적용 순서와 Cabinet 컷 비중복 확인
12. CUDA 빌드라면 실제 NVIDIA GPU에서 짧은 분리, CPU 결과 비교, VRAM 회수와 취소 확인
13. EXE `--self-test-output` 결과의 `ok: true` 확인
14. 실제 입력과 loopback 각각에서 실시간 스펙트럼 시작·중지, 파형/로그 스펙트럼/세 수치, 4프레임 평활화와 최신 프레임 bounded 전달 확인
15. 스펙트럼이 원시 입력만 표시하고 Demucs·톤 매칭·레시피에 영향을 주지 않으며 다른 장치 작업과 상호 배타적인지 확인
16. 기타 단독과 Demucs guitar stem 분석 각각에서 Reference 생성·저장, 6밴드 순서와 공통 주파수 그리드 확인
17. 실제 Current 입력에서 표·차이 그래프의 Δ 부호, 전체 레벨 정규화, Reference 없는 상태와 무음 처리 확인
18. 개발자 옵션을 끈 상태에서도 전체 단계 %와 경과 `mm:ss`가 보이고, 처리 콜백이 없는 동안 경과 시간만 갱신되며 완료·오류·취소 후 마지막 표시가 유지되는지 확인
19. 콘솔 없는 포터블 EXE에서 실제 풀믹스 분석을 실행하여 모델 초기화, 캐시 확인 또는 실제 다운로드 수신량, 내부 분리 블록 진행과 추천 3개 완성을 확인. 일반 `--self-test-output` 통과만으로 이 경로를 검증했다고 기록하지 않음
20. 첫 다운로드와 캐시 재사용 결과를 구분해 기록하고, 다운로드 총량 미상·취소·모델 예외 분류 및 `stdout`/`stderr`가 없는 시작 조건은 회귀 테스트 결과와 실제 실행 결과를 구분해 남김
21. 바깥쪽 톤 분석/악기 제거/코드·스케일 사전 탭, 사전의 41/12/2 유형·12근음·다이어토닉 행·상위 옥타브 표시, 한·영 입력·긴 완료 문구·작은 창, 1~5개 선택과 3초/20분 경계, 진행률·취소·작업 상호 배타를 확인
22. 악기 제거의 실제 캐시 모델 실행과 새 PCM16 stereo WAV 완성, 기존 파일/처리 중 생성 파일 비덮어쓰기, 전역 peak 감쇠와 완료/오류/취소 임시 파일 정리를 확인하고 mock·소스·최종 EXE 결과를 구분
23. 코드 차트 4×4/16마디·페이지 이동, BPM·박 수·첫 강박 보정과 범위 오류, 미확정/앞부분/다중 변화 보존, 언어 전환·작은 창·스크롤, 기타 후보와 원본 믹스의 운지 숨김, JSON 설정 저장을 확인. 숨긴 Tk 회귀와 수동 시각 검증은 별도로 기록

### 8. 포터블 개발 ZIP 구성

포함:

- 전체 `*.py` 소스와 `tests`
- `resources\ffmpeg.exe`와 `resources\tonematch_dsp.dll`
- `native\tonematch_dsp.cpp`·헤더, `native_dsp.py`, 네이티브 테스트와 `tools\build_native.py`
- `ToneMatchTMP.spec`, `version_info.txt`, `build.ps1`, `requirements.txt`, `requirements-cuda126.txt`, `enable_cuda.ps1`
- `README_KO.md`, 이 문서, `BUILD_HISTORY.md`와 필요한 개발 문서
- `LICENSE.txt`, `THIRD_PARTY_NOTICES.txt`, `licenses`
- 최종 검증된 자체 진단 JSON; SHA-256 목록은 ZIP 옆 형제 파일로 제공
- 같은 소스에서 빌드한 EXE를 함께 전달할 경우 그 EXE

제외:

- `.venv`, `build`, `dist`, `__pycache__`, Zig 컴파일러·캐시
- Hugging Face/Demucs 모델 캐시와 미완료 다운로드
- 사용자 오디오·영상, 녹음 WAV, 분리 stem, JSON/HTML 개인 결과
- `%TEMP%\ToneMatchTMP-error.log`
- API 키, 토큰, 프록시·계정 정보와 개인 경로가 들어간 설정

대상 파일명은 `ToneMatchTMP-v0.0.13-Windows-x64-Portable-Dev.zip`입니다. EXE·ZIP·자체 진단의 최종 SHA-256은 패키징이 모두 끝난 뒤 형제 파일 `ToneMatchTMP-v0.0.13-SHA256SUMS.txt`와 `BUILD_HISTORY.md`에 기록합니다.

### 9. 릴리스 게이트

v0.0.13에서 다음 개발자가 재확인할 항목입니다. 실제 CUDA GPU, 물리 장치/loopback 실시간 스펙트럼·Reference Compare·녹음과 코드 서명은 이번 릴리스 PC에서 검증되지 않았다면 `BUILD_HISTORY.md`에 그대로 남깁니다.

- 16마디 차트가 수동 격자라고 명시되고 BPM·박 수·첫 강박/원본 오프셋, 미확정·앞부분·모든 변화 보존, JSON 설정 저장과 HTML 상세 타임라인 경계가 맞는지
- 38종 × 12근음 운지의 모든 음이 템플릿과 일치하고 7구성음 13계열은 비어 있으며 원본 믹스에서 운지·역위를 다시 만들어 내지 않는지
- 코드·스케일 사전이 음원 없이 열리고 41/12/2 유형·12근음, 상위 옥타브·도수 철자·다이어토닉 선택이 맞으며 분석 결과와 혼동되지 않는지
- `catalog.APP_VERSION`, 최신 `CHANGELOG`, `version_info.txt`, spec의 EXE 이름과 모든 현재 문서가 `0.0.13`인지
- 실제 C ABI 2 DLL의 float32/float64 수치·분할 입력·카운터/reset·오류 회귀와 ABI 1 거부/자동 폴백을 구분해 확인했는지
- DSP push ms·완성 창·잔여 frame을 한·영/작은 창에서 표시하고 처리 시간을 왕복 지연 또는 전체 곡 AI 가속으로 설명하지 않는지
- spec에 `chord_chart.py`, `guitar_shapes.py`, `harmony_reference.py`, `i18n.py`, `devices.py`, `separator.py`, `stem_removal.py`, `native_dsp.py`, ABI-2 DLL, `recorder.py`, `spectrum.py`, `reference_compare.py`와 필요한 Demucs/PyTorch/SoundCard 런타임이 포함되는지
- 악기 제거의 1~5개 선택, 새 44.1 kHz stereo PCM16 WAV, 비덮어쓰기와 임시 파일 정리·취소를 검증하고 사용자 음원/출력을 공개 산출물에서 제외했는지
- `voicing.py`와 해당 테스트·표시 문자열이 포함되고, 코드 근거 점수가 정답률·톤 추천 신뢰도와 혼동되지 않는지
- `requirements.txt`가 새 의존성을 재현 가능하게 고정하는지
- `THIRD_PARTY_NOTICES.txt`와 `licenses`가 Demucs, PyTorch, SoundCard, Hugging Face 관련 런타임/모델 조건을 반영하는지
- 개발자 소스 뷰가 신규 모듈까지 찾는지
- 전체 자동 테스트와 패키지 자체 진단이 통과하는지
- 콘솔 없는 최종 EXE의 실제 모델 초기화·풀믹스 분석을 별도로 검증하고, 단계 %·경과 시간·다운로드 수신량·내부 분리 블록 표시를 ETA나 가짜 시간 기반 %로 설명하지 않는지
- 첫 다운로드·캐시 재사용·오프라인 검증을 구분해 기록하고, 실제로 수행하지 않은 경로를 mock 테스트나 자체 진단 통과로 대신 검증했다고 표현하지 않는지
- 최종 ZIP에 AI 가중치와 사용자 데이터가 섞이지 않았는지
- CPU 포터블 EXE가 CUDA 런타임을 잘못 포함하지 않고, 별도 CUDA 설치 파일·문서가 소스에 포함되는지
- 자동/CPU/CUDA 상태와 벤치마크가 사실대로 표시되고 GPU 미검증 사실이 릴리스 노트에 남는지
- 세 출력 경로의 Amp/Cab 정책과 적용 단계 회귀 테스트가 통과하는지
- 2,048-frame 캡처, 채널별 FFT power, 20 Hz~20 kHz 필터, 4프레임 평활화, 용량 1 최신 프레임 큐와 50 ms UI polling 회귀가 통과하는지
- 원시 스펙트럼을 Demucs·보이싱·레시피 결과와 연결했다고 잘못 설명하지 않는지, C++ 장치 입출력/ASIO 구현으로 오인할 표현이 없는지
- Reference가 최종 분석 PCM에서 생성되고 Current가 기존 모니터를 재사용하는지, 6밴드·주파수 Δ의 부호와 레벨 정규화가 회귀 테스트를 통과하는지
- Reference Compare를 Match %·실시간 특징 미터·자동 EQ/TMP 추천 또는 C++ 장치 입출력/ASIO로 과장하지 않는지
- 코드의 반복 근거·잡음/배음·역상·미확정 처리와 원본 믹스의 기타 운지/역위 비표시를 확인하고, 원본 화성 참고가 톤·Reference·레시피를 바꾸지 않는지
- 선택 구간의 원본 시각과 출처·진단 안내가 GUI/JSON/한국어·영어 HTML에 일치하고, 작은 작업 영역과 긴 완료 문구에서도 버튼·상태 영역을 사용할 수 있는지
- 다음 패치는 현재 파일·산출물 이름을 `0.0.14`로 올리되 v0.0.13 이하 역사 섹션은 다시 쓰지 않는지

---

## English

### 1. Product contract

- App version: `0.0.13`
- Active target: Fender Tone Master Pro
- Target firmware/model guide: `1.8.58` / `Rev. J (2026-07)`
- Platform: 64-bit Windows with the Python 3.12 line
- Input: local audio/video, recorded Windows playback/audio input, or a raw live spectrum from the selected WASAPI input/loopback
- Range: at least 3 seconds and at most 20 minutes from Start; End `0`/blank means the remainder of the item, capped at 20 minutes
- Full mix: use only the Demucs `htdemucs_6s` guitar stem for tone features, Reference and recipes; optional original-mix harmony assistance is chord-only
- Guitar-only input: user can skip AI separation
- Stem removal: a separate workspace removes one to five of six Demucs estimates and sums the rest into one new 44.1 kHz stereo PCM16 WAV, without overwriting the source or an existing destination
- Guide: independent third `Chord & scale guide` workspace with 41 chords, 12 scales and major/natural-minor diatonic reference in all 12 roots
- Bar chart: four-by-four, 16-bar result pages with manual BPM, beats per bar and relative first-downbeat settings; preserves unknowns and all changes, without automatic downbeat detection
- Output: three Tone Master Pro recipes, JSON, standalone HTML, clipboard text, chord/voicing candidates and observed evidence, and six-band/frequency differences between a normalized Reference and live Current input
- Device control: no automatic write to Tone Master Pro or Pro Control
- Network: no audio upload, YouTube URL input or extraction; the only content fetched directly by the app is the first-use AI model. Legacy `reference_url` metadata remains for compatibility, not fetching

The Quad Cortex, Helix Family, and unnamed device slots are UI extension placeholders and do not currently generate recipes.

Keep the version boundary explicit:

- `0.0.02`: Korean/English switching, extensible device selection, up-to-20-minute analysis, Demucs guitar stem, PC playback/audio-input recording, and cancellation
- `0.0.03`: portable developer archive, bilingual handoff, log/build history, and experimental NumPy chord/voicing analysis
- `0.0.04`: Auto/CPU/CUDA isolation selection, GPU/VRAM/inference diagnostics, native NumPy optimization, and output-route-aware Amp/Cab chains
- `0.0.05`: raw waveform, logarithmic 20 Hz-20 kHz spectrum, RMS/peak dBFS and centroid for the selected WASAPI input/loopback, using per-channel FFT power, four-frame smoothing, and bounded latest-frame delivery
- `0.0.06`: a level-normalized Reference from analyzed local/isolated-guitar PCM, reuse of the existing live monitor as Current, six-band plus frequency-by-frequency delta (Current minus Reference), numeric progress/elapsed time with actual download and internal-block updates, and windowed-output/model-error fixes
- `0.0.07`: repeated chord evidence and noise/harmonic/antiphase handling, original-mix harmony assistance for weak guitar stems, source/offset/unknown/diagnostic display, and small-work-area/completion-status UI adjustments
- `0.0.08`: C++17 live PCM accumulation, per-channel FFT and four-frame smoothing, C ABI 1/ctypes bridge, actual backend display and NumPy fallback
- `0.0.09`: Tone analysis/Stem removal workspaces and selective stem-removal WAV output, C ABI 2 direct float32 input with the float64 path retained, engine input/completed-window/pending-frame diagnostics, and live DSP push time
- `0.0.10`: New-source stem state reset, dangling-output-link protection, truncated guitar-isolation WAV checks/cleanup, and real-model headless removal/cancellation/progress/source-preservation diagnostics with temporary-audio cleanup and path-redacted JSON
- `0.0.11`: Improved chord/voicing candidates, observed evidence and alternatives, with removal of the reference-only YouTube UI
- `0.0.12`: 41 audio chord qualities, independent Chord & scale guide, 12-root piano diagrams/degrees/spellings, 12 scales and major/natural-minor diatonic triads/sevenths
- `0.0.13`: four-by-four/16-bar chord pages, manual grid correction and JSON settings, theoretical guitar shapes for 38 qualities in 12 roots, 4,096-event preservation and transcription research

The voicing output introduced in v0.0.03 is a separate diagnostic aid. Do not present it as complete polyphonic transcription, tablature, or performance grading.

### v0.0.13 chart, guitar-shape and research contract

- `chord_chart.py` builds a pure display model with four bars per row and 16 per
  page. It does not reanalyze audio, detect meter/downbeats or quantize events.
  All within-bar changes, unknowns/gaps and pickup/pre-roll remain represented.
- The existing `features.bpm` is used only as an initial hint when within 20–300;
  otherwise the default is 120. Initial beats per bar is four and first downbeat
  is zero relative to the analyzed segment. Source start 30 plus first downbeat
  2 means original-file second 32. No automatic tempo/meter-change tracking is added.
- Applied settings are stored in result JSON as `chord_chart_settings`. HTML and
  clipboard output remain the full detailed timeline, not paged score exports.
- The six existing E/A families plus 32 additional searched qualities provide
  complete-tone candidates for 38 qualities in all 12 roots. Standard EADGBE,
  frets 0–15, positive-fret max−min≤3 and approximately four fingers/barres bound
  the search. Shapes are `detected: false`, not recovered fingering, finger
  numbers or guaranteed comfort. Seven-tone 13/maj13/min13 cannot fit six strings
  completely, so they have no complete shape; audio and keyboard support remain.
- `original_mix` continues to hide guitar fingering and guitar bass/inversion
  claims. The 41 qualities are used by audio candidate analysis but do not amount
  to separate instrument-specific transcription models.
- The default `analyze_voicings` cap changes from 96 to 4,096 to retain detected
  timeline events. Explicit limits and truncation diagnostics remain; neither
  event counts nor evidence coverage measure correctness.
- No NNLS/Chordino integration or new neural model is bundled. Consult
  [TRANSCRIPTION_RESEARCH_KO.md](TRANSCRIPTION_RESEARCH_KO.md) for the researched
  methods, licensing and independent-ground-truth evaluation plan. Do not
  describe research candidates as implemented functionality.

### Guide and expanded-chord contract introduced in v0.0.12 — retained

The third outer `Chord & scale guide` tab opens without audio. Select a root,
category and type to inspect the keyboard, formula and component notes. It is a
read-only reference: it does not fill unknown audio events, detect keys or scales,
or modify tone features, Reference profiles or recipes.

- 41 qualities × 12 roots provide 492 theoretical chord definitions, adding
  7sus2; 11/maj11/min11; 13/maj13/min13; minmaj7/minmaj9; 6add9/min6add9;
  7b5/7sharp5/7b9/7sharp9/7sharp11/7b13; maj7sharp5/maj7sharp11; add11/minadd11.
- 12 scales × 12 roots provide 144 definitions: major/Ionian, natural
  minor/Aeolian, major/minor pentatonic, harmonic minor, ascending melodic minor,
  Dorian, Phrygian, Lydian, Mixolydian, Locrian and six-note minor blues.
  Pentatonic is a scale rather than a chord quality.
- Major and natural-minor diatonic tables contain seven triads and seven
  sevenths per root: 336 chord relationships overall. Natural-minor v remains
  minor rather than silently becoming the harmonic-minor major V.
- Degree spelling is retained, including E♯/B♯ in C♯ major, C♭ in E♭ natural minor
  and the diminished seventh's ♭♭7. Compound 9/11/13 intervals remain 14/17/21
  semitones. A basic theoretical keyboard layout is not a detected inversion,
  omitted-tone pattern or guitar fingering.
- `harmony_reference.py` exposes localized `*_options` and `get_*_reference`
  functions returning fresh JSON-friendly data. Chord pitch classes must agree
  with `voicing.CHORD_INTERVALS`; returned-data edits must not mutate definitions.
- Preserve the internal slash in 6/9 symbols when removing a slash bass.
  Keep evidence/uncertainty boundaries. Expanded vocabulary or synthetic fixture
  success does not establish real-song accuracy.
- Theory references: [pentatonic](https://hub.yamaha.com/guitars/g-how-to/a-guitarists-guide-to-major-and-minor-pentatonic-scales/),
  [minor scales](https://musictheory.pugetsound.edu/mt21c/MinorScales.html),
  [diatonic sevenths](https://musictheory.pugetsound.edu/mt21c/RomanNumeralsOfDiatonicSeventhChords.html).

### v0.0.11 chord/voicing and input boundaries — historical

The 20-quality/480-case comparison and Room 335 figures below are v0.0.11 history,
not current-build validation.

Templates expand from 9 to 20 qualities. Coverage and a complexity cost replace
the smaller-chord scoring bias. Shared pitch-class readings expose alternatives;
observed/template tones and bass-change intervals remain distinct. The v1 schema
adds optional `alternatives` and `evidence` fields. Legacy template tones must not
be relabeled as observations. A fixed 480-case synthetic comparison matches
186→480 expected primary labels; all 36 nonchord controls are rejected. The actual
Room 335 run selects original-mix harmony because the guitar stem is weak, with
only 68/421 supported windows (16.15%). Many intervals remain unknown; neither
coverage nor successful execution measures transcription accuracy.

Evidence scores are not calibrated correctness probabilities. Alternative candidates
make ambiguity visible; original-mix results do not establish guitar fingering or
inversion. Removing the experimental label is not an accuracy guarantee.
Real-song accuracy needs independent, time-aligned ground truth and an evaluation
protocol. The reference-only YouTube UI is removed; authorized local-file and
recording inputs remain. Copyright permission does not itself override platform
conditions. See the [YouTube Terms](https://www.youtube.com/static?template=terms)
and [API developer policies](https://developers.google.com/youtube/terms/developer-policies).
No integrated downloader or access-restriction bypass is added. Legacy
`reference_url` engine/report metadata remains compatible but is never a fetch
instruction. Recording must not be described as a download-restriction workaround.

### 2. Processing flow

Tone features and recipe generation retain their existing signal flow; v0.0.07 branches original-mix assistance only into chord diagnostics:

```text
local audio/video
       or
SoundCard WASAPI loopback/audio input → temporary 44.1 kHz PCM16 WAV
       ↓
FFmpeg selected range, capped at 20 minutes
       ↓
resolve Auto/CPU/CUDA → Demucs htdemucs_6s for full mixes → guitar stem in outer 30-second chunks
       ↓
22.05 kHz analysis PCM → native NumPy DSP features + Reference spectrum + chord/voicing evidence
       ↓
pickup/output correction → 18-template match → three TMP recipes with route-aware Amp/Cab blocks
       ↓
GUI / JSON / HTML / clipboard text
```

The mixture WAV and guitar stem live in a temporary directory and are removed after analysis. There is no analysis checkpoint or intermediate-stem import. A cancelled or interrupted job must restart from the beginning; only a fully downloaded model cache is reusable.

When the guitar is very weak or has insufficient chord evidence, `engine._analyze_chord_sources` can separately decode the same selected range of the original source for harmony assistance. Selecting that result never replaces the guitar PCM feeding tone features, Reference, pickup correction or recipes. A signal too close to silence for tone analysis still fails; a weak but analyzable stem is distinguished with a warning.

The v0.0.06 analysis display always shows stage-weighted overall percentage and elapsed `mm:ss`, without requiring developer mode. A 250 ms Tk timer refreshes elapsed time; processing callbacks alone advance the percentage. The overall value allocates progress across decoding, model setup, separation, DSP, and result assembly: it is not a time-to-completion fraction or ETA. Downloads report received bytes and file percentage only when the total is known. Isolation reports audio duration derived from completed internal Demucs blocks within the outer 30-second chunks. Time alone never fabricates inference progress. Cancellation is checked at download callbacks and internal block boundaries, so an active block or pending network operation can delay it. Completion, errors, and cancellation retain the last percentage and elapsed time.

The v0.0.05 live spectrum is a separate path:

```text
selected WASAPI audio input or PC-playback loopback
       ↓ 44.1 kHz · two channels · 2,048-frame blocks (about 21.5 capture frames/s)
per-channel Hann FFT power → channel-power average → 20 Hz-20 kHz bins
       ↓
four-frame linear-power smoothing · latest waveform · RMS/peak dBFS · centroid
       ↓
capacity-one bounded latest-frame queue
       ↓ Tk UI polls every 50 ms (about 20 Hz)
waveform / logarithmic spectrum / metrics
```

This is the raw signal from the selected device. It does not enter Demucs, file-analysis DSP features, template matching, or recipe generation.

v0.0.06 joins those existing paths only for display and result metadata:

```text
final analyzed PCM → active-frame per-channel FFT power → normalized Reference
       ↓ stored in the analysis result
six-band Reference | Current | delta table + zero-centered frequency-difference plot
       ↑ common-grid interpolation · separately normalized Current power
latest live SpectrumFrame from the v0.0.05 bounded queue
```

Do not open a second capture session for Current. Delta always means Current minus
Reference and compares normalized tone shape rather than input gain. It is not a
statistical accuracy or Match-percent score, and does not drive automatic EQ/TMP
parameters or preset writing.

The voicing API introduced in v0.0.03 remains `analyze_voicings(samples, sample_rate, ...)` plus `voicing_analysis_dict(analysis)`; consult the source signature for tuning and event-limit parameters. v0.0.07 uses channel-wise spectra, independent pitch peaks, noise/harmonic suppression and repeated temporal support. Insufficient evidence remains unknown. The outer `tonematch-tmp-recipe/v1` result stores the independent `tonematch-voicing/v1` object under `chord_voicing`.

`analysis_source` distinguishes `guitar_stem`, `provided_audio` and `original_mix`. The latter is full-mix harmony assistance, potentially including keyboards and bass, not guitar transcription. Its events remove guitar shapes, bass/inversion, slash bass, register and spacing claims. Guitar-source candidate shapes still carry `detected: false`: audio alone does not uniquely identify physical strings/frets. `source_start_seconds`, unknown intervals, active/reliable frame counts, signal level and fallback-selection metadata are retained. GUI and HTML display original-file times and share Korean/English source/diagnostic guidance through `i18n.voicing_context_lines`; HTML must escape that guidance and event text. Neither chord confidence nor detected coverage is transcription accuracy or the recipe match percentage. Expected optional-fallback failures preserve the primary result, but cancellation must propagate.

The v0.0.07 UI sizes its initial window within the Windows work area. The input form and analysis footer are separate; long completion/error messages use a bounded-height scrollable Text widget. Result titles wrap and actions occupy a separate row. Scroll extents follow actual content height. Record hidden-Tk layout regressions separately from visual checks in the real portable EXE.

The v0.0.04 compute contract uses stable `auto`, `cpu`, and `cuda` codes. Auto mode chooses CUDA when available and otherwise falls back to CPU; an explicit unsupported CUDA request must report the reason instead of silently relabeling a CPU run. Runtime diagnostics include the CUDA build, GPU model/capability, total/free VRAM, resolved device, total/per-chunk inference time, real-time factor, and peak GPU memory. The portable EXE remains CPU-based. `requirements-cuda126.txt` and `enable_cuda.ps1` define a separate source-development path for compatible NVIDIA PCs. No CUDA GPU was available on the release machine, so mock coverage and CPU fallback must not be described as real GPU validation.

Output routes are also contractual: FRFR/headphones/USB/PA use Amp Only plus Cabinet; a power amp feeding a real guitar cabinet uses Amp Only and retains the reference cabinet as comparison metadata; a guitar amp's front input omits both Amp and Cab. Do not duplicate Cabinet low/high cuts as another EQ block. Python remains the UI, AI and offline-analysis reference implementation. v0.0.08 migrates live PCM/FFT/smoothing to C++; device I/O, ASIO and exclusive-mode callbacks remain future work.

The v0.0.05 live-spectrum contract is also explicit. SoundCard opens the selected WASAPI shared-mode input or playback loopback at 44.1 kHz, two channels, and 2,048-frame blocks, yielding about 21.5 capture frames/s. The Tk main thread independently polls a capacity-one latest-frame queue every 50 ms for a visual refresh near 20 Hz. It plots the latest waveform and a logarithmic 20 Hz-20 kHz spectrum, plus RMS/peak dBFS and spectral centroid. FFT power is calculated per channel before channel averaging so antiphase stereo remains visible. Spectrum and RMS use a four-frame linear-power average, peak uses the window maximum, and centroid uses the smoothed power. Session IDs and cancellation events reject stale post-stop frames; the last rendered frame remains visible. Live monitoring is mutually exclusive with recording, file/AI analysis, hardware probing, and language rebuilds.

Do not couple or describe this raw-input visualizer as Demucs isolation, `ToneFeatures`, chord/voicing analysis, template matching, or recipe output. v0.0.08 uses C++ live DSP with a NumPy fallback while retaining Python/SoundCard WASAPI shared-mode capture; it is not a C++ device-I/O callback, ASIO, WASAPI Exclusive, or hard-real-time engine.

The v0.0.06 Reference Compare contract is separate. `engine.analyze_file` builds
Reference from the signal actually analyzed: the Demucs guitar stem for a full mix,
or decoded local/recorded PCM when isolation is skipped. Since v0.0.11 there is no URL
input or browser shortcut; legacy `reference_url` remains provenance metadata,
never a fetched audio source. The profile
accumulates per-channel FFT power from a bounded selection of active frames and
normalizes total power. Current reuses the latest Live Spectrum frame, interpolates
onto the Reference grid when needed, and is normalized independently. The fixed
bands are Low, Low Mid, Mid, Presence, Treble, and Air; table and plot deltas always
mean Current minus Reference. Silence, non-finite values, and frequencies outside
the common Nyquist range must be handled safely, and no comparison is invented
without a Reference. Live Brightness, Body, Gain, Compression, Ambience, and Match
percent meters, automatic EQ/TMP recommendation or application, preset writing,
C++, ASIO, and WASAPI Exclusive are outside v0.0.06.

#### v0.0.10 reliability and headless-diagnostic contract

- A new Stem removal source clears the previous result/progress/elapsed state.
- Dangling output symlinks count as existing entries in default-name and UI
  validation, matching the no-overwrite storage contract.
- Guitar isolation rejects PCM payload shorter than the WAV header declares and
  cleans intermediate files on failure.
- `--stem-self-test-source PATH --stem-self-test-output JSON` runs real-model
  CPU guitar/piano removal without opening a GUI, separately from `--self-test-output`.
- `--stem-self-test-seconds 0` (default) uses the full source, capped at 20 minutes.
  `--stem-self-test-cancel-at PERCENT` requests cancellation at reported progress;
  an active block or network wait can delay it.
- The diagnostic WAV is checked and deleted in temporary storage. JSON omits
  source/output filenames, source hashes and model-cache paths. The
  `stem_diagnostics.py` schema is `tonematch-stem-self-test/v1`; existing JSON
  reports are not overwritten. Only a complete local cache is accepted: missing
  or incomplete models fail without downloading. Never describe this as manual
  UI or listening-quality validation.

#### v0.0.09 selective stem-removal contract

The outer `Tone analysis` and `Stem removal` workspace tabs separate the two tasks.
Stem removal accepts a local audio/video source, a new `.wav` path, start/end,
Auto/CPU/CUDA, and one to five of `vocals`, `drums`, `bass`, `guitar`, `piano`,
and `other` to remove. Empty or all-six selections are rejected. The segment must
contain at least three seconds; End `0`/blank means the remainder capped at 20 minutes.

`stem_removal.remove_stems_from_file(...)` decodes temporary 44.1 kHz stereo PCM16
with FFmpeg and consumes retained float32 stem arrays from
`separator.separate_stem_chunks(...)`. Float64 summation feeds a temporary float32
mix. A global gain of `0.999 / peak` applies only when the full mixture exceeds
full scale; final output is stereo PCM16. No individual stem file is exported.

The completed partial WAV is written beside the destination, then committed with
Windows `os.rename`, which fails if the destination already exists; non-Windows
uses `os.link`. Protect the source, pre-existing files, and a destination created
during processing. Decoded audio, intermediate mix, and partial output are cleaned
after completion, error, or cancellation. A UI callback failure after committed
success must not reclassify the saved output as failure.

The official `htdemucs_6s` loader and user cache are shared with tone analysis.
First model acquisition may need the network; audio and outputs stay local.
Progress follows processing callbacks and is distinct from elapsed time; an active
inference block or pending network operation can delay cancellation. There are no
checkpoints. Stem removal is mutually exclusive with tone analysis, recording,
live monitoring, hardware probing, and language rebuilding. Workers return events
through a queue; Tk changes stay on the main thread.

The separate `tonematch-tmp-stem-removal/v1` result records selected/retained parts,
range, format, actual device, inference timing, and normalization. The `piano`
estimate is not an all-keyboard/synth detector; keyboard sounds may remain in
`other`. Leakage, missing sounds, phase/attack/reverb changes, and artifacts are
possible. This is a Logic-like workflow, not a claim of model or quality parity.

#### v0.0.09 native-input and diagnostics contract

`native_dsp.py` requires C ABI 2. ABI-1 DLLs fail strict `backend="cpp"` selection;
automatic selection falls back to NumPy with a reason. Aligned native-endian
C-contiguous float32 input reaches `tm_dsp_push_f32` without the old float64 upcast.
The float64 `tm_dsp_push` path remains; other layouts may need normalization.
`input_frames`, `completed_windows`, and `pending_frames` count accepted input,
completed FFT windows, and retained partial input since reset. Reset clears them.
The UI's DSP push ms measures the processing call, excluding capture, AI, UI, and
audio round-trip latency. Output copies, locks, and SoundCard capture remain.
Validate actual ABI-2 float32/float64 parity, counters/reset, partial blocks,
error preservation, ABI rejection/fallback, and the final package independently
of v0.0.08's historical results.

### 3. Recreate the environment on another PC

Use this layout because `build.ps1` expects a sibling `..\.venv`:

```text
C:\ToneMatchTMP-dev\ToneMatchTMP-v0.0.13\
├─ .venv\                 recreate on the new PC
├─ ToneMatchTMP-v0.0.13.exe
└─ source\                self-contained development project
```

```powershell
Set-Location C:\ToneMatchTMP-dev\ToneMatchTMP-v0.0.13
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r .\source\requirements.txt

Set-Location .\source
& ..\.venv\Scripts\python.exe -m unittest discover -s tests -v
& ..\.venv\Scripts\python.exe app.py
```

Do not reuse a copied virtual environment. It contains machine-specific paths and native wheels. The verified source environment used Python 3.12.14 x64, NumPy 2.2.6, PyInstaller 6.15.0, Demucs 4.1.0, PyTorch 2.13.0 on CPU, SoundCard 0.4.5, and FFmpeg 9.0.1 Essentials.

That is the portable CPU baseline. On a compatible NVIDIA PC, first verify the baseline environment, then run `.\enable_cuda.ps1` from `source`. It installs the pinned PyTorch CUDA runtime from `requirements-cuda126.txt`. Re-run the full suite, confirm `torch.cuda.is_available()` and the in-app GPU/VRAM diagnostics, then rebuild. A compatible NVIDIA driver, GPU, and PyTorch CUDA build are all required; never copy a virtual environment between PCs.

### 4. First model download and offline transfer

`separator.py` explicitly loads the official `adefossez/HTDemucs-6s` YAML and safetensors. `_load_hf_separator_model` first checks each file with `local_files_only=True`, downloading missing files only. This replaces the generic loader's silent legacy-model fallback after a Hugging Face failure. A console-free `tqdm` adapter forwards actual received bytes to the UI, reports file percentage only with a known total, and distinguishes cache lookup, download, and memory loading.

Before importing external libraries, `app.py` supplies safe output streams only when `sys.stdout` or `sys.stderr` is `None`. The windowed EXE's `'NoneType' object has no attribute 'write'` failure can be an output-stream issue, not an internet outage. Model setup exceptions are categorized through their cause chain as server/network, cache permissions/disk, memory, or other model/runtime failures. Release verification must include packaged analysis that actually initializes the model, not only the standard self-test. Use `QA_REPORT_v0.0.13.json` and `BUILD_HISTORY.md` for verified outcomes.

The default model cache is:

```text
%USERPROFILE%\.cache\huggingface\hub\models--adefossez--HTDemucs-6s
```

With `HF_HOME` set, it becomes:

```text
%HF_HOME%\hub\models--adefossez--HTDemucs-6s
```

An explicit `HF_HUB_CACHE` or `HUGGINGFACE_HUB_CACHE` hub path takes precedence.

To avoid downloading again on another PC, first check the model distribution terms, then copy the complete repository directory, including `blobs`, `refs`, and `snapshots`, to the corresponding cache root. Incomplete downloads and in-progress analyses are not portable or resumable. Do not include model weights, credentials, or user cache data in the development ZIP.

### 5. Build and release verification

```powershell
& ..\.venv\Scripts\python.exe -m unittest discover -s tests -v
& ..\.venv\Scripts\python.exe app.py --self-test-output .\self-test-v0.0.13.json
.\build.ps1 -ZigPath C:\Tools\zig-0.15.2\zig.exe
```

Before release, manually exercise guitar-only bypass, first-download full-mix isolation, cached offline isolation, WASAPI loopback recording, 20-minute/end-zero handling, cancellation, both languages, unsupported-device behavior, JSON/HTML export, chord/voicing evidence and alternative-candidate behavior, Auto/CPU selection and unavailable-CUDA behavior, three-route Amp/Cab policies, and the packaged EXE self-test. Also test the live spectrum against an actual input and playback loopback: start/stop, waveform, logarithmic 20 Hz-20 kHz spectrum, RMS/peak/centroid, long-session latest-frame behavior, task mutual exclusion, and retention of the last display. Confirm Reference generation for both guitar-only and Demucs-guitar analysis, then verify that the same live frame drives Current, six-band/frequency deltas use Current minus Reference, level normalization resists simple gain changes, and missing/silent input does not produce an invented score or EQ recommendation. A CUDA build additionally requires an actual NVIDIA-GPU separation run, CPU comparison, VRAM cleanup, and cancellation check.

For the v0.0.06 progress/output fix, run an actual full-mix analysis in the final windowed portable EXE, exercising model initialization through cache lookup or download and continuing through internal separation blocks to three completed recommendations. The standard `--self-test-output` result alone does not validate that path. With developer mode off, verify that overall percentage and elapsed `mm:ss` stay visible, elapsed time refreshes while callbacks are pending without inventing progress, and the last values remain after completion, errors, or cancellation. Record first-download, cache-reuse, and offline checks separately. Distinguish mocked regression coverage for missing `stdout`/`stderr`, unknown download totals, cancellation, and categorized model failures from paths actually exercised in the EXE.

The target archive name is `ToneMatchTMP-v0.0.13-Windows-x64-Portable-Dev.zip`. Its `source` folder must be self-contained and include source, tests, FFmpeg, the native DLL, C++ source/header, bridge and native build script, build metadata, base/CUDA setup files, documentation, and licenses alongside the EXE built from the same code. Record final artifact hashes only after packaging in the sibling checksum file and `BUILD_HISTORY.md`. Exclude virtual environments, compiler/toolchain archives, build caches, model weights, personal media/results, raw logs, credentials, and machine-specific settings.

### 6. Resume checklist for the next developer or agent

1. Verify the archive hash and extract it to a writable local folder.
2. Read `README_KO.md`, this file, and `BUILD_HISTORY.md` before editing.
3. Recreate the sibling virtual environment and run the full test suite.
4. Confirm every current version-bearing file says `0.0.13` and that `BUILD_HISTORY.md` keeps all prior version sections unchanged.
5. Confirm the PyInstaller spec includes `chord_chart.py`, `guitar_shapes.py`, `harmony_reference.py`, `stem_diagnostics.py`, `stem_removal.py`, `native_dsp.py`, the ABI-2 DLL, `reference_compare.py` and `spectrum.py` plus the existing modules and lazy AI/recording dependencies. The developer archive must also carry native source/header, native tests and the build script.
6. Confirm third-party notices and license files cover the AI/recording stack, model terms and the native binary's linked runtimes.
7. Keep AI weights and user data out of the archive.
8. Verify CPU/CUDA diagnostics and all three Amp/Cab routes; do not claim real GPU validation without compatible hardware.
9. Verify 2,048-frame capture, per-channel FFT power, four-frame smoothing, the capacity-one latest-frame queue, 50 ms UI polling, task mutual exclusion, and real-device start/stop without representing the C++ DSP migration as C++ device I/O/ASIO or a Demucs/recipe path.
10. Verify Reference generation from the final analyzed PCM, Current reuse of the live frame, six-band ordering, common-grid interpolation, level normalization, and Current-minus-Reference delta signs without calling the result Match percent or automatic EQ.
11. Verify actual model initialization and full-mix analysis in the windowed EXE in addition to its standard self-test. Check stage-weighted percentage, elapsed time, transfer bytes, and completed internal-block updates without interpreting the percentage as ETA or inventing progress from time alone.
12. Record first-download, cache-reuse, and offline checks separately, and do not substitute mocked regressions or a standard self-test for an unperformed runtime check.
13. Replace pending placeholders with test, self-test, artifact-size, and SHA-256 results in `BUILD_HISTORY.md`.
14. If using a new Codex/task session, explicitly provide the extracted `source` folder (or clone `https://github.com/JH-Prime/ToneMatchTMP`) and ask it to treat these handoff documents as context. Chat history and interrupted analysis state are not embedded in the ZIP.
15. Verify repeated chord evidence, noise/harmonic/antiphase rejection, original-mix source labeling without guitar-shape/inversion claims, original-file times and unknown intervals in both languages. Confirm that the fallback does not change tone features, Reference or recipes, and that small work areas and long completed-status text remain usable. Record actual MP3/EXE checks separately from synthetic or mocked coverage.
16. Verify all three outer workspaces in Korean/English and small windows; verify independent guide access, all 41/12/2 type choices, keyboard extension octaves, theoretical spelling and diatonic selection; then exercise one-to-five selection, three-second/20-minute ranges, progress, cancellation, task exclusion, new stereo PCM16 WAV output, destination races, peak normalization, and temporary-file cleanup. Separate mocks, source runtime checks, and final EXE checks.
17. Check four-by-four/16-bar chart pages, pagination, valid/invalid manual grid settings, relative/source offsets, pickups/unknowns/all changes, small-window scrolling and language switching. Verify JSON settings and full-timeline HTML export, theoretical guitar shapes and full-mix shape suppression. Report hidden Tk tests separately from manual visual checks.
18. For the next patch, increment version-bearing files and artifact names from `0.0.13` to `0.0.14`; do not rewrite historical release sections.
