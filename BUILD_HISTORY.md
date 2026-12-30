# ToneMatch TMP — Build History / 빌드 이력

이 파일은 릴리스별 소스 범위, 검증 결과와 산출물 해시를 누적 기록합니다. 최신 항목을 위에 두고, 이미 배포한 버전의 날짜·해시는 수정하지 않습니다.

This append-only record tracks source scope, verification, and artifact hashes. Keep the newest entry first and never rewrite dates or hashes for an artifact that was already shared.

## v0.1.27 · 2026-12-30

연습 반주 40종 블록과 3/4·4/4·6/8, 재생 박자와 다음 코드, MR 탭 입력 복사와 링크 분리, 원본 비교 레벨 제한, Neural Capture 보정, 로컬 IR 비교·적용과 선택형 NAM 검색을 추가했다. [검사 기록](QA_REPORT_v0.1.27.json)

[개발자 프리릴리스](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.27) · [공개 파일 검증](parent-session-runs/v0-1-27/release-verification.json)

- 무창·무재생 검사 757개 통과, GUI 검사 93개 보류. 합성 신호로 믹서와 IR 출력을 검증했다. 실제 화면, 설치, 청취, 실곡 정확도, 외부 음원 전송, 하드웨어 검증은 진행하지 않았다.
- 공개 파일 3개를 로그인 없이 다시 내려받아 SHA-256을 대조하고 EXE의 HTTPS 버전 확인과 업데이트 캐시 복구·재사용을 검사했다. 이전 릴리스 35개와 기존 파일 94개를 보존했다.
- 미서명 개발자 ZIP SHA-256 `a95078abab89a5fca6aaa4a2027f86d5523dbc89cd04e7c1cb15cc6327ab4518`
- 로컬 전용 미서명 설치 마법사 SHA-256 `31d64d7a9a051a457afd83626d1c250052dc94cff87bcfeb30e626a63e221182`. 파일 4,934개와 모델 캐시 12개를 대조했다. 설치본과 앱의 권한 요청은 모두 `asInvoker`이다. SmartScreen 경고가 표시될 수 있다.

## v0.1.26 · 2026-12-27

스크롤바 배경의 1픽셀 이미지 반복을 없애고 둥근 손잡이의 반복 영역을 키웠다. 화면 배율에 맞춘 기타 피크 도움말 아이콘을 추가했다. [검사 기록](QA_REPORT_v0.1.26.json) · [탭 전환 실측](parent-session-runs/v0-1-26/tab-performance.json)

한 PC에서 음원을 열지 않은 1320×880, 96 DPI 테스트 창으로 두 차례씩 측정했다. 첫 순회를 제외한 상단 30회 중앙값은 553.6ms에서 68.2ms로, 결과 70회는 374.8ms에서 38.1ms로 줄었다. Tk 클릭 이벤트 처리부터 GDI 출력 요청 처리까지의 시간이다.

[개발자 프리릴리스](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.26) · [공개 파일 검증](parent-session-runs/v0-1-26/release-verification.json)

- 무창 자동 검사 707개 통과, GUI 검사 93개 보류. 별도 테스트 창에서 탭 위치 유지와 스크롤바 드래그·휠 동작, 도움말 버튼 28개를 확인했다. 배포 EXE 화면, 실제 설치, 음원 재생과 실곡 정확도는 검증하지 않았다.
- 공개된 미서명 개발자 ZIP과 검증 파일 2개를 로그인 없이 내려받아 SHA-256을 대조했다. 기존 릴리스 34개와 파일 91개 및 태그를 보존했다.
- 게시 후 v0.1.26 배포 EXE가 HTTPS로 공개 버전을 확인했다. 별도 임시 경로에서 캐시 복구와 오프라인 재사용을 검증했다.
- 비공개 설치 마법사의 파일 4,929개와 모델 리소스 12개를 검증했다. 설치 마법사는 GitHub에 올리지 않았다.
- ZIP SHA-256 `cc0fe04032aac33021c549393fa928c8b354d7050489ee456f5a2153ea341d60`

## v0.1.25 · 2026-12-27

코드표와 사용자 리포트 선택 시 접히던 공통 제목과 요약을 유지하고 선택 탭의 여백을 통일했다. 앱 내 가로·세로 스크롤바에 어두운 트랙과 둥근 손잡이를 적용했다. EQ 설정 탭은 기준 음원과 현재 입력의 대역 차이를 설명한다. [검사 기록](QA_REPORT_v0.1.25.json)

[개발자 프리릴리스](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.25) · [공개 파일 검증](parent-session-runs/v0-1-25/release-verification.json)

- 무창·무재생 검사 704개 통과, GUI 검사 93개 보류. 96~288 DPI에 해당하는 7개 조건에서 Tk 명령을 모의 검사했다. 실제 화면, 마우스 조작, 재생, 설치와 실곡 정확도는 검증하지 않았다.
- 공개된 미서명 개발자 ZIP과 검증 파일 2개를 로그인 없이 내려받아 SHA-256을 대조했다. 기존 릴리스 33개와 파일 88개 및 태그를 보존했다.
- v0.1.20과 v0.1.24의 업데이트 검사 코드가 v0.1.25를 감지했다. 캐시 복구와 오프라인 재사용을 확인했다.
- 비공개 설치 마법사의 파일 4,928개와 모델 리소스 12개를 검증했다. v0.1.19~24 임시 폴더에서 교체 시 설정·로그·최근 분석 DB·사용자 파일을 보존했다.
- ZIP SHA-256 `d7f188804dc958a6575943e46e90658f432a891d2960d6445fd0edae4c38d084`

## v0.1.24 · 2026-12-27

업데이트 확인 상태와 대상 버전을 구분했다. 기존 바로가기의 시작 화면은 설치본을 한 번 갱신해야 바뀐다. MR 만들기로 이름을 통일하고 가속 선택, 성능 진단 탭과 중복 모델 안내를 제거했다. 최근 분석은 코드와 톤을 합쳐 4개까지 로컬에 보관하고 수정해도 분석 완료 후 30일에 만료한다. [검사 기록](QA_REPORT_v0.1.24.json)

[개발자 프리릴리스](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.24) · [공개 파일 검증](parent-session-runs/v0-1-24/release-verification.json)

- 무창·무재생 검사 698개 통과, GUI 관련 검사 92개 보류. 합성 입력의 코드·톤 결과 저장과 복원을 검사했다. 실제 설치, 재생과 실곡 정확도 측정은 진행하지 않았다.
- 공개된 미서명 개발자 ZIP과 검증 파일 2개를 로그인 없이 다시 받아 SHA-256을 대조했다. 기존 릴리스 32개와 파일 85개 및 태그를 유지했다.
- v0.1.20과 v0.1.23의 업데이트 검사 코드가 게시된 v0.1.24를 감지했다. 캐시 복구 및 오프라인 재사용을 확인했다.
- 비공개 설치 마법사는 임시 폴더에서 v0.1.19~23 파일 교체와 설정·로그·분석 DB·사용자 파일 보존을 검사했다.
- ZIP SHA-256 `430b56700d3949da6baa012fc6b45dffcdeabc531d69f0d47f89100f9888de48`

## v0.1.23 · 2026-12-26

연주 예시에서 고음과 저음을 함께 계산해 코드명, 오선보와 TAB을 분리했다. 코드표에 박별 테두리와 수정·되돌리기·저장 버튼을 추가했다. 한 마디 안에서 뒤쪽 코드를 눌러도 첫 구간이 열리던 문제와 수정 후 이전 마디 정보가 남던 문제를 고쳤다. [검증 기록](QA_REPORT_v0.1.23.json)

[개발자 프리릴리스](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.23) · [공개 파일 검증](parent-session-runs/v0-1-23/release-verification.json)

- 소스 0ee933c · 자동 검사 686개 통과, GUI 92개 보류. 미서명 개발자 ZIP 359,115,080바이트.
- ZIP SHA-256 `117b0ba79fefecd909e3447e199587b7d4bb5ba8518cf69c861fc97bb19ec30f`
- 튜닝과 카포 325가지 조합에서 46,800개 합성 운지의 음높이와 오선보·TAB 좌표를 검사했다. 실곡 채보 정확도와 실제 화면은 검증하지 않았다.
- v0.1.22 업데이트 검사에서 새 버전을 확인했다. 공개 파일 3개를 다시 내려받아 해시를 대조했고 기존 릴리스 31개와 파일 82개를 유지했다.
- 독립 설치 마법사는 공개하지 않았다. 임시 폴더에서 v0.1.19부터 v0.1.22까지 네 버전의 교체와 개인 파일 보존을 검사했다. 실제 설치와 재생, 온라인 동영상 처리는 시험하지 않았다.

## v0.1.22 · 2026-12-26

코드 분석 선택지를 네 가지로 줄이고 톤은 AFx-Rep으로 통일했다. 설치기와 앱의 모델 경로를 맞췄다. 첫 마디부터 끝까지 이어지는 코드표, 마디별 가사, 코드명이 있는 TAB·오선보 연주 예시, 사용자 리포트, 허용된 링크를 통한 반주 WAV 만들기를 추가했다. 합성 검증과 한 악보의 일부 운지 비교는 음원 채보 정확도와 별개다. [검증 기록](QA_REPORT_v0.1.22.json)

[개발자 프리릴리스](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.22) · [공개 파일 검증](parent-session-runs/v0-1-22/release-verification.json)

- 소스 01ececc · 자동 검사 682개 통과, GUI 92개 보류. 미서명 개발자 ZIP 359,103,787바이트.
- ZIP SHA-256 `8f401d19a13439d227c6b26856341373d5ae2df16d64ac3a42645c601b939032`
- v0.1.21 업데이트 검사에서 새 버전을 확인했다. 공개 파일 3개를 다시 내려받아 해시를 대조했고 기존 릴리스 30개와 파일 79개를 유지했다.
- 설치 마법사는 공개하지 않았다. 격리 환경에서 모델 등 12개 리소스를 확인했다. v0.1.19·20·21의 임시 설치 폴더를 교체하고 파일 4,927개와 각 폴더의 개인 파일 3개를 검사했다.
- 한 악보의 35개 첫 동시발음에서 추천 운지는 72개 줄·프렛 중 50개를 포함했다. 추가로 누르는 줄까지 따지면 정확히 일치한 동시발음은 없었다. 실곡 자동 채보 정확도는 측정하지 않았다.
- 추가 좌표 검사에서 세 반음 이상 낮춘 일부 예시의 낮은 음표가 TAB 첫 줄과 겹쳤다. 실제 창, 설치, 재생, 온라인 동영상 처리는 확인하지 않았다.

## v0.1.21 · 2026-12-21

YouTube와 권리자가 허용한 동영상 한 개의 오디오를 로컬에서 분석할 수 있게 했다. 최초 동의 후 외부 도구 두 개를 검증하며 일반 파일 분석에는 필요하지 않다. 링크 입력과 도구 동작은 합성 데이터와 로컬 메타데이터로 시험했다.

톤 분석과 동시에 악기를 선택할 수 있게 하고 같은 구간의 분리 결과를 믹서·악기 제거에서 재사용한다. 작업 버튼과 도움말의 경계를 보완했다. 전체 믹스의 고정 BPM으로 마디 격자를 초기화하고 세 가지 박별 보기와 기존 전체 보기를 제공한다. 튜닝·카포를 반영한 연주 코드와 실음을 화면 및 16마디 PDF에 병기한다. 실제 UI·청감·설치·실곡 정답률은 검증하지 않았다. [검증 기록](QA_REPORT_v0.1.21.json)

[개발자 프리릴리스](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.21) · [공개 파일 검증](parent-session-runs/v0-1-21/release-verification.json)

- 소스 2a2c1d5 · 자동 검사 680개 통과, GUI 92개 보류. 미서명 개발자 ZIP 359,118,694바이트.
- ZIP SHA-256 `375c63d3a40fb72f86eccbd63b61dbc0152659bc636a97ef3863b334b565c0ff`
- v0.1.20에서 새 릴리스 확인, 파일 3개 재다운로드 및 해시 일치. 기존 릴리스 29개와 파일 76개 유지.
- 실제 Demucs와 합성 신호로 분리 결과 재사용을 검사했다. 실제 YouTube 영상 다운로드와 실곡 정답률은 시험하지 않았다.

## v0.1.20 · 2026-12-20

기능별 한국어·영어 도움말을 설정 옆에 배치했다. 코드표는 글자 폭에 따라 한 줄에 1·2·4마디를 배치하고 현재와 다음 코드를 표시한다. 마디 중간의 구간별 근거 이동과 PDF 4개 변화 표시를 보완했다. 음원 판정 및 정답률은 변경 대상에서 제외했다. 실제 UI·재생·설치는 검증하지 않았다. [검증 기록](QA_REPORT_v0.1.20.json)

[개발자 프리릴리스](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.20) · [공개 파일 검증](parent-session-runs/v0-1-20/release-verification.json)

- 소스 d5df29e · 자동 검사 661개 통과, GUI 92개 보류. 미서명 개발자 ZIP 359,035,676바이트.
- ZIP SHA-256 `cea09842cccb937fa419a029c2d7774247cbcca9f30c037434abaf1795fd7fbb`
- v0.1.19에서 새 릴리스 확인, 파일 3개 재다운로드 및 해시 일치. 기존 릴리스 28개와 배포 파일 73개 유지.

## 버전 요약 / Version Map

| 버전 | 상태 | 범위 |
|---|---|---|
| `0.1.20` | 코드표와 기능별 도움말 | 화면 폭별 배치, 현재와 다음 코드, 도움말 33개 항목 |
| `0.1.19` | AFx-Rep 기타 톤 추천 | 브리지 312개 기준, 넥 312개 평가, 미확정 및 TMP 대체 경로 |
| `0.1.18` | ChordFormer 단독·조합과 방식별 용도 표시 | 182개 녹음 비교, 공개 예측 668건 재채점, 피드백 창과 복사 개선 |
| `0.1.17` | 비공개 피드백 초안과 분석 방식 추천 | 창 아이콘, 일반 오류와 구간 수정, 분리 신호 비교 |
| `0.1.16` | 전체 믹스 분석 방식 8개와 믹서 기타 직접 FFT | 근음·코드명 우선순위, 182개 실제 녹음 비교, 분리 기타 6구간 |
| `0.1.15` | CQT 구성음 근거 검증 | 음역에 따른 감도와 7음, 동일 녹음 비교 |
| `0.1.14` | 전체 믹스 화성 분석 | 경계와 3음·5음·7음 판별, 불확실한 음정과 대안, 동일 입력 전후 검증 |
| `0.1.13` | 2–5–1 연습 반주 및 안정성 | 장·단조, 한 키 또는 12키, 녹음·분리·결과 복원·업데이트 복구 |
| `0.1.12` | 연습 반주 모드 | 코드표와 AI 질문, 반음 이조, 7가지 반주 스타일, 프로젝트 저장, WAV·MP3 |
| `0.1.11` | 자동 업데이트 복구 패치 | TLS 런타임 파일 포함, EXE HTTPS 진단, 개인정보를 제외한 실패 기록 |
| `0.1.10` | 독립 ZIP·업데이트 설치·공개 파일 검증 완료·미서명 개발자 프리릴리스 게시 | import 이후 로고·민트 파형, 즉시 계속·닫기, 업데이트와 소개 시간 통합 |
| `0.1.09` | 무료 서명·Store 배포 기술 준비; 실제 서명·인증 대기 | 향후 빌드 기본 규칙, 서명 후 패키징, MSIX·사용자 저장소·채널별 업데이트 |
| `0.1.08` | 독립 ZIP·업데이트 설치·공개 파일 검증 완료·개발자 프리릴리스 게시 | 시간별 미확정 관측음 보존, 첫 마디 보정 후 이동, 녹음 종료·재시작 상태, JSON 기호 검증 |
| `0.1.07` | 독립 ZIP·자동 설치 검증 완료·개발자 프리릴리스 게시 | CQT 배음 오인식 억제, 자동 GitHub 업데이트, 모듈러 편향 점검 |
| `0.1.06` | 독립 ZIP 검증 완료·개발자 프리릴리스 게시 | CQT 구성음 근거 보완, 일부 7·9화음 완전5도 생략, 저신호 예외 수정, FFT 기존 배음 억제 유지 |
| `0.1.05` | 독립 ZIP 검증 완료·개발자 프리릴리스 게시 | 미확정 근거·후보·사유 보존, CQT 제한 재검토, 4096 이벤트 예산, 표시·저장 일치 |
| `0.1.04` | 독립 ZIP 검증 완료·개발자 프리릴리스 게시 | 분석 종료 장비 잠금 복구, 코드 모드 장비 선택, 50ms CQT 관측·경계·시간 가중 경로 |
| `0.1.03` | 소스·실행 파일 검증 완료, 독립 ZIP 검증 후 게시 | 코드 UI·폰트·장비 목록 진입점 정리, 원본 CQT/FFT 선택과 저장 방식 보존 |
| `0.1.02` | 검증 완료·개발자 프리릴리스 게시 | Quad Cortex 목록·내장 추천, AI 독립 코드 모드, CQT 튜닝 보정 |
| `0.1.01` | 개발자 프리릴리스 검증 중 | 전체 음원 CQT 코드, 재생 연동·직접 수정, 6-stem 믹서·WAV, 16마디 PDF |
| `0.0.13` | 서명되지 않은 CPU 포터블 개발자 프리릴리스 | 16마디 코드표, 수동 격자 보정, 이론 기타 운지 확대, 긴 타임라인 보존 |
| `0.0.12` | 서명되지 않은 CPU 포터블 개발자 프리릴리스 | 41종 코드, 12종 음계·장조/자연단조 다이어토닉 사전, 12근음 건반 참고 |
| `0.0.11` | 서명되지 않은 CPU 포터블 개발자 프리릴리스 | 20종 코드 템플릿·모호성·구성음 근거·역위 보존, 참고용 YouTube UI 제거 |
| `0.0.10` | 서명되지 않은 CPU 포터블 개발자 프리릴리스 | 악기 제거 상태·경로 보호, 잘린 WAV 거부, CPU·로컬 캐시 전용 실제 모델 CLI 진단 |
| `0.0.09` | 서명되지 않은 CPU 포터블 개발자 프리릴리스 | 선택 악기 제거 도구와 C ABI 2 float32 직접 입력·실시간 DSP 진단 |
| `0.0.08` | 포터블 개발 프리뷰 빌드·검증 완료 | C++17 실시간 PCM·FFT·평활화 엔진, ABI 브리지와 NumPy 폴백 |
| `0.0.07` | 포터블 개발 프리뷰 빌드·검증 완료 | 코드 근거·원본 화성 참고·반응형 분석 UI |
| `0.0.06` | 포터블 개발 프리뷰 빌드·검증 완료 | Reference Compare, 실시간 분석 진행률, 콘솔 없는 EXE 모델 오류 수정 |
| `0.0.05` | 포터블 개발 프리뷰 빌드·검증 완료 | Windows 입력/loopback 실시간 파형·FFT 스펙트럼, bounded 최신 프레임 처리 |
| `0.0.04` | 포터블 개발 프리뷰 빌드·검증 완료 | 자동/CPU/CUDA 진단·벤치마크, NumPy 네이티브 최적화, 출력 경로별 Amp/Cab 체인 정정 |
| `0.0.03` | 포터블 개발 프리뷰 빌드 완료 | 포터블 개발 ZIP, 한·영 handoff, 로그·빌드 이력, NumPy 코드/보이싱 분석(실험) |
| `0.0.02` | 기능 통합 이정표, 0.0.03으로 승계 | 한국어/English, 장치 선택, 최대 20분, Demucs guitar stem, PC 재생음/입력 녹음, 취소 |
| `0.0.01` | 검증된 최초 비공개 프리뷰 | 짧은 로컬 오디오 DSP, TMP 추천 3개, JSON/HTML, 개발자 코드 뷰 |

## v0.1.19 AFx-Rep guitar effect retrieval

[Developer prerelease](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.19) verified at 2026-12-13 21:26:32 KST from commit `c323b7ff4dca99cf9e26e53481dc1b8a8940afe7`.
651 guarded tests passed, 92 GUI cases deferred. Frozen offline AFx-Rep and HTTPS checks passed. All three public assets matched their local bytes. Older tags and all 70 existing assets were preserved.

ZIP SHA-256 `cf5ad3d3be706e6ef7447e9dbf03e66ab1520cb159cc0d403ec1c73c9ad4c60e`

The optional local mid encoder uses a separate verified user cache. The developer ZIP contains only derived reference vectors, attribution and license copies for this feature. Legacy TMP remains available. Evaluated on the same 312 held-out neck-pickup examples, first-choice effect matches increased from 109 to 257. Exact pedal settings, full songs, native UI and audible output remain unmeasured.

## v0.1.18 ChordFormer, method list and private feedback handoff

Published 2026-12-13 15:58:54 KST from commit `ebfdc468de0a3210014144ba17d69540a0be7900`. The unsigned ZIP contains 357,738,463 bytes and 5,544 files listed in its manifest. SHA-256 `38bb014ba817479323afecb715886fd1f37c9fa3a5ad488fa728ba06bc6844ca`. All three public download hashes were verified. [Developer release](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.18)

전체 음원에서 ChordFormer와 기존 3종 조합을 선택할 수 있습니다. 드롭다운 안에 용도를 표시하고 하단 추천과 설명 문단을 제거했습니다. 피드백 입력과 미리보기의 크기와 색상을 맞추고 비공개 서버가 연결되지 않았을 때 직접 전달할 수 있도록 내용 복사를 추가했습니다.

Local CPU inference was compared on 182 recordings. MuQ-BTC was evaluated only from public predictions. Native UI and listening checks remain deferred. [QA](QA_REPORT_v0.1.18.json) · [Study](parent-session-runs/v0-1-18/session-summary.md)

## v0.1.17 Feedback drafts, method recommendations and window icons

Published 2026-12-12 18:36:03 KST from commit `1d6cd000d5ebf11cc55e650d3423bca41f4016ba`. The unsigned ZIP contains 357,709,447 bytes and 5,540 files listed in its manifest. SHA-256 `c3ec4c7699d64bd5b877f3c02bc1e9a6083849717c77dddd0d78362e45894fd8`. All three public download hashes were verified. [Developer release](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.17)

The top-right action opens general reports and single-interval feedback. Users can preview and save local drafts. The private broker passed mocked delivery tests. Live intake awaits a verified operator deployment. The window can use the installed Pro Control icon, with a portable pedalboard fallback.

The method selector reports root and full-label agreement for the chosen priority. Additional bass and guitar evidence left full-label agreement at 61.52% on two mixes and lost correct time on the controlled excerpts. The automatic replacement rule remains experimental. Guarded verification passed 629 tests. Native UI and audible acceptance are deferred. [QA record](QA_REPORT_v0.1.17.json)

## v0.1.16 Full-mix chord analysis and direct guitar FFT

Published 2026-12-06 20:37:16 KST from commit `5eaac11f7486136ace97601cda2900c0f6bcfe22`. The unsigned ZIP contains 357,570,137 bytes and 5,527 files listed in its manifest. SHA-256 `2b607eb0dc0d8df5438cc05dde302d47862d6d44242126ab8549e4098bba6e47`. All three public download hashes were verified. [Developer release](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.16)

Full-mix analysis accepts one priority and eight methods across built-in CQT/FFT, madmom DeepChroma + CRF, Chordino and their supported combinations. On the same two full songs, the three-engine combination reached 80.01% root and 58.83% strict agreement with root priority, or 77.51% and 61.52% with chord priority. On the 180 guitar performances, those figures were 80.33% / 49.09% and 78.14% / 50.46%. [Product selector results](https://github.com/JH-Prime/ToneMatchTMP/blob/v0.1.16/parent-session-runs/v0-1-16/selector-study.json)

The mixer can analyze a prepared guitar stem directly and retain its own chart. The whole-mix chart remains available with its manual edits. On the same two full songs, FFT root agreement increased from 43.18% to 51.17%, and strict agreement from 20.19% to 21.55%. On 180 GuitarSet performances, these changed from 48.98% to 54.48% and from 24.55% to 27.97%. [Recording evaluation](https://github.com/JH-Prime/ToneMatchTMP/blob/v0.1.16/parent-session-runs/v0-1-16/real-summary.json) · [Guitar stem comparison](https://github.com/JH-Prime/ToneMatchTMP/blob/v0.1.16/parent-session-runs/v0-1-16/guitar-source-study.json)

## v0.1.15 CQT pitch evidence and guitar voicings

Published 2026-11-29 21:15:50 KST from commit `ed3089468c5abf44d60cefff8375d5aef521e1a8`. The unsigned ZIP contains 357,459,630 bytes and 5,513 files listed in its manifest. SHA-256 `9733ee6fb356453d525439479d029ae0de8bdfa0599e94eb0a888381ae4a72b8`. All three public download hashes were verified. [Developer release](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.15)

Paired comparison against the v0.1.14 tag on the same 182 recordings, with separate development and evaluation results. [QA report](QA_REPORT_v0.1.15.json)

## v0.1.14 full-mix chord boundaries and evidence

Published 2026-11-29 00:26:26 KST from commit `1d994510846249e02e8f0614e37eae87bf73dcc4`. The unsigned ZIP contains 357,449,440 bytes and 5,512 files listed in its manifest. SHA-256 `f4971aba57ef261040cdde98914eef23e7b5e3843100707dc52001cbe5f0edfc`. All three public download hashes were verified. [Developer release](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.14)

- The CQT path tracks upper-register changes over a sustained bass. Both analyzers report competing thirds, fifths and sevenths with alternatives. Event details preserve fractional seconds.
- 580 guarded tests passed. Paired measurements cover two annotated full mixes, 180 GuitarSet comping recordings, and fragments from 77 of 78 inspected private scores. The score fragments were rendered in two practice styles. [QA and measurement scope](QA_REPORT_v0.1.14.json)

## v0.1.13 ii–V–I practice and stability

Published 2026-11-24 19:59:02 Asia/Seoul. Tagged source `52439fbcababc9753a6e10add7de395e128546f6`. [Developer release](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.13)

- The ZIP contains 357,432,185 bytes, 5,510 manifest files. SHA-256 `133d2a45b0106e6e7f633b38f86ad365d3846fdb304e857d234c7100c16540d2`.
- 574 guarded tests passed. Frozen diagnostics verified major and minor progressions and a full twelve-key chart round trip.
- The previous tag’s updater installed the exact checked archive through a test transport. The current updater repaired a missing runtime file and reopened it offline. Live frozen HTTPS and all three public asset downloads passed.
- This developer build is unsigned. Native layout, listening and actual-song accuracy remain unmeasured.

## v0.1.12 practice accompaniment

Published 2026-11-23 19:50:09 Asia/Seoul. [Developer release](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.12). Tagged source: `66002ab36e804942623efff3c9d2f55054bd7416`.

- 357,408,597 bytes, 5,510 manifest files. SHA-256: `a55ba8a46b465fa35f056cf544932a58c82215dee13bb4e1762ca947a22bb83c`.
- 556 guarded tests and packaged practice diagnostics passed. Verified project persistence, transposition, aligned PCM, WAV and MP3.
- Frozen HTTPS, exact ZIP update installation, offline reuse and all three public downloads passed. Previous releases and tags were preserved.
- Unsigned developer build. Native layout, listening and actual-song accuracy remain unmeasured.

## v0.1.11 portable updater HTTPS repair

Published 2026-11-22 20:01:13 Asia/Seoul. [Developer release](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.11). Tagged source: `c866aec52abe1b7f54566229e1711de5c075d4ce`.

- The archive contains 5,501 manifest files and is 357,294,184 bytes. SHA-256: `c480c7ecc4bb628df0f0b3fa39953ffd4a372904a0ce16e6a031a5a3943974b8`.
- 532 guarded tests passed. Fresh packaged TLS, live HTTPS, ZIP installation and offline cache reuse passed.
- Downloaded all three public assets and verified their hashes. Older releases and tags were preserved.
- The v0.1.08 frozen updater downloaded and verified the public patch in isolation. The affected local installation received only the missing resource.
- This is an unsigned developer build. Interactive UI, playback and real-song accuracy were outside the verification scope.

## v0.1.10 verified developer publication — 2026-11-19 KST

Published 2026-11-19 19:46:13 Asia/Seoul; public-byte verification completed 2026-11-19 19:47:53 Asia/Seoul.
Release: https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.10. Accepted source: `ede0666bd23e10a404908ce85254585bec25dff6`.
Archive: 357,299,155 bytes; SHA-256 `cbac246708fd9a22280cc0f387c08f4919830b2b1d64a03e906d9e4f3c7a2c42`.
Manifest: 5,500 files; build inputs: 127; checksum entries: 5.
Frozen and fresh-extraction diagnostics, native ABI 2 parity, exact-ZIP updater installation,
offline cache reuse and all three unauthenticated public downloads pass. EXE: NotSigned.
Seventeen actual build warnings match v0.1.09 (11 WARNING and 6 DeprecationWarning lines).
All 18 prior release records/assets and 35 prior tag refs remain unchanged.
The archive retains the original source-acceptance QA; later repository QA records external
checks. Native UI, DPI, listening and real-song accuracy remain unverified. Free signing/Store
enrollment is intentionally deferred. No existing release or artifact was replaced.

## v0.1.10 source acceptance — 2026-11-17 KST

Startup animation is implemented; the accepted source commit, frozen build/diagnostics,
fresh archive validation and public developer publication are still pending.
No v0.1.10 artifact hash, signature or publication result is claimed by this source entry.

- Existing Tkinter shows dark ToneMatch TMP branding and a mint waveform after heavy
  library imports. Twenty-five Canvas items are reused on a 33ms timer.
- The approximately 700ms intro overlaps update checking. Continue, close and successful
  update handoff skip the remaining interval; actual transfer progress remains separate.
- Frozen presentation is independent of portable-update eligibility. Packaged, unknown
  identity and skip-update paths retain update guards; source and diagnostics bypass the intro.
- Guarded source receipt `work/v110-headless.json`: **526 passes, 78.525 seconds,
  zero failures/errors/skips**, hard Tk/Toplevel guards and **92 deferred GUI cases**.
- Independent review reproduced an expired-intro quit-before-mainloop deadlock. Scheduling
  completion through `after` even at zero remaining duration resolves the regression.
  Re-review passed 53 focused cases (17 lifecycle, 3 waveform, 16 updater, 17 package-runtime)
  with no unresolved material finding. These cases are included in the 526-test suite.
- New source snapshot: `QA_REPORT_v0.1.10.json`. Native UI smoothness, DPI, listening and
  actual-song accuracy are untested; this presentation patch does not claim a measured
  cold-start improvement or new music-accuracy result.

The intended public developer patch is explicitly unsigned and uses `Development` mode.
`SigningInput` remains the normal build default. SignPath/Store enrollment is intentionally
deferred by the user; verified v0.1.09 technical preparation and both free routes remain
future policy. Actual signing and Store certification are not complete. Preserve every
earlier QA, tag, artifact and historical entry. Later artifact receipts supplement this
source acceptance record.

## v0.1.09 distribution preparation — 2026-11-15 KST

Verification completion recorded 2026-11-16 22:40:14 Asia/Seoul. Accepted source:
`a4ec3590c5492b6ddadccad2e310206853e4ee14`. Headless 504/504 pass in 74.565 seconds;
92 GUI cases deferred. Frozen self-test passes music, native ABI 2 parity and updater
checks; the build retains 17 known optional/deprecation warnings. The EXE is NotSigned.
The signing input binds 5,499 files (5,498 manifest entries plus MANIFEST.json).

Full-runtime validation MSIX: 321,532,858 bytes, SHA-256
`b286c1b72c0e86e9628883f7b4b05b85f3217ee903073076cb8cc156c3e662a5`.
Official Microsoft MakeAppx semantic packaging succeeds; all 4,904 staged content files
match the archive after decoding OPC entry names. Package version 1.1.9.0 uses the
validation-only identity. It is unsigned, not installed and not submission eligible.
Public signing, Store certification and hosted CI have not occurred. Both accounts
are not ready according to the user; enrollment instructions are saved separately.

User approved no-cost SignPath and Store MSIX routes for every future release.
Normal builds produce unsigned signing input only. Explicit developer archives remain
unsigned; all output paths refuse replacement. Root EXE signature/provenance verification
precedes regenerated manifests and ZIP hashes. Preserve the existing Portable-Dev asset
name so already released updaters can discover a future signed developer release.

Store package identity disables the portable updater and uses per-user data/cache paths.
App 0.1.09 maps to Store package 1.1.9.0. MSIX validation-only output is nonpublishable.
Current checks and limitations: QA_REPORT_v0.1.09.json. No Foundation approval, actual
signature, real Store identity, installed UI verification or Store certification is claimed.
The hosted workflow is manual and was not run; default verification uploads no artifacts.
The signing upload path requires free-storage confirmation and paid-overage prevention.

## v0.1.08 publication record — 2026-11-11 KST

Published at **2026-11-11 21:44:09 KST**: [v0.1.08 developer prerelease](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.08).
Unauthenticated public metadata and actual downloads of all three assets matched at **2026-11-11 21:45:22 KST**.
Immutable source/tag commit: `b829b446f1aef52a552927e7a022bce9639e9941`. Exact ZIP: **349753311 bytes**,
**5482 manifest files**, **115 verified source inputs**. ZIP SHA-256: `d0de3a7d09db5b51eb379d1387439fa57373da54da428bf5481c6371e94002da`.
Fresh extraction, hidden executable diagnostics, native ABI 2, source/privacy/font checks,
production-updater installation and offline cached reuse all passed for this exact archive.

| Asset | Bytes | SHA-256 |
|---|---:|---|
| `ToneMatchTMP-v0.1.08-ARCHIVE-VERIFICATION.json` | 1098 | `20317d73b3a703e2506f3c9cc584942a73d8e5f50b4aa683e3e7e8e4e7dbc9c7` |
| `ToneMatchTMP-v0.1.08-SHA256SUMS.txt` | 468 | `7f73a39ce068d6b27a015308cd962c106a8dea9fecd275f4f533dcfc303c2d4d` |
| `ToneMatchTMP-v0.1.08-Windows-x64-Portable-Dev.zip` | 349753311 | `d0de3a7d09db5b51eb379d1387439fa57373da54da428bf5481c6371e94002da` |

QA_REPORT_v0.1.08.json remains the source/frozen acceptance snapshot included in the immutable ZIP.
The separate archive-verification asset and public receipts establish subsequent delivery gates.
This post-publication documentation-only commit leaves source, tag, ZIP, QA and earlier assets unchanged.
Synthetic regression results remain distinct from actual-song accuracy; real UI/listening/ground-truth
checks remain unperformed. The damaged update-cache repair remains deferred; next patch is v0.1.09.

## v0.1.08 frozen acceptance — 2026-11-11 KST

The frozen build completed on **2026-11-10 at 23:05 KST**; verification was confirmed on
**2026-11-11 at 21:31 KST**. All required hidden self-tests pass, including native ABI 2 and
`uncertain_note_changes_preserved` / `invalid_symbol_rejected`. Python source, test and tool hashes
remain identical to the 456-test receipt; the source reference remains 2026-11-09 KST.

The build retains **17 warning/deprecation entries**, excluding the informational warnings-file line,
in the same optional collection/import, platform and deprecation categories as v0.1.07.
Fresh ZIP creation/verification, exact-ZIP updater installation/offline reuse, publication and public
digest readback remain pending. No v0.1.08 publication or archive hash is claimed here.

The following source snapshot predates frozen acceptance; its then-pending frozen gate is superseded
by this record. Historical source metrics and prior release records are retained below.

## v0.1.08 source acceptance — 2026-11-10 KST

Source reference: 2026-11-09 KST. Acceptance receipts were reviewed on 2026-11-10 KST.
The frozen executable, independent archive, exact-ZIP updater installation/offline reuse, publication
and public digest readback remain pending. No v0.1.08 publication or artifact hash is claimed here.

- Both frontends retain changing unknown-note evidence in separate intervals while keeping `?`.
  Equivalent sets still merge; known labels and classification thresholds remain unchanged. The
  existing 4096-event limit still marks discarded detail as `output_limit`.
- Chart keyboard movement follows actual bars after positive/negative first-downbeat offsets.
- Recording success/error retires the completed job before control refresh. Review reproduced a
  pending-terminal restart race; the bounded repair blocks replacement until that event is consumed,
  preserving the new worker's stop/lock state. Re-review accepted the repair.
- Invalid missing/blank JSON symbols are rejected before replacing current results/media links,
  even when manual corrections hide the original event.
- Final guarded headless suite: **456 tests, 77.003 seconds, zero failures/errors/skips**;
  **92 GUI-containing tests deferred**. Recursion limit remains unchanged.
- Immutable comparison baseline: v0.1.07, `e8142f80151d5d92b05bc6c3e5c091934e63a093`.
  Precision62 retains **76.117 correct / 1.516243 incorrect seconds**; harmonic31 retains
  **38.4 / 3.725 seconds**, with zero wrong unknown-candidate seconds. Uncertainty32 passes with
  zero newly correct/incorrect recognized seconds. Trace11 retains `0.9935761046556986` agreement.
  These are synthetic controls, not measured actual-song accuracy.
- Local Room 335 full252.6098866s and30–90s CQT/FFT checks pass progress/cancellation, original
  preservation, edit/reopen and HTML/PDF export. Full coverage remains **0.4322 / 0.4323**;
  event counts are **550 / 358**, with no truncation. Excerpt coverage is **0.4809 / 0.5051**.
  No ground-truth annotation, method superiority or speedup claim follows from these results.
- Source music diagnostics include `uncertain_note_changes_preserved` and `invalid_symbol_rejected`.
  Frozen execution must independently pass those checks. No new dependency, model or native ABI.

Deferred updater finding: a damaged installed-version directory fails integrity checking safely,
but redownloading the same version does not repair that directory and may repeat. The updater is
unchanged in this patch. Use the original EXE with `--skip-update`, or extract a complete verified
newer ZIP separately; retain settings/results and old releases. Automatic repair is not claimed.

Native UI/font appearance, listening, physical printing, clean-machine and CUDA checks remain
unperformed. The private sample and generated audio are excluded from publication. See
QA_REPORT_v0.1.08.json for gate receipts; subsequent fixes use v0.1.09. Preserve all prior hashes/assets.

## v0.1.07 publication record — 2026-11-05 KST

Published at **2026-11-04 21:49:33 Asia/Seoul**:
[v0.1.07 developer prerelease](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.07).

- Immutable source/tag commit: `e8142f80151d5d92b05bc6c3e5c091934e63a093`.
- Fresh archive: 5,479 manifest files and 112 source inputs; exact clean-commit binding, source/receipt
  hashes, private-path/media/model/JIT-cache exclusions, fonts/licenses, native ABI2 and cold CQT/FFT
  hidden EXE self-test all passed.
- ZIP: `ToneMatchTMP-v0.1.07-Windows-x64-Portable-Dev.zip`, **349,720,420 bytes**.
- ZIP SHA-256: `c66397312135437b0073448e21771318c1dc40fc1edd262b25b924d5b3b2a69e`.
- The production updater installed this exact ZIP using controlled release transport; the installed
  EXE passed hidden diagnostics and the verified cache reopened with networking forced offline.
  Original data remained intact and external Numba caching preserved the installed file inventory.
- All three public assets (ZIP, SHA256SUMS, ARCHIVE-VERIFICATION) matched local sizes/digests during
  authenticated publication and independent unauthenticated readback at 2026-11-05 19:53:32 Asia/Seoul.
- Final independent source review and release-consistency review completed on 2026-11-04 without
  a publication blocker. This supplements the interrupted pre-build review recorded below.

The first full-install fixture exceeded Windows path length because it nested the test cache inside
the workspace. The updater correctly declined activation; the failure log was retained. Repeating
the same archive and unchanged gates in a short isolated system-temp directory passed. The actual
default update cache's longest staging path for this package was 222 characters. No production
validation rule was relaxed. The external publisher's stale version assertion was corrected before
publication; three release receipt/checksum regression tests passed.

Normal-window startup/handoff, listening, physical printing and clean-machine/CUDA checks remain
untested. No child-health acknowledgement or automatic post-launch-crash rollback is claimed.
The source QA and packaged documents retain their original build-stage dates; this later documentation
commit records completed delivery without changing the tag or published assets. Preserve v0.1.06.
Subsequent fixes use v0.1.08. Install this first updater-enabled version manually once.

## v0.1.07 source acceptance — 2026-11-03 KST

433 guarded headless tests passed (99.114s); 92 GUI-containing tests deferred.
Against immutable v0.1.06, precision62 retains76.117 correct seconds and reduces incorrect
seconds23.116243→1.516243. Harmonic/power31 retains38.4 correct seconds while incorrect
seconds31.2→3.725 and wrong unknown candidates remain0. Uncertainty32 and trace11 pass;
trace duration-weighted agreement stays0.9935761046556986. These are synthetic controls,
not real-song accuracy. FFT's entire voicing.py remains unchanged.

Automatic-update core/controller tests cover authenticated archive integrity, manifest/path
validation, cancellation, offline/launch fallback, cache provenance, concurrent installation,
original data context and source/diagnostic bypass. Final29 focused tests pass. Frozen checks
must validate actual archive/tamper behavior. Final archive verification also installs this
exact ZIP using the production updater and revalidates it after a hidden CQT diagnostic.

Local252.61s and30–90s Room335 workflows pass CQT/FFT progress, cancellation, original-media
preservation, edits/reopen and HTML/PDF. Full coverage is CQT0.4322 and FFT0.4323, unchanged
from v0.1.06; full runtimes35.266s/6.128s are operational timings, not speedup benchmarks.
No actual-song chord annotation is available. No media is packaged or uploaded.

Modulo audit: no random modulo sampling in production scoring;242,064 transposed scores
agree within1.11e-16. Exact ambiguous-tie ordering remains a separate limitation.
Independent numerical/updater review findings informed bounded repairs. Parent reviewed
the final isolated-candidate reconciliation and updater fixes; final independent reviewer
completion was interrupted, so it is not claimed. Full regression gates passed after repair.
Native interaction, listening, physical printing, clean-machine and CUDA testing remain deferred.

Frozen EXE self-test passed, including CQT harmonic rejection, actual independent fifth,
manual edits/reopen, mixer/PDF, native ABI2 parity and offline updater ZIP/tamper validation.
The17 packaging warnings match the previous optional collector/import, Linux-only libgomp,
Numba TBB and torch deprecation categories; required runtime workflows pass.
Receipts: QA_REPORT_v0.1.07.json and seven v107 diagnostics; archive/publication are separate gates.

The pre-ZIP source-input gate caught two missing updater modules in the developer source-copy
list, while both frozen imports/devsource copies were present and tested. The build copy list
and staged source were repaired before ZIP creation; runtime code and its433-test hashes stayed
unchanged. No failed archive was published.

## v0.1.06 publication record — 2026-11-01 KST

Published at **2026-11-01 16:59:32 Asia/Seoul**:
[v0.1.06 developer prerelease](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.06).

- Immutable source/tag commit: `7563242b054065f8893a6c6e344046e188e0b947`.
- Fresh archive: 5,470 manifest files and 106 source inputs; exact clean-commit binding, source/receipt
  hashes, private-path/media/model exclusions, native ABI and cold CQT/FFT self-test all passed.
- ZIP: `ToneMatchTMP-v0.1.06-Windows-x64-Portable-Dev.zip`, **349,632,507 bytes**.
- ZIP SHA-256: `205f87491f035c89b94f4090f533e02f3af289bdd4998d0efab6e3116e4e0738`.
- All three public assets (ZIP, SHA256SUMS, ARCHIVE-VERIFICATION) matched local sizes/digests in
  authenticated publication and independent unauthenticated public readback.

This publication record is a later documentation-only commit; the tag and published archive remain
bound to the verified source commit above. Keep v0.1.05 intact for rollback. Subsequent fixes use v0.1.07.

## v0.1.06 source acceptance — 2026-11-01 KST

CQT resolved peaks and note-level presence filtering reduce filter-shoulder/weak-octave artifacts.
Median evidence remains primary; the bounded sequential-note fallback cannot extend an already
supported chord or rescue low-signal regions. Selected seventh/ninth templates may omit only their
perfect fifth; absent notes are not recorded as observed. FFT independent-peak extraction is exactly
v0.1.05. The rejected low-bass residual-envelope experiment is deferred after weak-anchor false positives.

- 387 guarded headless tests passed in 69.655s; 92 native GUI cases deferred.
- 62 precision cases: correct recognized 55.743 → 76.117s, incorrect 29.090243 → 23.116243s.
  Previously unknown intervals gained 14.4 correct seconds and zero incorrect seconds; every per-case gate passed.
- 32 uncertainty cases passed, with zero newly correct/incorrect seconds. Eleven trace sequences retained
  duration-weighted strict symbol agreement 0.9935761046556986 and the legacy decoder objective.
- Independent review confirmed exact baseline FFT extraction and 98,400 scalar/vector score matches.
- Local authorized 252.61s input and 30–90s excerpt passed progress, cancellation, input-preservation,
  edit/reopen and HTML/PDF checks in both methods. Full coverage: CQT 43.22%, FFT 43.23%.
  CQT coverage decreased from 49.51%; this is more abstention, not measured real-song accuracy.
- Native build and frozen runtime passed: C++ ABI 2 float32/float64 parity, CQT/FFT, harmonic rejection,
  omitted-fifth evidence reopening, uncertainty export, mixer and PDF font checks. Native DLL SHA-256
  remains `f4d129c73ab015799780b2281909cbb0b793f640655d531e52d851a769854ee5`.
- Seventeen optional packaging warnings were reviewed: 4 non-package collector notices, optional
  TensorBoard, 4 optional hidden imports, Linux-only libgomp, Numba TBB and 6 torch deprecations.
  Required frozen workflows pass; this does not constitute testing optional training backends.
- Fresh archive and publication remain separate external gates bound to the final clean source commit.

Receipts: QA_REPORT_v0.1.06.json and the six v106 diagnostics included only after packaging validation.
No new dependencies, native ABI, UI or external model. Keep v0.1.05 and saved results for rollback.

## v0.1.05 publication record — 2026-10-18 KST

Published at 23:46:38 KST. Release: https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.05
Immutable tag/source commit: `83e88c10f62f6b174b2f95cf0e68b751a14f4db0`.
Archive: `ToneMatchTMP-v0.1.05-Windows-x64-Portable-Dev.zip`, 349,587,911 bytes.
SHA-256: `BD6638AD742E71039125F996E62B44054265053EDF04014326CC1000699A52E0`.
Fresh extraction verified 5,464 manifest files and 101 source inputs, frozen uncertainty exports,
CQT/FFT/edit/reopen, font/license correspondence and native ABI 2 parity. No private media, model
weights, private development paths or development JIT caches were packaged. The archive receipt
binds verification to the clean source commit. Exact checksum entries were checked against ZIP bytes.
Public unauthenticated GitHub readback confirmed developer-prerelease state and all three asset
sizes/digests at 23:47:33 KST. SHA256SUMS is 468 bytes; ARCHIVE-VERIFICATION.json is 698 bytes.
The frozen tag/package remains immutable; this publication record is a subsequent documentation commit.
No native GUI clicks, playback, clean-machine, GPU or physical-print validation is claimed.

## v0.1.05 build verification — 2026-10-18 KST

Source reference remains 2026-10-17; final hidden Windows build/self-test passed on 2026-10-18.
Independent ZIP verification and developer prerelease publication are separate external gates.
No archive digest, tag commit or publication time is asserted until those operations are verified.
Frozen checks include CQT/FFT, manual edit/method reopen, uncertainty JSON/HTML/PDF roundtrip,
mixer export, bundled PDF font and C++ ABI 2 float32/float64 parity. Seventeen packaging warnings
concern optional PyInstaller imports/hooks, Numba TBB and torch deprecations; required runtime checks pass.
Three offline release-helper tests verify exact checksum entries and archive-to-tag commit binding.

Scope: preserve observed notes, up to three supported alternatives and explicit abstention reasons
when a primary chord remains unknown. UI/HTML/PDF/reopened JSON now expose that evidence below `?`;
manual correction and original restoration continue to separate user decisions from automatic evidence.
Distinguish low signal, insufficient tonal evidence, weak/competing matches, temporal rejection,
unobserved gaps and output-limit omissions. Unknown does not mean that the music contains no chord.

CQT reuses its computed transform for bounded 0.3/1.0-second reviews of candidate-bearing unknowns.
Agreement on an original candidate, required original observed tones, stronger evidence and existing
temporal support are required; unresolved evidence may stay unresolved. FFT preserves candidates/reasons
without a new alternate-length retry. A 4096-event CQT budget retains complete timeline coverage and
labels omitted detail with `output_limit`. The existing C++ ABI and dependencies are unchanged.

Final source verification: 348 guarded headless tests passed in 63.350 seconds, with 92 native GUI cases deferred.
CQT/FFT synthetic comparison: 32 cases passed; newly correct and newly incorrect recognized durations
are both 0 seconds. Eleven trace sequences retain strict duration-weighted symbol agreement
`0.993576104655699`, unchanged from v0.1.04. Room 335 CQT full-file duration is `252.6098866213` seconds;
recognized coverage remains `0.4951`, unresolved candidate evidence is `2.25` seconds, and recovered
observation count is `0`. This is not proof of improved accuracy, recovery rate or speed. Actual-song
reference annotations are unavailable; coverage and candidate counts are not correctness measurements.
Real-file FFT (`v105-actual-fft.json`) passed: full-file 252.6098866213 seconds, runtime 3.387 seconds,
349 events, unchanged coverage 0.3587, candidate-bearing unknown duration 113.10 seconds and unknown
without candidates 48.91 seconds. The 30-90 second excerpt took 0.731 seconds, with 83 events,
coverage 0.4242, candidate-bearing unknown duration 25.5 seconds and candidate-free unknown duration
9.3 seconds. Progress/cancellation/source preservation and JSON edit/reopen/HTML/PDF checks passed.
Timings are observations from this run, not speed or accuracy guarantees.
Current source evidence is recorded in parent-session-runs/v0-1-05/; final counts and limits belong in
QA_REPORT_v0.1.05.json. Offscreen PDF checks do not imply native UI clicks, listening or physical printing.
Previous published v0.1.04 assets, dates and hashes remain immutable. Keep original analysis results for rollback.

## v0.1.04 publication record — 2026-10-11 KST

Published at 23:13:04 KST. Release: https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.04
Immutable tag commit: `96bae548efd22cc56818e418a3698a04de021264`.
Archive: `ToneMatchTMP-v0.1.04-Windows-x64-Portable-Dev.zip`, 349,538,383 bytes.
SHA-256: `49AD63DB4480DEDE045CBB57FD6B5CA961B18B3D77BB65454892CB3C7D12D9C4`.
Fresh extraction verified 5,458 manifest files and 96 source inputs, frozen workflow and native parity,
font/licenses, private-path/media/model-weight exclusion, and cold CQT execution without development JIT caches.
Three public assets (ZIP, checksums, archive verification JSON) match the local sizes and SHA-256 digests.
No native click/visual, audible output, new-PC, GPU or physical-printing validation is claimed.
The earlier v0.1.03 ZIP remains unchanged and unpublished; its UI repairs are included in v0.1.04.
This post-publication record does not modify the immutable ZIP or tag. Further fixes use v0.1.05.

## v0.1.04 — 2026-10-11 KST

Source scope: explicit analysis terminal-event retirement fixes the modeler selector race;
idle chords-only mode now allows choosing hardware without changing chord extraction.
CQT observations use 50 ms hops and 0.6-second evidence bounded by normalized STFT changes.
Short opening/closing chords survive; duration weights prevent extra observations from inflating
evidence, while exact path/template optimizations preserve the selected objective. C++ ABI 2 unchanged.

Eight headless device lifecycle methods reproduced the old failures and passed after the fix.
Eleven annotated synthetic sequences: duration-weighted strict symbol agreement 0.906556 → 0.993576.
180 BPM cases preserved quarter-note changes, with boundary errors 4–40.7 ms (0.012–0.1221 beats).
These are development regression signals, not independent real-song accuracy validation.
Isolated 6000-by-24 path comparison preserved labels; timings are machine/load dependent.
Finer observations cost more total work than the old coarse grid; do not claim universal speedup.

Room335 CQT full/excerpt coverage 0.4951/0.5100; FFT 0.3587/0.4242. Coverage is not accuracy.
Both preserve the original source and support progress, cancellation, immediate edits, reopen and HTML/PDF.
The 252.61-second CQT full-file check took 18.272 seconds in this development run.
No screen interaction, sound output or uploads of private audio. Native UI cases are deferred.
Final test counts and frozen/archive status are recorded in QA_REPORT_v0.1.04.json.
Final headless suite: 318 tests passed with warnings as errors in 56.648s; 92 GUI cases deferred.
Independent read-only review found no actionable defects; 23 focused tests passed again.
Packaged executable self-test passed CQT/FFT, immediate correction/reopen, mixer/PDF and C++ ABI 2 parity.
PyInstaller emitted 17 optional-import/hook/deprecation warnings; no warning-free build is claimed.
Do not replace v0.1.03 or earlier archives. New ZIP hash verification must be external to that ZIP.

## v0.1.03 — 2026-10-10 KST

Scope: padded purpose choices, original-mixture CQT/legacy FFT selector, dark playback loop/follow,
compact chart toolbar, language fonts, removed inventory entrypoint, method identity in JSON/HTML/PDF.
The old FFT function keeps its defaults; new song-analysis boundary disables shapes and normalizes
event tuples to lists. Real-source validation caught and repaired immediate FFT manual-edit failure.
C++ ABI 2 and separation weights are unchanged; no KissFFT/FFTW dependency was introduced.

Final source suite: 387 tests passed with warnings as errors in 223.881s.
Focused evidence: UI 5 tests, method 5, chart layout 8, playback 5 and PDF 4 passed.
Two frontends each matched 246 controlled synthetic labels; this is not real-song accuracy.
Room335 full/excerpt coverage: CQT 0.1188/0.2323, FFT 0.3587/0.4242. Original preserved;
progress, cancellation and immediate edit/reopen/HTML/PDF succeeded. No private audio is packaged.
Native Korean/English synthetic UI and Poppler first-page PDF renders inspected without audio output.
Frozen executable music workflow and C++ ABI 2/float32 parity passed, including both frontends,
immediate edits and method-preserving reopening. PyInstaller has the same 17 warnings as v0.1.02;
there are no new warning categories. Fresh archive verification remains an external publication gate,
recorded in ToneMatchTMP-v0.1.03-ARCHIVE-VERIFICATION.json to avoid circular ZIP hash claims.
Keep v0.1.02 assets for rollback; never replace a published tag or archive. Next patch is 0.1.04.

## v0.1.02 publication record — 2026-10-09 KST

Published 15:27:07 KST; independently read back and verified at 20:59:10 KST.
Release: https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.02
Tag commit: `96b579d2c670c9929b1e1a898b4e7f5026ac2000`. Unsigned developer prerelease.
The final ZIP was freshly extracted: 5448 manifest entries and 88 source inputs matched;
cold EXE music workflow and C++ parity passed. GitHub sizes and SHA-256 digests match all three local assets.

| Asset | Bytes | SHA-256 |
|---|---:|---|
| `ToneMatchTMP-v0.1.02-Windows-x64-Portable-Dev.zip` | 349494192 | `51813FE64515E5B390EB9E3BEDD6BF732C90175EFA197ADAF6F2036833CF960A` |
| `ToneMatchTMP-v0.1.02-SHA256SUMS.txt` | 468 | `AF02F251A0E717F3B0879896BEAF6C9C8ED1455805CA85EA6A62F7697754EE92` |
| `ToneMatchTMP-v0.1.02-ARCHIVE-VERIFICATION.json` | 542 | `4890FA39F8DC33BEEDF82BF8C1F0BC07715CA7CD0075AF8F974C65BCB247BCED` |

This post-publication record is main-only: the published tag and packaged documentation stay immutable.
The lost local process-session handle was not treated as an upload failure; public release state was
inspected before any retry. No duplicate upload or published-asset replacement occurred.
Known accuracy, device-control and environment limitations remain as recorded in the release QA.

## v0.1.02 — 2026-10-09 KST

Official inventory snapshot 2026-10-07: 689 entries, with native/capture/plugin/announced separation.
Six curated native QC templates, selected CorOS filtering, no fabricated numeric control values.
Independent original-mixture chord analysis bypasses AI; purpose-aware UI, loader, localization and HTML.
Bounded tuning consensus corrects 12 controlled detuned C/Am/Dsus4 cases; no classifier threshold weakening.
Room 335: 252.6099 seconds, 64 events, 0.1188 coverage, 11.715 seconds wall time.
30–90 second excerpt: 28 events, 0.2323 coverage, 2.097 seconds. Coverage unchanged from v0.1.01.
Progress/cancel, source preservation, JSON edit/reopen and HTML/PDF export passed.
Real-song accuracy is unmeasured. Archive verification is a separate required release gate.
Final warnings-as-errors suite: 376 tests passed in 174.624s. Eight catalog tests include
all listed firmware/output routes; unavailable optional Digital Delay is omitted with an explanation.
Synthetic comparison: all 246 primary labels retained by FFT and CQT, not a real-song accuracy test.
Native visual check covered the silent synthetic chord-only chart and offline inventory.
HTML content/export passed; browser visual check was blocked by the browser file-URL policy.
Frozen windowed EXE self-test passed: real CQT, detuned CQT, QC catalog/recipes, chord-only
decode/JSON reopen, edits, PCM reader, mixer export, PDF font and PortAudio loading.
C++ ABI 2 / float32 parity passed. Optional-library build warnings are retained in the sanitized log.
EXE SHA256: `D93F511D5C1C1651BE56AA36DE3237CE0127D8D293DA636AE9D346D62AA8F284`.
The release must include `ToneMatchTMP-v0.1.02-ARCHIVE-VERIFICATION.json` with a successful
fresh-extract run and matching ZIP digest; ZIP hashes are external to avoid self-referential manifests.

## 0.1.01 — Full-mixture CQT and music workflow

- Build reference: 2026-10-06 KST. Final verification continued 2026-10-07 KST.
- Status: unsigned CPU developer prerelease candidate; publication follows independent archive verification.
- Whole original mixture CQT; symbols/evidence/alternatives instead of automatic fingering.
- Playback/seek/loop with chart following, separate manual corrections and safe JSON reopen.
- Six-stem disk-backed mixer, original monitoring and safe individual/mix PCM16 WAV export.
- A4 sixteen-bar PDF, embedded Korean font, dense-event detail pages, explicit viewer-only preview.
- Nine KO/EN synthetic PDF pages visually reviewed. Source music self-test passed.
- Final warnings-as-errors suite: 358 tests, 201.559s, OK. Frozen music/C++ self-test passed.
- 80 source/build inputs in the staged package match the project.
- Actual source CQT/mixer: 252.6099-second sample, six individual and one mix WAV with
  11,140,096 aligned stereo PCM16 frames each. Original unchanged; temp cleanup and real
  inference cancellation passed. CQT 10.870s, mixer prepare 100.867s on this cached CPU run.
- CQT returned 64 events and 0.1188 reliable-window coverage, NOT an accuracy measurement.
- Repaired cancellation exception normalization and SciPy's dynamic FFT-module packaging.
- Final windowed EXE actual cached CPU run: whole 252.6099-second sample in 98.417s,
  nine chunks, 238 monotonic progress callbacks; requested cancellation in 10.210s.
  Original preserved, temporary audio and partial outputs cleaned, no model download.
- EXE SHA-256: `085324080936D8C18D6F590F1A72300241BA56A4F0ACAEE951A56A85E959CB6D`.
- Final ZIP digest belongs to the sibling SHA256SUMS and independent ARCHIVE-VERIFICATION
  release asset; it is intentionally not embedded in its own bytes.
- 246 controlled synthetic labels matched by both FFT and CQT; no real-song accuracy claim.
- Final suite, frozen execution, actual cached model and archive proof: see QA_REPORT_v0.1.01.json.
- No audible output, perceptual separation improvement, physical printing, first download,
  clean-machine, offline, CUDA or signing claim. Later published fixes use 0.1.02.

## 0.0.13 — 16-bar chord chart and theoretical guitar shapes

- 빌드 기준일 / Build reference date: `2026-10-04 KST`
- 최종 검증일 / Final verification: `2026-10-05 KST`
- 상태 / Status: `UNSIGNED CPU PORTABLE DEVELOPER PRERELEASE`
- Four bars per row, sixteen per page, source labels, explicit unknown spans,
  every within-bar change, continuations and pickup/pre-roll preserved.
- Editable constant-tempo BPM, beats per bar and first-downbeat offset. This is
  a manual guide, not automatic beat/downbeat transcription.
- Existing 41 audio templates retained. Standard EADGBE theoretical suggestions
  expanded from six legacy families to 38 qualities × 12 roots. Seven-tone
  13/maj13/min13 cannot fit six strings and deliberately have no complete shape.
- Original-mix results continue to suppress guitar shapes and slash-bass claims.
- Default event cap 96→4096 preserves already detected long-song events; local
  acoustic classification thresholds and temporal evidence are unchanged.
- Algorithm research and proposed ground-truth evaluation:
  `TRANSCRIPTION_RESEARCH_KO.md`. No NNLS or neural transcription engine bundled.
- Chart-only header compaction, dynamic label spacing, wrapped beat labels and
  collapsible grid controls preserve the viewport in small high-DPI windows.
- Applied grid settings are saved in JSON; HTML/clipboard retain the full text
  timeline rather than paged sheet export.

### 검증 / Verification

- 316 automated tests passed with `-W error` in 128.775 seconds; compileall passed.
- Source/final EXE self-tests passed for 41 templates, theory, chart pagination,
  unknown/source guards, theoretical shapes, Reference Compare and C++ ABI 2.
- Eight new hidden Tk chart tests passed: KO/EN, 960×600/1080×720, 120/150%
  scaling, expanded/collapsed settings, page/language state and header restoration.
- Shape checks cover all 492 root/quality pairs: 456 complete theoretical shapes
  supported and 36 seven-tone combinations deliberately omitted. Search agrees
  with independent exhaustive enumeration for the tested control.
- Synthetic baseline v0.0.12/current: both 984/984 expected primary labels and
  all 36 negative controls rejected, 109.068 seconds. No accuracy gain claimed.
- Actual 252.61-second Room 335 source smoke: 138.630 seconds including baseline
  comparison, 75 monotonic updates to 100%, cache only and source unchanged.
  Weak guitar selected original-mix harmony, whose 165 events (107 known/58 unknown)
  are all retained versus the former 96-event cap. Window coverage remains .3587.
- Actual-result hidden UI: 165 event indexes and durations preserved in both
  languages, 188 manual-grid bars/12 pages/352 displayed segments, no mix guitar
  shapes. The default 178 BPM is a rough hint, not ground-truth tempo/downbeats.
- October 5 final EXE full-song removal: 252.6099 seconds, nine chunks,
  11,140,096 frames stereo 44.1 kHz PCM16, 154.076 seconds elapsed, 238 monotonic
  updates to 100%, no download. Gain .9171751788 avoids clipping. Source unchanged
  and temporary/partial audio cleaned. Timings are not speedup claims.
- Final EXE cancellation: 31-second selection, requested at 60%, observed at
  61.12684%, 22.074 seconds elapsed; no output/partial files, source unchanged.
- Fresh extraction: 4,503 manifest files, 56 matching source/build inputs,
  AMD64 PE32+ DLL and native licenses, new EXE self-test, model/user-audio absence
  and private-path checks passed. Final QA/docs are repackaged and checked again
  before publication; no unchanged source retesting is used as substitute evidence.
- Manual visible GUI inspection/listening, first download, OS network-disabled
  execution, CUDA, physical capture and signing are not verified.

### 산출물 / Artifacts

- EXE: `ToneMatchTMP-v0.0.13.exe`, 39,616,911 bytes.
- EXE SHA-256: `3AB4D75E4FF2C329D45ED3BE3E9CAD17E113400B07D69A1515CA1798D39161C0`.
- ABI-2 DLL: 350,720 bytes; SHA-256
  `F4D129C73AB015799780B2281909CBB0B793F640655D531E52D851A769854EE5`.
- ZIP: `ToneMatchTMP-v0.0.13-Windows-x64-Portable-Dev.zip`.
  Its final hash is in the sibling `ToneMatchTMP-v0.0.13-SHA256SUMS.txt`;
  `MANIFEST.json` covers internal files without circular ZIP hashes.
- Prior v0.0.12 results below remain historical and were not reused.

## 0.0.12 — Expanded chord vocabulary and keyboard theory guide

- 동결 빌드일 / Frozen build date: `2026-10-02 KST`
- 최종 릴리스 검증일 / Final release verification: `2026-10-03 KST`
- 상태 / Status: `UNSIGNED CPU PORTABLE DEVELOPER PRERELEASE`
- Scope: 20→41 audio chord templates; 12-root chord/scale guide with 41 chord
  qualities, 12 scales/modes, and major/natural-minor diatonic triads and sevenths.
- The third outer workspace tab works without audio. Its keyboard preserves
  compound 9th/11th/13th intervals and degree-aware enharmonic spelling.
- Pentatonic scales and diatonic harmony are reference theory, not additional
  chord qualities or automatic audio key/scale detection.
- Full listed-tone evidence is required; omitted-tone/rootless extended chord
  names are not inferred. Ambiguity, unknown spans and original-mix safeguards
  remain. A terminal slash bass is removed without truncating 6/9.
- Temporal tracking separates absolute local-evidence candidates from near-score
  displayed alternatives. Unsupported candidates are pruned before path selection,
  followed by a final adjacent-label check. No neighbor-tone copying or minimum-evidence
  threshold relaxation; broader retention still does not establish correct transcription.

### 검증 / Verification

- 282 automated tests passed with `-W error` in 134.432 seconds; compileall passed.
- Source and final EXE self-tests passed: 41 chord templates, new suspended/extended
  chords, ambiguity, single-note rejection, actual theory calculations (41/12/2 ×
  12 roots), enharmonic spelling, Reference Compare, developer source and C++ ABI 2 parity.
- Fixed independent synthetic comparison: 984 cases (41 qualities × 12 roots ×
  two textures), v0.0.11 primary matches 480/984 → v0.0.12 984/984.
  All 36 negative controls rejected in both versions; elapsed 109.182 seconds.
  This is not measured real-song accuracy or proof of detected fingering.
- Actual Room 335, 252.61 seconds: comparison-inclusive source run 122.245 seconds,
  75 monotonic progress updates to 100%, source unchanged, local model cache only.
  Weak guitar (-63.246 dBFS) selected original-mix harmony.
  Support is 151/421 windows (35.87%) before display limiting, versus 68/421 in
  v0.0.11. This is coverage, not accuracy. The timeline is limited from 165 to
  96 events (50 known / 46 unknown); omitted candidates become unknown without time gaps.
  Many intervals remain unknown, and retained candidates may still be wrong.
- Final EXE real-model removal: 252.6099 seconds / 11,140,096 frames, nine chunks,
  118.817 seconds elapsed, 238 monotonic progress updates to 100%, no model download.
  Output checked as stereo 44.1 kHz PCM16; normalization gain 0.91717518; source
  preserved and temporary/partial audio cleaned. Timings are not a speedup or quality claim.
- Final EXE cancellation: 31-second selection, requested at 60%, observed at
  61.12684%, 10.092 seconds elapsed; cancelled output absent, source unchanged
  and temporary/partial files cleaned.
- Staged source-input verification: all 51 inputs and bundled developer code match;
  native DLL/source/imports/licenses and actual ABI 2 agree.
- Fresh extraction verified all 4493 manifest entries, 51 matching source
  inputs, native DLL/imports/licenses, absence of audio/weights/private build-log
  paths, and a new EXE self-test. Final docs are repackaged and independently
  verified again before publication.

### 산출물 / Artifacts

- EXE: `ToneMatchTMP-v0.0.12.exe`, 39,565,178 bytes
- EXE SHA-256: `46E38E5259C0722D3CC2CCA8A852F45EE293E70E6FD1EFB89299823E4544A0DD`
- Native DLL: 350,720 bytes, ABI 2; SHA-256 `F4D129C73AB015799780B2281909CBB0B793F640655D531E52D851A769854EE5`
- ZIP: `ToneMatchTMP-v0.0.12-Windows-x64-Portable-Dev.zip`; final ZIP hash belongs
  in external `ToneMatchTMP-v0.0.12-SHA256SUMS.txt`, not inside the archive itself.
- Includes privacy-safe synthetic/actual-input chord checks and final EXE
  stem-completion/cancellation JSON. No user audio or model weights.
- Comparative benchmark requires a Git checkout with tag `v0.0.11`:
  `python tools/benchmark_voicing.py --output NEW.json`.

Manual visible GUI/listening, physical capture, first download, OS-network-blocked
operation, CUDA and code signing remain unverified. Evidence is not a calibrated
probability; theoretical keyboard layouts and candidate shapes are not detected fingering.

## 0.0.11 — Extended chord evidence and input cleanup

- 동결 빌드일 / Frozen build date: `2026-09-30 KST`
- 최종 릴리스 검증일 / Final release verification: `2026-10-01 KST`
- 상태 / Status: `UNSIGNED CPU PORTABLE DEVELOPER PRERELEASE`
- 범위 / Scope: 9→20 chord qualities, coverage/complexity scoring, ambiguous alternatives,
  observed vs template tones, preserved bass-change intervals, and removal of the reference-only YouTube controls.

### 검증 / Verification

- 251 automated tests passed with `-W error` in 66.031 seconds; compileall passed.
- Source and packaged EXE self-tests passed: C9 and observed evidence, C6/Am7 ambiguity,
  single-note rejection, Reference Compare, developer source and actual C++ ABI 2 parity.
- Fixed synthetic comparison: 480 cases (20 qualities × 12 roots × 2 textures),
  expected primary label matches v0.0.10 **186/480** → v0.0.11 **480/480**;
  all 36 single-note/nonchord/noise controls rejected in both versions. This is **not real-song accuracy**.
- Actual Room 335, 252.61 seconds: comparison-inclusive source run 139.417 seconds,
  75 monotonic progress updates to 100%, source unchanged, local model cache only.
  Weak guitar (-63.246 dBFS) selected original-mix harmony. Support is **68/421 windows (16.15%)**,
  with 43 known and 33 unknown events. Many intervals remain unknown. No ground-truth accuracy claim.
- Final EXE real-model stem removal: 252.6099 seconds / 11,140,096 frames, nine chunks,
  123.557 seconds elapsed, 238 monotonic progress updates to 100%, no model download.
  Output checked as stereo 44.1 kHz PCM16; normalization gain 0.91717518; source preserved,
  temporary/partial audio cleaned. These timings do not establish a speedup or listening quality.
- Final EXE cancellation: 31-second selection, requested at 60%, observed at 61.12684%,
  11.370 seconds elapsed; cancelled output absent, source unchanged and temporary/partial files cleaned.
- Fresh-extract checks verify every manifest entry, matching source/devsource, native DLL/imports/licenses,
  a new EXE self-test, and absence of user audio/model weights/private paths in public build logs.
  Final documentation is repackaged and checked again before publication.

### 산출물 / Artifacts

- EXE: `ToneMatchTMP-v0.0.11.exe`, 39,526,707 bytes
- EXE SHA-256: `44EF7D901B29F2253A0D65E095E8D5159F874FFDEB51470029EA23AC7503392F`
- Native DLL: 350,720 bytes, ABI 2; SHA-256 `F4D129C73AB015799780B2281909CBB0B793F640655D531E52D851A769854EE5`
- ZIP: `ToneMatchTMP-v0.0.11-Windows-x64-Portable-Dev.zip`; final archive hash is in the
  external `ToneMatchTMP-v0.0.11-SHA256SUMS.txt` release asset, avoiding a self-containing hash.
- Package includes privacy-safe synthetic/real-input chord checks and packaged stem completion/cancellation JSON.
- Reproduce the comparative synthetic check from a Git checkout containing tag `v0.0.10` with
  `python tools/benchmark_voicing.py --output NEW.json`; the portable source copy alone has no Git history.

Manual GUI/listening, physical capture, first model download, OS-network-blocked operation,
CUDA and signing remain unverified. Chord evidence scores are not calibrated probabilities;
candidate shapes do not identify performed strings/frets. No automatic YouTube extraction was added.

## 0.0.10 — Stem-removal reliability and headless model diagnostics

- 작업일 / Work dates: `2026-09-20–30 KST`; frozen build reference date: `2026-09-20 KST`
- 최종 릴리스 검증일 / Final release verification date: `2026-09-30 KST`
- 상태 / Status: `UNSIGNED CPU PORTABLE DEVELOPER PRERELEASE — validation limits below`
- 기반 / Based on: v0.0.09 selective stem removal and native DSP ABI 2

### 이 버전에 속하는 변경 / Changes owned by this version

- 새 악기 제거 입력을 선택하면 이전 결과·진행률·경과 상태를 초기화
- 기본 출력 이름 선택·UI 실행 전 검증에서 끊어진 심볼릭 링크도 이미 존재하는
  항목으로 보호해 저장 계층의 비덮어쓰기 계약과 일치
- 기타 분리에서 WAV 헤더보다 짧은 PCM payload를 거부하고 실패 시 중간 파일 정리
- `stem_diagnostics.py`와 별도 `--stem-self-test-source PATH`,
  `--stem-self-test-output JSON` CLI로 GUI 없이 실제 CPU 모델의 기타+피아노
  제거·진행률·원본 보존·출력 형식·정리를 검사
- `--stem-self-test-seconds 0`은 전체 음원(최대 20분), 선택적
  `--stem-self-test-cancel-at PERCENT`는 실제 보고 진행률에서 취소 요청
- 완전한 로컬 모델 캐시만 허용하며 없거나 불완전하면 다운로드 없이 실패
- 진단용 WAV는 검사 뒤 삭제; `tonematch-stem-self-test/v1` JSON은
  파일명·소스 해시·모델 경로를 제외하고 기존 JSON은 덮어쓰지 않음
- 기존 악기 제거·C ABI 2 float32·실시간 DSP 표시·톤/Reference/코드 분석 계약 유지

### 검증 경계 / Verification boundary

GUI 없는 실제 모델 진단과 수동 UI·청감 검증은 구분합니다. 새 모델 또는 분리 품질
개선이 아니며 AI 누출·빠진 소리·잔향·왜곡은 여전히 발생할 수 있습니다.
기존 v0.0.09 테스트·음원·성능 결과는 아래 역사 섹션에만 보존하며 새 통과로
간주하지 않습니다. 음원·출력·모델 가중치·원시 로그는 로컬에 남고 배포하지 않습니다.

The headless diagnostic uses the real CPU model from a complete local cache.
It does not establish manual GUI quality, listening quality, first-download,
network-disabled application use, CUDA hardware or live-capture behavior.
Cancellation can be delayed by an active inference block. No new separation
model, C++ device-I/O migration or hard-real-time guarantee is introduced.

### 릴리스 게이트 결과 / Release gate result

- [x] 전체 자동 테스트·compileall — `PASS`: 소스 검사와 최종 빌드 검사 모두
  234개 통과; 최종 빌드 테스트 `68.497 s`, `-W error`
- [x] 실제 ABI 2 float32/float64 비교·진단·벤치마크 — `PASS`: 30개 창,
  양 경로 parity·stream stats·reset 통과; 최대 spectrum 차이
  `2.1316282072803006e-14 dB`
- [x] 실제 CPU 모델 소스 제거·취소 진단 — `PASS`: 아래 측정 범위 참조
- [x] 소스·최종 EXE 일반 자체 진단 — `PASS`
- [x] 최종 EXE 실제 모델 전체 곡 제거·취소 진단 — `PASS`: 아래 측정 범위 참조
- [x] 새 ZIP manifest·소스·DLL·고지·해시·개인 데이터 제외 검사 — `PASS`:
  `2026-09-30` 새 압축 해제에서 4,485개 manifest 항목과 46개 소스 입력의 일치,
  실제 ABI 2 DLL과 고지, 사용자 음원·모델 가중치·개인 경로 제외,
  새 압축 해제 EXE 자체 진단을 확인했습니다. 이 완료 기록을 반영한 ZIP도
  동일 검사에 다시 통과한 뒤 게시합니다.
- [ ] 전체 곡 수동 GUI·청감 품질·첫 모델 다운로드·네트워크 차단 실행·CUDA·
  실제 마이크/loopback 캡처·코드 서명 — `NOT RUN`

### 이번 버전의 실제 측정 / Measurements from this version

- 소스 실제 모델 검사: 31초, 2조각, 진행률 39회; 총 `30.8685812 s`,
  추론 `24.9144687 s`. 다른 테스트가 동시에 실행된 부하 조건입니다.
- 소스 취소: 31초 범위에서 진행률 60% 기준으로 요청, 관측
  `61.1268387%`, 총 `16.3702098 s`; 원본 보존·중간 파일 정리·출력 부재 통과.
- 최종 패키지 EXE 전체 곡: `252.6098866 s`, 9조각, 단조 증가 진행률 238회와
  최종 100%; `11,140,096 frames`, 44,100 Hz stereo PCM16, 출력 peak `32,734`.
  총 `140.8733689 s`, 추론 `134.4898491 s`; 합산 peak `1.0892139507`에
  전 구간 동일 gain `0.9171751788`을 적용했습니다. 기타+피아노 제거를
  실제 CPU 모델로 수행했고 원본 보존과 임시 파일 정리를 확인했습니다.
- 최종 패키지 취소: 31초 범위에서 60% 기준으로 요청, 관측 `61.1268387%`,
  총 `11.9191346 s`; 출력·임시 파일 부재와 원본 보존 통과.
- 위 모델 검사는 완전한 기존 로컬 캐시만 사용했습니다. 다운로드가 없었다는
  사실은 OS 네트워크를 차단해 검증했다는 뜻이 아닙니다. 청감 품질을 평가하지
  않았으며 입력·출력 오디오는 배포에 포함하지 않습니다.
- 이 빌드의 DSP push 벤치마크: C++ float32 `0.1557 ms`, NumPy `0.6892 ms`
  (비율 `4.42646`), 같은 DLL의 float64 변환 대조군 `0.1622 ms`.
  캡처·UI·AI·오프라인 분석 시간은 제외합니다. 네이티브 소스와 DLL은 v0.0.09와
  같으므로 새 C++ 구현이나 버전 간 속도 개선의 근거가 아닙니다.

### 최종 산출물 기록 / Final artifact record

완료된 검사 결과는 `QA_REPORT_v0.0.10.json`에 기록합니다.
ZIP 최종 해시는 `ToneMatchTMP-v0.0.10-SHA256SUMS.txt`, 내부 파일별 크기·해시는
`MANIFEST.json`이 기준이며 새 압축 해제 검사를 통과한 바이트만 게시합니다.

## 0.0.09 — Selective stem removal and native DSP ABI 2

- 작업일 / Work dates: `2026-09-13–19 KST`; build reference date: `2026-09-19 KST`
- 상태 / Status: `UNSIGNED CPU PORTABLE DEVELOPER PRERELEASE — validation limits below`
- 기반 / Based on: v0.0.08 C++ live DSP engine migration

### 이 버전에 속하는 변경 / Changes owned by this version

- C ABI 2의 `tm_dsp_push_f32` 입력 추가, 기존 float64 `tm_dsp_push` 경로 유지
- 정렬된 native-endian C-contiguous float32 입력에서 Python float64 upcast 복사 제거
- 엔진이 수락한 `input_frames`, `completed_windows`, `pending_frames` 진단과 reset 초기화
- 실시간 화면에 DSP push ms·완성 FFT 창·잔여 frame 표시, 실제 C++/NumPy 백엔드 구분 유지
- 예전 ABI 1 DLL은 strict C++ 선택에서 오류, 자동 선택에서는 사유와 함께 NumPy 폴백
- 바깥쪽 `톤 분석 / Tone analysis`와 `악기 제거 / Stem removal` 작업 탭을 분리
- 별도 악기 제거 도구에서 로컬 오디오·영상의 `vocals`, `drums`,
  `bass`, `guitar`, `piano`, `other` 가운데 1~5개를 선택해 제거
- `stem_removal.py`가 Demucs `htdemucs_6s`의 나머지 stem을 조각별로 합산하고 새
  44.1 kHz stereo PCM16 WAV로 확정 저장; 원본과 이미 존재하는 출력은 비덮어쓰기
- Windows에서 같은 폴더의 완성 partial을 비덮어쓰기 `os.rename`으로 확정해
  처리 도중 생성된 출력 파일도 보호; 합산 peak가 1을 넘을 때만 전 구간 동일 감쇠 적용
- 최소 3초·최대 20분 구간, 자동/CPU/CUDA 선택, 실제 모델 다운로드/캐시 상태와
  내부 처리 기반 진행률·경과 시간·취소, 작업 중 다른 오디오 작업과의 상호 배타 처리
- 개별 stem은 저장하지 않고 임시 디코딩·float mix·부분 출력은 완료/오류/취소 뒤 정리
- 기존 톤 분석, Python/Tk UI와 SoundCard/WASAPI 공유 캡처 계약 유지

### 검증 경계 / Verification boundary

입력 변환 한 경로를 줄인 것이며 Python 출력 복사·잠금·필요한 입력 정규화는 남습니다.
전체 zero-copy, C++ 장치 콜백, ASIO/독점 모드 또는 하드 실시간 구현을 뜻하지 않습니다.
DSP push 시간은 처리 호출만 측정하며 캡처·AI·UI 그리기·오디오 왕복 지연이 아닙니다.
이전 v0.0.08의 테스트·MP3·성능 결과는 역사 기록으로만 보존하고 이번 검증으로 재사용하지 않습니다.

악기 제거는 Logic Pro의 Stem Splitter와 비슷한 사용자 흐름을 지향한 로컬 보조
기능이지 Apple Logic Pro와 동일한 모델·품질·분류를 구현했다는 뜻이 아닙니다.
Demucs가 추정한 stem에는 다른 악기 누출, 위상·어택·잔향 변화와 인공음이 생길 수
있습니다. 사용자 음원과 출력은 로컬에 머물고 모델 준비 때만 네트워크를 사용합니다.

The float32 fast path removes the compatible input's Python float64 upcast, not
all copying or synchronization. DSP push time excludes capture, AI, UI drawing
and audio round-trip latency. Any performance result must identify this version,
the tested machine, input layout and workload. User audio and private logs stay local.

### 릴리스 게이트 결과 / Release gate result

- [x] `2026-09-14` 사전 확인: 제공 Room 335 음원의 0~3초 CPU 악기 제거 smoke — guitar+piano 제거,
  1 chunk, inference `3.476 s`, 44.1 kHz stereo PCM16 `529,244` bytes,
  peak `0.696726`, normalization `false`, 남은 partial 파일 없음
  (아래 31초 검증에 앞선 초기 기능 확인)
- [x] `2026-09-16` 실제 CPU 소스 검증: Room 335의 0~31초 guitar+piano 제거,
  2 chunks, 진행률 `39`회 단조 증가, inference `13.650 s`, 전체 `17.217 s`,
  44.1 kHz stereo PCM16 `1,367,100` frames. 합산 peak `1.045119`에서
  전 구간 gain `0.955872`를 적용해 출력 peak `32,734`로 정규화
- [x] 같은 소스 검증에서 원본 보존, 실제 추론 취소, 취소 후 출력·부분 파일 없음 확인;
  사용자 음원 업로드와 청감 품질 평가는 수행하지 않음
- [x] `2026-09-19` 전체 자동 테스트 `214 tests`, `48.577 s`, warnings-as-errors,
  compileall 통과
- [x] 실제 ABI 2 DLL의 float32/float64 경로 각 `15`개, 총 `30`개 창 비교 통과;
  최대 스펙트럼 오차 `2.1316e-14 dB`, stream stats·reset 통과.
  분할 입력·오류·폴백 회귀는 위 자동 테스트에 포함
- [x] 소스 자체 진단 통과: C++ ABI 2 float32/float64 parity, stream stats/reset,
  추천 `3`개, Reference `6`밴드, 개발자 소스 `11`개와 악기 제거 소스 포함
- [x] 이번 버전으로 제공 MP3 `252.61초`의 완성 FFT 창 `5,439개` 비교 통과;
  float32 직접 입력·카운터 확인, 최대 스펙트럼 오차 `1.2513e-10 dB`
- [x] `2026-09-19` 44.1 kHz·2채널·2,048-frame float32 DSP push 측정:
  C++ 중앙값 `0.1482 ms`, NumPy `0.65745 ms`, 약 `4.44배`; 경로별 `2,560`회,
  순서 교대와 warmup 포함. 동일 ABI 2의 float64 변환 대조군은 `0.1536 ms`이며
  v0.0.08 바이너리와의 비교가 아님. 호환 입력에서 push당 `32,768 bytes` 변환 할당 제거
- [x] 패키지 EXE 자체 진단 통과; 실제 C++ ABI 2 경로 확인
- [x] 숨김 Tk 자동 회귀에서 한·영 DSP 표시·작은 창 및 악기 제거 UI 검증 통과;
  1~5개 선택·20분 경계·취소·비덮어쓰기·임시 파일 정리는 자동 테스트에 포함
- [x] 패키지 GUI 실행과 악기 제거 탭 열기 확인; 해당 GUI에서 제거 작업은 실행하지 않음
- [ ] 전체 곡 패키지 UI end-to-end — `NOT RUN`: 사용자 Escape 요청으로 검증을
  중단했으며 자동 UI 회귀·소스 31초 추론·EXE 자체 진단으로 이를 대체하지 않음
- [ ] 첫 모델 다운로드, 네트워크 차단 실행, 실제 마이크/loopback 캡처·왕복 지연,
  CUDA 장치, 청감 품질, 코드 서명 — `NOT TESTED`

초기 ZIP의 manifest·소스·native 확인 뒤 최신 README와 staging 사본의 불일치를
발견해 문서와 QA를 다시 반영했습니다. 최종 게시 조건은 새 ZIP의 manifest·동일 소스·
DLL·고지·SHA-256·사용자 데이터 제외와 새 압축 해제 EXE 자체 진단 재검증입니다.
그 결과는 `QA_REPORT_v0.0.09.json`에 기록하며, 위 미실행 항목을 통과로 표시하지 않습니다.

### 최종 산출물 기록 / Final artifact record

배포 ZIP의 최종 해시는 ZIP 옆
`ToneMatchTMP-v0.0.09-SHA256SUMS.txt`, 내부 각 파일은 `MANIFEST.json`이 기준입니다.
`diagnostics/native-build.json`의 ABI·소스/DLL 해시와 `native-verification.json`의
수치 비교·측정값이 동일 빌드에 속하는지 확인한 뒤 업로드합니다.

## 0.0.08 — C++ live DSP engine migration

- 작업일 / Work dates: `2026-09-08–11 KST`; build date: `2026-09-10 KST`; final validation: `2026-09-11 KST`
- 상태 / Status: `BUILT AND VERIFIED — unsigned CPU portable developer preview`
- 기반 / Based on: v0.0.07 chord evidence and responsive analysis layout

### 이 버전에 속하는 변경 / Changes owned by this version

- 실시간 PCM 고정 누적 버퍼, 채널별 Hann FFT, 최근 4프레임 선형 파워 평활화를 C++17로 분리
- C ABI 1 및 ctypes로 DLL 호환성·타입·컨텍스트 수명·동시 종료를 관리
- 임의 길이 입력의 완성 FFT 창을 모두 처리하고 미완성 입력은 다음 블록까지 보존; 중지·reset에서는 폐기
- 역상 스테레오, NaN/Inf, 표시 하한, Nyquist와 출력 소유권에 대한 NumPy 기준 경로 비교
- 실제 C++/NumPy 선택과 폴백 사유를 기존 파형 제목 행에 한·영으로 표시
- 단일 SoundCard 캡처와 최신 프레임 1개 큐 유지; Python UI·AI·오프라인 분석·레시피·코드 분석은 그대로 유지
- 명시적으로 지정한 Zig 0.15.2 C++ 도구의 재빌드 경로, DLL/원본 C++/헤더/브리지/테스트/런타임 고지 배포
- 릴리스 빌드와 EXE 자체 진단은 실제 C++ 수치 검증을 요구하며 NumPy 폴백 통과로 대체하지 않음

### 검증 경계 / Verification boundary

이번 전환은 실시간 DSP 연산 구간입니다. C++ 장치 입출력, ASIO, WASAPI Exclusive,
하드 실시간 보장, 새로운 실시간 톤 특징/Match % 미터나 기기 프리셋 쓰기는 포함하지 않습니다.
Python 복사·잠금과 공유 모드 캡처가 남아 있으므로 DSP 처리 시간은 오디오 왕복 지연이 아닙니다.
파일·AI 분리는 그대로이며 DSP 벤치마크를 Demucs 또는 전체 곡 분석의 가속으로 표현하지 않습니다.

The native benchmark compares identical float32 PCM pushes, including the Python bridge,
FFT and smoothing, but excludes capture, GUI, AI and offline analysis. It is a local
measurement, not a latency guarantee. Native parity uses the existing NumPy reference.
User audio, stems and private analysis logs stay local and are excluded from public artifacts.

### 릴리스 게이트 결과 / Release gate result

- [x] Python 3.12 전체 자동 테스트 `162 tests`, warnings-as-errors, compileall 통과; native 건너뜀 0개
- [x] 실제 DLL C ABI·수치·수명·출력 버퍼 검증 24개, 앱 통합·한영 표시·최소 창 회귀 17개
- [x] 독립 읽기 검토에서 릴리스 차단 문제 없음; 추가 9개 설정·18개 출력의 NumPy 수치 비교 통과
- [x] 소스·패키지·새 압축 해제 EXE 자체 진단: 실제 C++ ABI 1·parity, 추천 3개, Reference 6밴드, 개발자 블록 11개
- [x] 사용자 제공 252.61초 MP3의 완성 FFT 창 `5,439개` 비교 통과; 최대 스펙트럼 오차 `1.2513e-10 dB`
- [x] 동일 44.1 kHz·2채널·2,048-frame float32 DSP push 벤치마크: C++ 중앙값 `0.1494 ms`, NumPy `0.6513 ms`, 약 `4.36배`; 각 2,560회, 교차 순서·warmup 포함
- [x] 실제 EXE의 Room 335 전체 AI 분석 완료 `01:45` / 재실행 `01:47`, 모델 캐시 재사용, 수치 진행·JSON 저장 성공
- [x] 실제 EXE 960×600 클라이언트 / 962×632 캡처 창에서 완료 footer·입력 스크롤·긴 저장 경로 상태 유지
- [x] 저장한 코드 JSON이 v0.0.07 EXE 결과와 정확히 일치; 원본 믹스 화성 참고 73개 타임라인, 정확도 주장은 없음
- [x] 새 ZIP의 manifest `4,476개`, 소스 입력 `41개`, DLL·C++/헤더·런타임 고지·SHA-256 일치; 음원·모델 가중치·공개 로그 개인 경로 없음
- [ ] 실제 마이크/loopback 캡처·왕복 지연, CUDA 장치, 네트워크 차단 실행, 코드 서명 — `NOT TESTED`

최종 문서 반영 뒤에도 새 압축 해제와 자체 진단을 반복합니다. 위 DSP 벤치마크는
AI/전체 곡 분석 또는 오디오 지연의 가속 결과가 아닙니다. 상세 결과는 `QA_REPORT_v0.0.08.json`에 기록합니다.

### 최종 산출물 기록 / Final artifact record

최종 해시는 ZIP 옆 `ToneMatchTMP-v0.0.08-SHA256SUMS.txt`가 기준이며 개별 파일은
`MANIFEST.json`으로 확인합니다. `diagnostics/native-build.json`에는 컴파일러 버전·옵션·
C++ 소스 해시·DLL 해시를, `native-verification.json`에는 수치 비교와 벤치마크를 기록합니다.

## 0.0.07 — Chord evidence and responsive analysis layout

- 작업일 / Work date: `2026-09-08 KST`
- 상태 / Status: `BUILT AND VERIFIED — unsigned CPU portable developer preview`
- 기반 / Based on: v0.0.06 analysis progress and Reference Compare

### 이 버전에 속하는 변경 / Changes owned by this version

- 스테레오 역상 상쇄를 피하는 채널별 피치 근거, 배음·잡음 억제, 반복 창의 코드 근거 확인
- 단음·잡음·짧은 불안정 후보를 미확정으로 보존하며 코드 근거 점수를 정답 확률과 구분
- 기타 stem이 매우 약하거나 코드 근거가 부족할 때 원본 믹스 화성을 별도로 보조 분석
- 원본 화성 참고는 기타 운지·역위·최저음 검출로 표현하지 않으며 톤 추천과 Reference PCM은 유지
- GUI·JSON·HTML에 분석 출처·진단·선택 구간의 원본 파일 시각·미확정 구간 표시
- 작업 표시줄을 제외한 Windows 작업 영역에 맞춘 창 크기, 고정 높이의 스크롤 상태 영역, 입력 스크롤 보정
- 긴 결과 제목과 내보내기 버튼의 줄 배치로 작은 창의 하단 잘림 개선

### 검증 경계 / Verification boundary

코드 검출 구간 비율은 정확도가 아닙니다. 정답 코드 악보가 없는 사용자 샘플은 실행·출처·안정성 검증에만 사용합니다.
원본 믹스에는 베이스·건반 등 여러 악기가 포함되며 기타 보이싱을 확인해 주지 않습니다.
음원·중간 stem·개인 분석 로그는 로컬에만 보관하고 공개 저장소와 ZIP에서 제외합니다.

Chord coverage is not accuracy. The supplied backing track has no verified ground-truth chord chart.
Mix harmony remains an explicitly labeled reference; tone recipes and Reference Compare still use the guitar stem.
CUDA hardware, microphone/loopback capture, offline network disabling and code signing are not validated in this patch.
No live feature meters, automatic EQ/preset writing, C++ engine, ASIO or WASAPI Exclusive were added.

### 릴리스 게이트 결과 / Release gate result

- [x] Python 3.12 전체 자동 테스트 `121 tests`, warnings-as-errors, compileall 통과
- [x] 소스·패키지·새 압축 해제 EXE 자체 진단 `ok: true`, 추천 3개, Reference 6밴드, 개발자 블록 11개
- [x] 사용자 제공 252.61초 MP3 전체 CPU 분석: 소스 `104.844초`, EXE 표시 `01:47`; 모델 캐시 재사용
- [x] 실제 EXE의 단계 진행률·완료 상태·원본 화성 참고·미확정 구간·JSON 저장 확인
- [x] 원본 화성 후보 38구간, 전체 타임라인 73구간; 421창 중 79창에 반복 코드 근거, 그 외 미확정 — 정답률 아님
- [x] 소스와 실제 EXE JSON의 코드 결과 정확히 일치; 기타 운지·slash-bass 주장 없음
- [x] 실제 EXE 960×600 클라이언트 창에서 완료 footer·폼 스크롤·긴 저장 경로 상태 유지
- [x] 숨긴 Tk 960×600 / 1024×688 / 1280×640, scaling 2.0, 한/영, 긴 완료·오류 문자열 회귀
- [x] 새 ZIP 압축 해제 후 manifest 4,447개 크기·SHA-256, 필수 소스 일치, 모델 가중치·공개 로그 개인 경로 없음
- [x] 읽기 전용 코드·문서 감사에서 릴리스 차단 문제 없음; 이전 버전 이력 불변
- [ ] 정답 악보 대비 코드 채보 정확도, 실제 CUDA·마이크/loopback 캡처·네트워크 차단·코드 서명 — `NOT TESTED`

샘플의 분리 기타 RMS는 약 −63.25 dBFS였습니다. 검출 구간 수는 원본 믹스의 참고 후보이며
기타 보이싱이나 톤 추천의 정확성을 보증하지 않습니다. 확정 결과와 한계는 `QA_REPORT_v0.0.07.json`에 기록합니다.

### 최종 산출물 기록 / Final artifact record

최종 EXE·ZIP·자체 진단·manifest·공개 빌드 로그 해시는 ZIP 옆
`ToneMatchTMP-v0.0.07-SHA256SUMS.txt`가 기준입니다. ZIP 내부 개별 파일의 크기·해시는
`MANIFEST.json`으로 확인합니다. 문서 변경 후에도 새 압축 해제 검증을 반복합니다.

## 0.0.06 — Reference spectrum versus live Current

- 작업일 / Work dates: `2026-09-06–07 KST`; final build date: `2026-09-07 KST`
- 상태 / Status: `BUILT AND VERIFIED — unsigned CPU portable developer preview`
- 기반 / Based on: v0.0.05 live input spectrum analyzer and bounded latest-frame monitor

### 이 버전에 속하는 변경 / Changes owned by this version

- 파일 분석에 실제 사용한 PCM에서 레벨 정규화 Reference 주파수 프로필 생성·결과 저장
- 풀믹스는 Demucs guitar stem, 분리 생략은 디코딩한 로컬/녹음 소스를 Reference로 사용
- 기존 v0.0.05 WASAPI 실시간 모니터의 최신 프레임을 Current로 재사용
- Low, Low Mid, Mid, Presence, Treble, Air 6밴드의 `Reference | Current | Δ` 표시
- Reference와 Current의 샘플레이트가 달라도 공통 주파수 그리드로 보간하고 전체 power를 각각 정규화
- 0 dB 중심 주파수별 `Δ(Current−Reference)` 그래프와 무음·비유한 입력·나이퀴스트 경계 처리
- 기준 프로필·밴드 집계·실시간 비교·Tk 표시의 실제 장치 없는 결정론적 회귀 범위
- 전체 단계 수치 %·경과 시간, 모델 실제 다운로드 수신량과 Demucs 내부 완료 블록의 음원 처리 초 표시
- 입력 옵션을 스크롤해도 분석 버튼·진행률·현재 단계가 항상 보이는 고정 영역
- 콘솔 없는 EXE의 `stdout/stderr=None` 보호 및 HF 오류를 legacy 출력 오류로 덮던 모델 로딩 경로 수정
- 캐시 우선 safetensors 로드, 모델 오류 원인 분류, 내부 블록 취소와 미완성 출력 정리

### 검증 경계 / Verification boundary

Reference Compare는 파일 분석이 만든 Reference와 기존 실시간 모니터의 Current를
레벨 정규화해 비교합니다. Δ 부호는 항상 `Current−Reference`입니다. 전체 입력
게인을 맞추거나 원곡 장비·DSP를 복원하는 기능이 아니며, 통계적 정확도 또는
Match %로 표현하지 않습니다. 참고 URL은 외부 브라우저 열기와 출처 기록 전용이고
URL의 오디오를 다운로드·분석하지 않습니다.

Live Brightness, Body, Gain, Compression, Ambience, Match % 미터, 자동 EQ/TMP
파라미터 추천·적용, 프리셋 쓰기, C++ 오디오 엔진, ASIO와 WASAPI Exclusive는
v0.0.06에 포함되지 않습니다.

전체 %는 처리 단계에 배정한 진행률이며 남은 시간의 비율이나 ETA가 아닙니다.
첫 모델 다운로드의 실제 수신량과 캐시 재사용 분석을 별도로 검증했습니다.

### 릴리스 게이트 결과 / Release gate result

- [x] 앱·spec·Windows 파일 정보·빌드 스크립트의 `0.0.06` 동기화 확인
- [x] Python 3.12 경고-as-error 전체 자동 테스트 통과 — `80 tests`
- [x] 소스 자체 진단 `ok: true`, Reference Compare, 3 recipes, 11 developer blocks
- [x] Windows WASAPI 장치 열거 — 4개(입력 1, loopback 3), 실제 오디오 캡처 없음
- [x] 패키지 EXE 자체 진단 및 새 압축 해제 EXE 독립 자체 진단 통과
- [x] 새 임시 폴더 ZIP 압축 해제와 `MANIFEST.json` 4,446개 파일별 크기·SHA-256 재검증
- [x] 필수 v0.0.06 소스·테스트·FFmpeg 포함, 모델 가중치 없음, 공개 로그 개인 경로 없음
- [x] 제공 MP3 252.61초 전체 CPU 분석: 소스 첫 모델 다운로드 포함 109.204초, EXE 캐시 재사용 화면 `01:42`, 추천 3개와 기준 6대역 표시
- [x] EXE 창에서 소수점 진행률·경과 시간·처리한 음원 초·완료 상태·Reference Compare 시각 확인
- [x] 숨긴 Tk 1080×720 한·영 화면의 고정 진행 영역과 긴 상태 문자열 회귀 테스트
- [ ] 실제 마이크/loopback Reference Compare, 네트워크 차단 상태의 실행과 코드 서명 — `NOT TESTED`
- [ ] 실제 CUDA GPU 추론 — `NOT TESTED: CPU-only release environment unless later verified`

### 최종 산출물 기록 / Final artifact record

ZIP은 자기 자신의 해시를 내부 문서에 넣을 수 없으므로 최종 값은 ZIP과 함께 배포할
`ToneMatchTMP-v0.0.06-SHA256SUMS.txt`를 기준으로 합니다. 내부 개별 파일 크기와
해시는 `MANIFEST.json`에 있습니다. 내부 문서를 최종 반영한 뒤에도 압축 해제
검증을 다시 실행하고, 통과한 바이트만 업로드합니다.

| 산출물 | 바이트 | SHA-256 | 검증 |
|---|---:|---|---|
| `ToneMatchTMP-v0.0.06.exe` | `MANIFEST.json` | 형제 체크섬 파일 | package / fresh-extract self-test |
| `ToneMatchTMP-v0.0.06-Windows-x64-Portable-Dev.zip` | GitHub release asset | 형제 체크섬 파일 | fresh-extract manifest verification |
| `ToneMatchTMP-v0.0.06-SELF-TEST.json` | `MANIFEST.json` | 형제 체크섬 파일 | `ok: true` |
| `ToneMatchTMP-v0.0.06-build.log` | `MANIFEST.json` | 형제 체크섬 파일 | private-path audit |

샘플은 반주 음원으로 분리 guitar stem이 약했습니다(RMS 약 −63.25 dBFS).
위 결과는 실행·진행률 검증이며 원곡 톤 복원의 정확성을 보증하지 않습니다.
사용자 음원과 로컬 분석 로그는 공개 ZIP 또는 저장소에 포함하지 않았습니다.

ZIP 내용이나 문서를 바꾸면 형제 체크섬과 manifest를 반드시 다시 계산합니다.

### 권장 로그 생성 / Suggested build log

```powershell
$buildLog = Join-Path (Get-Location) "ToneMatchTMP-v0.0.06-BUILD.log"
Start-Transcript -LiteralPath $buildLog -Force
try {
    .\build.ps1
} finally {
    Stop-Transcript
}
```

## 0.0.05 — Live input spectrum analyzer

- 작업일 / Work date: `2026-09-05 KST`
- 상태 / Status: `BUILT AND VERIFIED — unsigned CPU portable developer preview`
- 기반 / Based on: v0.0.04 GPU diagnostics, native NumPy optimization, and route-aware recipe pipeline

### 이 버전에 속하는 변경 / Changes owned by this version

- 선택한 Windows 오디오 입력 또는 PC 재생음 loopback의 실시간 모니터링
- 2,048 샘플 블록의 입력 파형과 20 Hz~20 kHz 로그 주파수 스펙트럼 표시
- RMS·Peak dBFS와 스펙트럼 중심 주파수 수치 표시
- 좌우 역상 신호가 사라지지 않는 채널별 NumPy FFT 파워 평균과 Hann 창 dBFS 보정
- 무음·NaN·무한대 입력의 안전한 표시 하한 처리와 나이퀴스트 주파수 제한
- 최근 4프레임의 선형 파워 평활화, 최신 프레임 하나만 보관하는 bounded UI 큐
- worker 스레드와 Tk UI 분리, 세션 ID 기반 낡은 이벤트 차단과 중지 후 자원 정리
- 녹음·AI 분석·하드웨어 검사·언어 전환과 실시간 장치 사용의 상호 배타 제어
- 스펙트럼 DSP·스트림·Tk Canvas를 실제 오디오 캡처 없이 검증하는 결정론적 테스트

### 검증 경계 / Verification boundary

v0.0.05는 Python 조정 계층과 NumPy의 컴파일된 FFT 연산을 사용합니다. ASIO,
WASAPI Exclusive, 하드 실시간 콜백과 C++ 엔진은 이 버전에 포함되지 않습니다.
실시간 스펙트럼은 선택한 원시 입력의 시각화이며, Demucs 분리나 톤 레시피 추천에
직접 연결되지 않습니다.

The analyzer uses Python orchestration and NumPy's compiled FFT operations. ASIO,
WASAPI Exclusive, hard-real-time callbacks, and a C++ engine are not part of this
release. It visualizes the selected raw input and does not feed Demucs or recipes yet.

Windows WASAPI 장치 열거는 통과했지만 사적 시스템 소리나 마이크를 의도치 않게
수집하지 않도록 실제 블록 캡처는 자동 QA에서 수행하지 않았습니다. 패키지 GUI의
수동 시각 점검도 미실행이며, mapped Tk 창에서 수치와 두 Canvas 렌더링을 자동 검증했습니다.

### 릴리스 게이트 결과 / Release gate result

- [x] 앱·spec·Windows 파일 정보·빌드 스크립트의 `0.0.05` 동기화
- [x] Python 3.12에서 경고를 오류로 처리한 최종 자동 테스트 `46/46` 통과
- [x] 소스 자체 진단 `ok: true`, 레시피 3개·개발자 블록 11개·FFmpeg 분석 확인
- [x] Windows WASAPI 장치 열거: 입력 1개, loopback 3개
- [x] 합성 스테레오 2,048 샘플 FFT·평활화 2,000회 처리 관찰값 평균 `0.7081 ms/frame`
- [x] 패키지 EXE 자체 진단 `ok: true`, 앱 버전·레시피 3개·개발자 블록 11개 확인
- [x] 새 임시 폴더 ZIP 압축 해제와 `MANIFEST.json` 파일 `4,443/4,443` 크기·SHA-256 재검증
- [x] 필수 v0.0.05 소스·테스트·FFmpeg 포함, 모델 가중치 없음, 공개 로그 개인 경로 없음
- [ ] 실제 마이크/loopback 블록 캡처, 패키지 GUI 수동 시각 점검과 코드 서명
- [ ] 실제 CUDA GPU 추론 — `NOT TESTED: CPU-only release environment`

### 최종 산출물 기록 / Final artifact record

ZIP은 자기 자신의 해시를 내부 문서에 넣을 수 없으므로, 모든 최종 바이트·SHA-256은
ZIP과 함께 배포하는 `ToneMatchTMP-v0.0.05-SHA256SUMS.txt`를 기준으로 합니다.
`MANIFEST.json`은 ZIP 내부 각 파일을 별도로 검증합니다.

| 산출물 | 바이트 | SHA-256 | 검증 |
|---|---:|---|---|
| `ToneMatchTMP-v0.0.05.exe` | 형제 체크섬 파일에서 확인 | 형제 체크섬 파일에서 확인 | 패키지 자체 진단 통과 |
| `ToneMatchTMP-v0.0.05-Windows-x64-Portable-Dev.zip` | 형제 체크섬 파일에서 확인 | 형제 체크섬 파일에서 확인 | 새 임시 폴더 압축 해제·manifest 재검증 |
| `ToneMatchTMP-v0.0.05-SELF-TEST.json` | 형제 체크섬 파일에서 확인 | 형제 체크섬 파일에서 확인 | `ok: true` |
| `ToneMatchTMP-v0.0.05-build.log` | manifest/형제 체크섬 파일에서 확인 | manifest/형제 체크섬 파일에서 확인 | 사용자 홈·프로젝트 경로 일반화 |

ZIP 내용을 바꾸거나 문서를 갱신하면 형제 체크섬과 manifest를 반드시 다시 계산합니다.

### 권장 로그 생성 / Suggested build log

```powershell
$buildLog = Join-Path (Get-Location) "ToneMatchTMP-v0.0.05-BUILD.log"
Start-Transcript -LiteralPath $buildLog -Force
try {
    .\build.ps1
} finally {
    Stop-Transcript
}
```

## 0.0.04 — Compute diagnostics and route-aware Amp/Cab

- 작업일 / Work date: `2026-09-04 KST`
- 상태 / Status: `BUILT AND VERIFIED — unsigned CPU portable developer preview`
- 기반 / Based on: v0.0.03 portable developer handoff and experimental chord/voicing pipeline

### 이 버전에 속하는 변경 / Changes owned by this version

- Demucs 기타 분리의 `auto`/`cpu`/`cuda` 선택, CUDA 미지원 자동 CPU 폴백과 설정 유지
- CUDA 빌드·GPU 모델/연산 능력·총/여유 VRAM을 UI가 멈추지 않도록 조회하는 성능 진단
- 실제 선택 장치, 전체/조각별 추론 시간, 실시간 배수와 최대 GPU 메모리 결과 기록
- 코드·보이싱 반복 계산 캐시와 NumPy 벡터 연산을 통한 컴파일된 네이티브 DSP 경로 최적화
- FRFR/헤드폰/USB/PA, 실제 캐비닛용 파워앰프, 기타 앰프 전면 입력별 Amp/Cab 포함 규칙·적용 순서 분리
- FRFR Cabinet 컷과 중복되던 독립 EQ 제거, 실제 캐비닛 경로에서 기준 Cabinet 비교 정보 보존
- CPU 포터블과 분리된 `requirements-cuda126.txt`/`enable_cuda.ps1` 기반 NVIDIA CUDA 소스 환경 절차
- 전체 C++ 재작성 대신 후속 실시간 콜백·링 버퍼·FFT·ASIO만 C++ 경계로 두는 설계 방향

### 검증 경계 / Verification boundary

포터블 EXE는 CPU 런타임을 포함합니다. 이 개발 PC에는 CUDA 지원 GPU가 없어 실제
GPU Demucs 추론, VRAM 사용량과 CPU/GPU 음원 비교는 하드웨어 검증하지 못했습니다.
CUDA 분기 mock 테스트와 실제 CPU 폴백 결과를 GPU 검증으로 표현하지 않습니다.
호환 NVIDIA PC에서 별도 CUDA 환경을 설치한 뒤 실제 짧은 분리, 메모리 회수와 취소를
추가 검증해야 합니다.

The portable EXE contains the CPU runtime. No CUDA-capable GPU was available on
the release machine, so real GPU inference, VRAM use, and CPU/GPU output comparison
remain unverified. Mock branch coverage and real CPU fallback are not GPU validation.

C++ 실시간/ASIO 엔진은 로드맵이며 v0.0.04 산출물에는 포함되지 않습니다. 현재
오프라인 앱은 Python이 조정하고 NumPy/PyTorch의 컴파일된 네이티브 연산을 사용합니다.

### 릴리스 게이트 결과 / Release gate result

- [x] 모든 버전 파일·배포 문서의 `0.0.04` 동기화 확인
- [x] 출력 경로별 Amp/Cab 계약과 Cabinet 컷 비중복 회귀 테스트 통과
- [x] 자동/CPU/CUDA 장치 결정과 진단 데이터 구조 회귀 테스트 통과
- [x] Python 3.12에서 최종 자동 테스트 `26/26` 통과
- [x] 소스·패키지 EXE 자체 진단 모두 `ok: true`
- [x] 새 임시 폴더 ZIP 압축 해제와 `MANIFEST.json` 파일별 크기·SHA-256 재검증
- [x] EXE·ZIP·자체 진단·manifest·공개 빌드 로그 SHA-256을 형제 체크섬 파일에 기록
- [ ] 실제 CUDA GPU 추론 — `NOT TESTED: no compatible GPU on this release PC`
- [ ] 실제 개인 PC 재생음 loopback 수동 테스트와 코드 서명

### 최종 산출물 기록 / Final artifact record

ZIP은 자기 자신의 해시를 내부 문서에 넣을 수 없으므로, 모든 최종 바이트·SHA-256은
ZIP과 함께 배포하는 `ToneMatchTMP-v0.0.04-SHA256SUMS.txt`를 기준으로 합니다.
`MANIFEST.json`은 ZIP 내부 각 파일을 별도로 검증합니다.

| 산출물 | 바이트 | SHA-256 | 검증 |
|---|---:|---|---|
| `ToneMatchTMP-v0.0.04.exe` | 형제 체크섬 파일에서 확인 | 형제 체크섬 파일에서 확인 | 패키지 자체 진단 통과 |
| `ToneMatchTMP-v0.0.04-Windows-x64-Portable-Dev.zip` | 형제 체크섬 파일에서 확인 | 형제 체크섬 파일에서 확인 | 새 임시 폴더 압축 해제·manifest 재검증 |
| `ToneMatchTMP-v0.0.04-SELF-TEST.json` | 형제 체크섬 파일에서 확인 | 형제 체크섬 파일에서 확인 | `ok: true` |
| `ToneMatchTMP-v0.0.04-build.log` | manifest/형제 체크섬 파일에서 확인 | manifest/형제 체크섬 파일에서 확인 | 사용자 홈·프로젝트 경로 일반화 |

ZIP 내용을 바꾸거나 문서를 갱신하면 형제 체크섬과 manifest를 반드시 다시 계산합니다.

### 권장 로그 생성 / Suggested build log

```powershell
$buildLog = Join-Path (Get-Location) "ToneMatchTMP-v0.0.04-BUILD.log"
Start-Transcript -LiteralPath $buildLog -Force
try {
    .\build.ps1
} finally {
    Stop-Transcript
}
```

## 0.0.03 — Portable developer handoff

- 작업일 / Work date: `2026-09-03 KST`
- 상태 / Status: `BUILT AND VERIFIED — unsigned portable developer preview`
- 기반 / Based on: v0.0.02 audio-analysis and recording pipeline

### 이 버전에 속하는 변경 / Changes owned by this version

- 재현 가능한 다른-PC 재개 절차와 포터블 개발 ZIP 구성
- 한국어/English 개발 인수인계 문서
- 빌드·자체 진단·실행 로그를 남기고 전달하는 기준
- 버전별 산출물 크기·SHA-256을 누적하는 이 파일
- NumPy 기반 코드/보이싱 분석(실험)
- 보이싱 결과를 톤 레시피와 분리하고 오검출/낮은 신뢰도를 명시하는 테스트·문구

### 코드/보이싱 실험의 경계 / Experimental voicing boundary

목표는 기타 stem의 안정적인 프레임에서 피치 클래스, 코드 후보, 베이스 음, 음역/보이싱 단서를 보수적으로 요약하는 것입니다. 완전한 다성음 채보, 타브 생성, 연주 채점 또는 확정 코드 판정이 아닙니다. 왜곡, 벤딩, 드롭 튜닝, 카포, 잔여 베이스·건반과 분리 인공음은 결과를 흔들 수 있으므로 낮은 신뢰도를 그대로 표시해야 합니다.

The goal is a conservative summary of pitch classes, chord candidates, bass note, and register/voicing cues from stable guitar-stem frames. It is not full polyphonic transcription, tablature, performance grading, or an authoritative chord chart.

### 릴리스 게이트 결과 / Release gate result

- [x] `catalog.APP_VERSION`, 최신 `CHANGELOG`, `version_info.txt`, spec와 배포 문서가 `0.0.03`
- [x] 고정된 `requirements.txt`와 spec가 NumPy, PyInstaller, Demucs, PyTorch, SoundCard 및 앱 모듈을 포함
- [x] 제3자 고지·런타임 라이선스 인벤토리 포함; AI 모델 가중치는 의도적으로 제외
- [x] 언어·장치·녹음·취소·보이싱 UI와 엔진 연결 완료
- [x] Python 3.12.13에서 자동 테스트 `16/16` 통과
- [x] 소스 자체 진단과 패키지 EXE 자체 진단 모두 `"ok": true`; 개발자 블록 `11/11`
- [x] 실제 Demucs 첫 다운로드와 캐시 재사용, 기타 유사 오디오 end-to-end 분석, 장치 열거, 합성 보이싱 점검
- [x] 포터블 stage에서 사용자 오디오·영상, AI 모델 가중치, Python 캐시가 없음을 검사
- [x] EXE·자체 진단·공개용 빌드 로그 SHA-256 기록; 최종 ZIP 해시는 동봉된 형제 체크섬 파일에 기록
- [ ] 실제 개인 PC 재생음을 녹음하는 loopback 수동 테스트와 코드 서명

실제 재생음 녹음은 사용자의 사적 오디오를 의도치 않게 수집하지 않도록 자동 QA에서 수행하지 않았습니다. 장치 열거는 Windows WASAPI에서 통과했습니다. GPU 추론은 이번 CPU 배포 범위에 포함하지 않습니다.

### 최종 산출물 기록 / Final artifact record

ZIP은 자기 자신의 해시를 내부 문서에 넣을 수 없으므로, ZIP과 함께 배포하는 `ToneMatchTMP-v0.0.03-SHA256SUMS.txt`를 최종 기준으로 사용합니다.

| 산출물 | 바이트 | SHA-256 | 검증 |
|---|---:|---|---|
| `ToneMatchTMP-v0.0.03.exe` | 39,267,061 | `879E9855FEF8DF56D9D0B83CDADF5A87A938A3085231944F550E3370CCF4A2DD` | 패키지 자체 진단 통과 |
| `ToneMatchTMP-v0.0.03-Windows-x64-Portable-Dev.zip` | 체크섬 파일에서 확인 | 체크섬 파일에서 확인 | 새 임시 폴더 압축 해제·manifest 재검증 |
| `ToneMatchTMP-v0.0.03-SELF-TEST.json` | 578 | `455DB5C4867456E81011B80B0F5FB7247DAC8184EC3FF3377C6FE1D206664F85` | `ok: true` |
| `ToneMatchTMP-v0.0.03-build.log` | 24,166 | `D30414A979D46FA78C87FFA15A03E7F4AA2DDCD170002CC9F34AA8501C7F1404` | 일반·repr 형식 사용자 홈·프로젝트 경로 일반화 |

최초 패키징 스크립트는 GUI 하위 시스템 EXE 호출이 종료 전에 반환하는 Windows 동작 때문에 자체 진단 파일을 너무 일찍 읽었습니다. `Start-Process -Wait -WindowStyle Hidden`으로 수정했고 같은 EXE의 자체 진단을 다시 통과시킨 뒤 패키징을 재개했습니다.

### 권장 로그 생성 / Suggested build log

```powershell
$buildLog = Join-Path (Get-Location) "ToneMatchTMP-v0.0.03-BUILD.log"
Start-Transcript -LiteralPath $buildLog -Force
try {
    .\build.ps1
} finally {
    Stop-Transcript
}
```

로그에는 테스트 요약, Python/핵심 패키지 버전, PyInstaller 결과와 자체 진단 결과를 남깁니다. 공유 전 사용자 이름이 포함된 절대 경로, 오디오 파일명, 토큰, 프록시와 계정 정보를 지웁니다.

## 0.0.02 — AI isolation and recording integration

- 소스 이정표 날짜 / Source milestone: `2026-09-02 KST`
- 상태 / Status: 기능 범위를 0.0.03 포터블 개발 패키지로 승계; 독립 최종 ZIP/해시 기록 없음

### 이 버전에 속하는 변경 / Changes owned by this version

- 한국어/English 실시간 전환과 언어별 표시
- 확장 가능한 멀티이펙터 프로필과 Tone Master Pro 전용 활성 지원
- 45초 제한을 최대 20분으로 확장; 끝 `0`/빈칸 전체 처리
- Demucs `htdemucs_6s` 6-stem 모델의 guitar stem만 DSP 분석
- 30초 외부 조각 처리, 진행률과 조각 경계 취소
- Windows WASAPI loopback PC 재생음과 오디오 입력 녹음
- 첫 모델 다운로드, Hugging Face 사용자 캐시 상태와 오류 안내
- 긴 CPU 분석, stem 누출/인공음과 자동 프리셋 쓰기 부재 고지

These language/device, 20-minute, Demucs guitar-stem, Windows recording, and cancellation changes belong to v0.0.02 even when delivered inside the later v0.0.03 portable package.

## 0.0.01 — Initial private preview

- 빌드일 / Build date: `2026-09-02 KST`
- 상태 / Status: 검증된 최초 비공개 프리뷰
- 대상 / Target: Tone Master Pro firmware 1.8.58, Model Guide Rev. J
- 자체 진단 / Self-test: `ok: true`, FFmpeg analysis true, developer source blocks 9/9, recipes 3

| 산출물 | 바이트 | SHA-256 |
|---|---:|---|
| `ToneMatchTMP-v0.0.01.exe` | 61,766,971 | `4334B61D0C79BF7EC1B93670598932C3C38A4D9D388505EE7356CBBA99CEB212` |
| `ToneMatchTMP-v0.0.01-SOURCE.zip` | 38,846,230 | `FE168381F902851AC04B671F9D64382CC7D1B991ED723D7605C917BE08FCC797` |
| `ToneMatchTMP-v0.0.01-SELF-TEST.json` | 247 | `51A0FAB92AD0C8EF68925C0E46FAFC2BA113A08024D10DCCBD5E29E8B816AD89` |

### 주요 범위 / Main scope

- 로컬 오디오 3~45초 NumPy DSP 특징 분석
- Tone Master Pro 템플릿 상위 3개
- 픽업·풀믹스·출력 보정
- JSON, 독립형 HTML과 클립보드 레시피
- 처리 다이어그램, 로그, 클릭형 한글 소스와 변경 기록
- YouTube 주소는 참고/브라우저 열기 전용

## 모든 다음 빌드의 기록 규칙 / Rules for every later build

1. 버전별 기능 경계를 섞지 않고 새 항목을 맨 위에 추가합니다.
2. 앱 버전, changelog, Windows 버전 리소스, EXE·ZIP 이름과 문서를 동기화합니다.
3. 테스트와 자체 진단을 통과한 정확한 소스에서만 EXE와 ZIP을 만듭니다.
4. ZIP을 새 임시 폴더에 풀어 누락 파일·절대 경로 의존성을 다시 확인합니다.
5. 모든 산출물이 닫힌 뒤 SHA-256을 계산합니다. ZIP 내용을 바꾸면 해시를 다시 계산합니다.
6. AI 가중치, `.venv`, `build`, `dist`, 캐시, 사용자 오디오·결과·로그 원본과 자격 증명을 제외합니다.
7. 로그가 실패를 포함하면 성공 빌드로 덮어쓰지 말고 실패 원인과 후속 빌드를 별도 기록합니다.
8. 코드 서명 여부와 Windows 경고 가능성을 명시합니다.
