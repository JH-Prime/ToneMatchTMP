# Privacy and local data / 개인정보와 로컬 데이터

ToneMatchTMP performs audio analysis, chord estimation, editing, mixing, and export
on the user's PC. Its analysis workflow does not upload the input audio to an analysis
service. Recordings, analysis results, settings, and logs are local files. Logs can
contain file paths and error details; review them before sharing them with maintainers.

## 선택형 NAM 검색과 IR / Optional NAM search and impulse responses

IR 분석과 WAV 저장은 로컬에서 수행합니다. 개인 IR은 자동으로 업로드하거나 배포하지 않습니다. TONE3000 웹 검색용 WAV 저장 역시 로컬 작업입니다. 웹에서 파일을 선택하고 제출하면 해당 서비스에서 처리합니다. 운영자가 공개 클라이언트 ID로 계정 연결을 설정한 경우에만 앱 안에서 로그인할 수 있습니다. 매번 전송에 동의하면 선택한 2~30초의 단일 악기 WAV를 TONE3000에 보내고, 해당 서비스가 녹음을 저장합니다. 본인이 전송할 수 있는 녹음만 사용하세요. 원본 경로와 IR 파일은 보내지 않습니다.

Local IR comparison, rendering and WAV export run on this PC. Sending a WAV through the provider website is a separate manual action. If an operator configures the integration, account authorization and explicit confirmation for each search are required. The selected 2–30 second isolated instrument recording is uploaded and stored by TONE3000. Only submit material you are authorized to share. No IR, original filename or local path is sent. Closing the dialog discards its in-memory access token. See [TONE3000 terms](https://www.tone3000.com/api/terms) and [API storage information](https://www.tone3000.com/api).

## 선택 기능으로 제공하는 YouTube 링크 분석 / Optional link analysis

분석을 시작하면 입력 주소에서 영상 ID만 가져와 YouTube에 요청합니다. 처음 동의할 때와 도구가 손상된 경우 GitHub에서 yt-dlp와 Deno를 받습니다. 브라우저 쿠키나 계정 정보는 요청하지 않습니다. 음원은 이 PC에서 분석하며 정상 종료 시 임시 음원을 지웁니다. 비정상 종료 시 캐시 폴더에 파일이 남을 수 있습니다. 도구, 동의 기록 및 임시 파일 경로는 README_KO.md를 참조하세요.

After consent, the optional tools contact GitHub for software and YouTube and its content servers for the selected media. These services can see the request and IP address. Analysis is on device. Temporary audio is retained for playback until normal exit and can remain after an interrupted shutdown. Remove the link-tools cache when the app is closed to reset consent and cached tools.

## 피드백과 초안 / Feedback and drafts

오류를 작성하거나 미리보기를 열면 PC에서 처리됩니다. 비공개 접수처가 없을 때 내용 복사를 누르면 검토한 JSON이 시스템 클립보드에 복사됩니다. 클립보드 기록과 동기화는 Windows 설정을 따릅니다. 저장은 사용자가 지정한 파일에만 이뤄집니다. 복사와 저장은 전송하지 않습니다. 개발자와의 개인 대화에서 직접 공유하세요. JSON 파일은 평문입니다. 일반 오류에는 직접 적은 작업과 증상이 포함되므로 곡명·개인정보·경로를 빼고 작성하세요. 코드 피드백에는 선택한 한 구간의 원래 판정과 수정안, 사용자 판단, 분석 방식·버전·입력 종류·구간 길이와 관측 음급 및 엔진 후보가 들어갑니다. 음원, 이름, 전체 코드표, 파일 경로와 로그는 자동으로 첨부하지 않습니다. 각 초안에는 임의의 접수 번호와 앱 버전이 있습니다.

관리자가 비공개 서버를 연결하면 미리보기에서 운영자와 보관 방침, 접수 주소를 확인할 수 있습니다. 사용자가 제출에 동의하면 서버가 미리 본 내용을 받아 전용 비공개 GitHub 저장소에 이슈를 기록합니다. 접수처 운영자와 권한을 받은 검토자가 열람합니다. 삭제는 표시된 운영자에게 접수 번호와 함께 요청합니다. 자동 전송과 공개 이슈 등록은 지원하지 않습니다.

The operator must configure a verified HTTPS intake before submission is available. When no endpoint is configured, Copy report copies only the reviewed JSON to the system clipboard. Clipboard history and sync follow your Windows settings. Saving a plaintext draft and copying it do not submit a report. Share it privately with the developer. A general report contains the two fields you enter. Omit names, paths and song titles. A chord report contains one interval’s predictions, proposed label, judgment, method, input category, duration, pitch classes, available engine candidates and analysis version. Each report includes an app version and random receipt ID. The app attaches no audio, file paths, full charts or logs. On explicit consent, the operator receives the previewed JSON and normal connection metadata such as IP address. The service stores the report in a dedicated private GitHub repository for authorized reviewers. The receipt index contains a digest, ID, status, timing and private issue number. Review the operator and retention notice before submitting. Contact that operator with the receipt ID to request deletion. Remove any local copies separately.

## Network communication

- The portable Windows executable checks the project's public GitHub releases at
  startup unless launched with `--skip-update`. A newer release may be downloaded
  after its metadata is checked. GitHub and its asset hosts receive the request and
  normal connection information, including the IP address. A hash check is not a
  publisher signature. Store-packaged builds use Store-managed application updates.
- Instrument separation can download the documented model configuration and weights
  from Hugging Face when the user requests that feature and the local cache is missing.
  Those requests can disclose client/library metadata and connection information to
  the hosting service. Model weights stay in the user's cache and are not included
  in the application release. Cached operation does not require another model download.
- When a selected chord analysis method includes ChordFormer, madmom or Chordino, missing resources
  are downloaded over HTTPS from their publishers on GitHub. GitHub and its asset hosts
  receive connection information and an application user agent. The resource requests
  contain fixed filenames. The recording stays on your computer. Built-in CQT and FFT
  chord analysis use local resources.
- ChordFormer fetches five fixed model files once (368,264,190 bytes total)
  and checks size and SHA-256 before loading the cached weights on CPU.
  The local estimator never sends audio or labels to a model service. The
  published MuQ-BTC comparisons require no runtime connection.
- Chordino writes the selected PCM to a floating-point WAV in a temporary job folder.
  A local Sonic Annotator subprocess reads the WAV and returns chord intervals. The app
  cleans up the job folder after the analysis, including on cancellation or a handled error.
- Opening a help or reference link launches the user's browser and is subject to
  that destination's privacy policy. There is no ToneMatchTMP account service or
  application-maintainer analytics endpoint in this release.
- Practice accompaniment prepares the question and synthesizes backing audio locally.
  The ChatGPT and Claude buttons open the chosen provider in your browser. You choose
  whether to paste and submit the copied question there. Practice projects and exported
  audio are written to destinations you select.

Third-party policies: [GitHub privacy](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement),
[Hugging Face privacy](https://huggingface.co/privacy),
[Microsoft privacy](https://privacy.microsoft.com/privacystatement).
These services operate independently of the project. Do not describe this program
as making no network requests: the portable startup update check is enabled by default.

## Storage and removal

Portable installations prefer the adjacent `data` folder, falling back to
`%LOCALAPPDATA%\ToneMatchTMP` when the installation location is not writable.
Optional chord models and tools are cached under `%LOCALAPPDATA%\ToneMatchTMP\cache\chord-engines`
for portable installations, or under `cache\chord-engines` in the package's per-user
LocalState for Store installations. On reuse, the application verifies each resource's
size and SHA-256 locally. Deleting this cache makes the next analysis using that engine
download its resources again.
The updater keeps versioned copies under `%LOCALAPPDATA%\ToneMatchTMP\updates`.
Store builds use their package's per-user `LocalState` for settings, logs, captures,
and the generated Numba cache. Hugging Face has its own user cache, which may be
shared with other applications. Files explicitly exported by the user remain where
the user saved them.

To remove a portable installation, close it, preserve any wanted results and settings,
and delete its extracted application directory. Separately review its data and update
cache before deleting them. Do not remove a shared model cache without checking whether
another program uses it. Remove a Store installation through Windows installed-app
settings; separately saved exports remain the user's responsibility. The application
does not automatically delete private audio or earlier portable installations.

입력 음원과 분석 결과는 로컬에서 처리·저장합니다. 포터블 시작 업데이트는 GitHub에,
악기 분리의 최초 모델 다운로드는 Hugging Face에 연결됩니다. ChordFormer·madmom·Chordino가 포함된 분석의 첫 실행은 GitHub에서 선택한 모델·도구를 받습니다. 음원은 로컬에서 분석하고 Chordino의 작업용 임시 WAV는 분석 종료 시 정리합니다. 로그를 공유하기 전에
경로·파일명 등 개인정보를 확인하세요. 사용자 음원은 빌드·서명·배포 파일에 포함하지 않습니다.
