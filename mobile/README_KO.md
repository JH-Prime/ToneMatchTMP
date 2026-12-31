# ToneMatch TMP 모바일 0.1.27 · 개발자 미리보기 1

휴대폰에 설치해 쓰는 Flutter 앱입니다. 인터넷 연결이나 로그인 없이 기기의 파일을 엽니다. 데스크톱의 AI 분석, 음원 분리, 링크 가져오기는 포함하지 않습니다.

## 사용 방법

1. PC나 Mac의 ToneMatch TMP에서 **코드 분석 → JSON 저장**으로 결과를 저장합니다. 원본 음원과 JSON을 휴대폰의 파일 앱으로 복사합니다.
2. **코드표**에서 JSON과 해당 음원을 각각 엽니다. 원본에서 일부만 분석했다면 분석 시작 시각을 포함하므로 같은 전체 파일을 선택합니다. 재생을 누르면 위치에 따라 현재 코드가 바뀝니다. 코드 줄을 눌러 이동하고 연필로 실음 코드를 수정합니다.
3. 표시되는 연주 코드는 실음에 이조 반음 수를 더한 다음 카포 프렛을 뺀 값입니다. 분수코드의 베이스도 같이 바뀝니다. 재생 중인 파일의 음높이는 그대로입니다. 미확정은 물음표, 쉼은 가로선으로 표시합니다.
4. **블록 연습**은 파일 없이 쓸 수 있습니다. 빈칸에서 근음과 종류를 고르고 마디를 추가합니다. 최대 16마디이며 한 마디당 코드 하나입니다. 3/4와 4/4는 4분음표, 6/8은 점4분음표 기준으로 40~240 BPM을 설정합니다. 재생을 누르면 선택한 코드와 박을 기기에서 합성해 반복합니다.
5. 마지막 코드표 하나와 연습 구성을 앱 안에 자동으로 저장합니다. 다른 코드표로 교체하면 이전 수정은 없어집니다. 원본 JSON은 바뀌지 않습니다. 앱을 다시 열면 음원을 다시 선택합니다. 앱 삭제 시 저장한 편집과 설정이 지워질 수 있습니다.

최대 8 MiB의 TMP 분석 결과와 연습 JSON v1·v2를 읽습니다. 연습 JSON은 코드표에 한 번의 진행으로 불러오며 카운트인과 반복은 제외합니다. 오디오 형식 지원은 기기별로 다릅니다. 파일 선택기가 만든 임시 사본은 운영체제의 캐시에 남을 수 있습니다. 앱에서 음원이나 분석 결과를 서버로 전송하지 않습니다.

## Android

`ToneMatchTMP-v0.1.27-Android-test.apk`를 휴대폰으로 복사해 파일 앱에서 선택합니다. 출처와 SHA-256을 확인하고 기기의 설치 정책을 따르세요. 이번 빌드 전용 테스트 키를 사용했습니다. 스토어용 서명이 없고 다른 테스트 빌드와 키가 다르면 덮어쓰기 설치가 불가능할 수 있습니다.

## iPhone

`ToneMatchTMP-v0.1.27-iOS-unsigned.zip`에는 iPhone용 arm64 Runner.app이 있습니다. 이 파일만으로는 실기기에 설치할 수 없습니다. 서명용 키를 앱에 넣지 않습니다.

1. Mac에 Xcode와 Flutter 3.50.4를 준비하고 소스 ZIP을 풉니다. 터미널에서 `mobile` 폴더에 들어가 `flutter pub get --enforce-lockfile`, `flutter build ios --release --no-codesign`을 실행합니다.
2. `ios/Runner.xcworkspace`를 Xcode에서 열고 Settings의 Accounts에 본인 Apple 계정을 추가합니다. Runner 타깃의 Signing & Capabilities에서 자동 서명과 본인 Team을 선택합니다. 필요하면 Bundle Identifier를 본인만의 고유값으로 바꿉니다.
3. iPhone을 연결하고 개발자 모드를 허용한 뒤 기기를 대상으로 선택합니다. Product → Scheme → Edit Scheme → Run에서 빌드 구성을 Release로 지정하고 실행합니다. 무료 개인용 서명은 만료 후 다시 빌드해야 합니다.

[Apple 개인 기기 테스트](https://developer.apple.com/support/compare-memberships/) · [Flutter iOS 환경](https://docs.flutter.dev/platform-integration/ios/setup) · [Android 빌드](https://docs.flutter.dev/deployment/android)

## 개발자 검증

`flutter pub get --enforce-lockfile` 후 `flutter analyze --no-pub`와 `flutter test --no-pub`를 실행합니다. Android SDK 또는 Xcode가 준비된 환경에서 각각 `bash tool/build.sh android` 또는 `bash tool/build.sh ios`로 패키지를 확인합니다. 결과와 SHA-256은 out에 생성됩니다. 운영체제별 실기기 테스트와 실제 재생은 별도로 확인해야 합니다.
