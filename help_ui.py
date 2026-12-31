"""Field-specific, offline help. Every topic contains a Korean and an English pair."""
from pathlib import Path
import sys
import tkinter as tk
from tkinter import ttk

from i18n import ui_font_family

HELP = {
    'youtube': (
        ('YouTube 링크 분석', 'YouTube와 권리자가 다운로드·분석을 허용한 영상만 이용하세요. 주소를 복사해 링크 붙여넣기를 누른 뒤 분석을 시작하세요. 브라우저나 녹음이 필요 없습니다. 링크에 시작 시각이 있으면 반영하며 직접 바꿀 수 있습니다. 처음에는 GitHub에서 도구를 받고 검증합니다. 공개 영상도 서비스 제한으로 실패할 수 있습니다. 최대 256 MiB이며 임시 음원은 정상 종료 시 삭제합니다.'),
        ('Analyze a YouTube link', 'Use only if YouTube and the rights holder permit downloads and analysis. Copy the link, click Paste and start analysis. No browser or recording required. You can edit the link start time. First use retrieves verified tools from GitHub. Public videos can still be unavailable. Temporary audio is limited to 256 MiB and removed on normal exit.')),
    'ui.tone_stems': (
        ('톤 분석과 동시에 분리', '믹서에서 먼저 들을 악기를 선택하세요. 선택한 악기는 솔로로 켜집니다. 나머지 채널도 같은 구간에서 바로 조절할 수 있습니다. 아무것도 고르지 않으면 믹서용 파일을 만들지 않습니다. 기타 단독 입력과 코드 전용 분석에서는 생략합니다.'),
        ('Separate during tone analysis', 'Choose what to solo in the mixer. All six tracks remain adjustable for this excerpt. Leave everything unchecked to skip mixer storage. This option is off for isolated guitar and chords only.')),
    'shapes': (
        ('연주 코드와 실음', '모든 줄을 같은 간격으로 내리거나 올린 값과 카포 위치를 고르세요. 큰 글씨는 연주 코드, 작은 글씨는 실제 소리입니다. 수정은 실음 기준입니다. 드롭 D처럼 일부 줄만 바꾸는 튜닝은 지원하지 않습니다.'),
        ('Shapes and concert pitch', 'Set the tuning shift for all strings and the capo fret. Play the large chord. The smaller label and edits use concert pitch. Individual string tunings such as drop D are not represented.')),
    'source': (
        ('처음 분석하기', '코드 진행을 보려면 코드 분석을, 기타 소리를 맞추려면 톤 분석을 고르세요.\n\n파일을 선택한 뒤 분석을 시작하세요. 처음에는 짧은 구간으로 시험하면 결과를 비교하기 쉽습니다.'),
        ('First analysis', 'Choose chord analysis for a progression or tone analysis to match a guitar sound.\n\nChoose a file and start analysis. Try a short passage first to compare results.')),
    'priority': (
        ('근음과 코드명', '화음의 중심음을 빠르게 보려면 근음 중심을, 화음의 종류까지 보려면 코드명 중심을 고르세요.\n\nC/E의 근음은 C이고 낮게 연주하는 음은 E입니다.'),
        ('Roots and names', 'Use Root first for harmonic roots and Chord name first for chord quality and inversions.\n\nIn C/E the root is C and the bass is E.')),
    'method': (
        ('코드 분석 방식 고르기', '상세 코드는 Chordino, 근음은 ChordFormer를 추천합니다. 장·단화음은 madmom, 두 방식의 결과를 함께 활용하려면 madmom + Chordino를 고르세요.'),
        ('Choosing a method', 'Try Chordino for detailed chords, ChordFormer for roots, madmom for major and minor chords or madmom + Chordino to combine both estimates.')),
    'ui.input_method': (
        ('입력 방법', '파일을 고르거나 허용된 YouTube 영상의 링크를 붙여넣으세요. 직접 연주를 분석할 때는 녹음 입력을 고른 뒤 장치를 확인하세요.'),
        ('Input method', 'Choose a recording or paste a permitted YouTube video link. For a live take, select recording input and check the capture device first.')),
    'ui.record_device': (
        ('녹음 장치', '기타를 연결한 오디오 인터페이스나 마이크를 선택하세요. 새로 연결했다면 장치 목록을 새로 고치세요.'),
        ('Input device', 'Choose the audio interface or microphone connected to your instrument. Refresh the list after plugging it in.')),
    'ui.record_limit': (
        ('최대 녹음 시간', '녹음을 얼마 동안 받을지 초 단위로 정하세요. 예를 들어 60은 1분입니다. 연주가 끝나면 먼저 녹음을 멈춰도 됩니다.'),
        ('Recording limit', 'Enter the maximum recording duration in seconds. Enter 60 for one minute. You can stop sooner once the take is complete.')),
    'ui.start_seconds': (
        ('시작 위치', '원곡에서 분석을 시작할 위치를 초로 적으세요. 1분 30초부터 분석하려면 90을 입력하세요.'),
        ('Start time', 'Enter seconds from the start of the original file. For a passage starting at 1 minute 30 seconds, enter 90.')),
    'ui.end_seconds': (
        ('끝 위치', '분석 길이 대신 원곡의 끝 위치를 입력하세요. 30초부터 10초간 분석하려면 시작 30, 끝 40입니다. 0 또는 빈칸은 곡 끝까지이며 최대 20분입니다.'),
        ('End time', 'For ten seconds starting at 30, set Start to 30 and End to 40. Zero or blank uses the rest of the track, up to 20 minutes.')),
    'ui.pickup': (
        ('내 기타 픽업', '내가 연주할 기타의 픽업에 맞춰 선택하세요. 톤 추천에서 출력과 음색 차이를 보정할 때 참고합니다.'),
        ('Guitar pickup', 'Select the pickup you will play through. Tone recommendations use it to account for differences in output and sound.')),
    'ui.mix': (
        ('소스 구성', '밴드 전체가 들리면 전체 믹스를, 기타만 녹음했다면 기타 단독을 고르세요. 톤 분석에서 전체 믹스는 기타를 분리해 사용합니다. 코드 분석은 원래 음원을 사용합니다.'),
        ('Source type', 'Select a full mix for a band recording or solo guitar for an isolated take. Tone analysis separates guitar from a mix. Song chords use the original input.')),
    'ui.output': (
        ('출력 연결', '멀티이펙터 뒤에 실제로 연결할 장비에 맞추세요. 결과에서 캐비닛이나 출력 처리에 관한 안내를 확인한 후 적용하세요.'),
        ('Output connection', 'Select the equipment connected after your processor. Check the cabinet and output advice in the recipe before applying it.')),
    'tone': (
        ('기타 톤 분석', 'AFx-Rep으로 기타 소리와 비슷한 효과를 찾습니다. 실제 사용한 페달과 다를 수 있습니다. 설치할 때 약 1.16 GB의 모델을 준비합니다. 없으면 분석할 때 받습니다.'),
        ('Guitar tone', 'AFx-Rep compares the guitar with effect families. It cannot identify the actual pedal. Setup prepares the 1.16 GB model. Missing weights download on first use.')),
    'device': (
        ('장비 선택', '톤을 적용할 장비를 고르세요. 선택한 장비에 따라 추천 가능한 모델이 달라집니다. 코드만 분석할 때는 톤 설정을 바꾸지 않아도 됩니다.'),
        ('Device', 'Pick the processor you will use. This affects the models available for tone recommendations. For chords alone you can leave tone settings unchanged.')),
    'chart': (
        ('코드표 읽기', '한 줄이 한 마디, 한 칸이 한 박입니다. 빈 칸은 앞 코드를 이어 연주하세요. ?는 미확정, *는 직접 수정한 코드입니다. 코드명을 누르고 코드 수정을 선택하거나 두 번 누르세요. 마디 설정에서 키를 고르면 도수가 표시됩니다.'),
        ('Reading the chart', 'Each row is a measure and each cell is a beat. Blank cells sustain the chord. ? means unresolved and * marks an edit. Select a chord and choose Edit chord or double-click it. Select the concert key in settings for degrees.')),
    'ui.chart_bpm': (
        ('BPM 맞추기', '1분 동안의 박 수입니다. 박이 일정하게 밀리면 추정값을 조절하고 적용하세요. 범위는 20~300이며 곡 중간의 템포 변화는 따라가지 않습니다.'),
        ('BPM', 'Set beats per minute from 20 to 300 and apply. If the grid drifts, adjust the estimate. A single tempo applies to the whole excerpt.')),
    'ui.chart_meter': (
        ('마디당 박', '한 마디 안에서 세는 박 수를 2~12 사이의 정수로 입력하세요. 4박자 곡은 4, 왈츠는 보통 3입니다.'),
        ('Beats per bar', 'Enter the number of beats you count in one bar, from 2 to 12. Try 4 for common time or 3 for a waltz.')),
    'ui.chart_downbeat': (
        ('첫 마디 시작', '선택한 분석 구간이 시작된 뒤 첫 마디까지 걸리는 초를 입력하고 적용하세요.\n\n원곡 30초부터 분석했다면 2를 입력할 때 첫 마디가 원곡 32초에 맞춰집니다.'),
        ('First downbeat', 'Enter seconds from the start of the selected excerpt to the first bar and apply.\n\nIf the excerpt begins 30 seconds into the track, entering 2 puts bar one at 32 seconds.')),
    'playback': (
        ('재생과 반복', '마디를 누르거나 좌우 방향키로 선택한 뒤 반복을 켜고 재생하세요. 따라가기를 켜면 재생 중인 마디까지 자동으로 스크롤합니다.\n\n저장한 결과를 열었다면 도구에서 원본 음원을 다시 연결하세요.'),
        ('Playback and loop', 'Click a bar or select it with the arrow keys, enable loop and press play. Follow scrolls to the current measure.\n\nAfter opening saved results, reconnect the original audio from Tools.')),
    'edit': (
        ('코드 수정과 PDF 저장', '코드명을 선택하고 코드 수정 또는 F2를 누르세요. 구간을 확인하고 실음 코드를 입력해 적용하세요. 저장을 누르면 JSON으로 보관됩니다.\n\n도구 메뉴에서 실행 취소와 코드표 PDF 저장을 할 수 있습니다.'),
        ('Editing and PDF', 'Select a chord and press F2. Check the time range, enter a concert chord, then apply. Save writes the result to JSON.\n\nUse Tools to undo a change or save a chord chart PDF.')),
    'save': (
        ('분석 결과 저장', '수정한 코드와 마디 설정을 다시 열려면 JSON으로 저장하세요. 브라우저에서 결과를 읽으려면 HTML을 선택하세요. 공유 전 파일 이름과 경로가 들어 있는지 확인하세요.'),
        ('Save results', 'Save JSON to reopen edits and timing settings. Choose HTML to read a report in a browser. Check for filenames and paths before sharing.')),
    'mixer': (
        ('악기별 믹서', 'MR 탭에 직접 파일이나 허용된 링크를 넣고 믹서에서 악기 분리 시작을 누르세요. 다른 탭의 입력을 쓸 때만 입력 복사를 누릅니다. 원본 비교는 현재 믹스에 맞춰 음량을 낮추며 저장에는 영향을 주지 않습니다. 솔로로 한 파트를 듣거나 뮤트로 연습할 파트를 끕니다.\n\n각 악기 옆 WAV는 개별 저장, 믹스 WAV 저장은 조절한 반주 저장입니다.'),
        ('Stem mixer', 'Choose a file or permitted link in MR, then start separation in the mixer. Copy only to reuse the other tab. Original comparison follows the mix level for listening only. Solo one part to hear it alone or mute the part you want to play.\n\nUse WAV beside a part for a single stem and Save mix WAV for the adjusted backing.')),
    'guitar': (
        ('분리한 기타 분석', '분리 준비가 끝나면 기타 분석을 누르세요. WAV를 따로 저장하지 않고 기타 파트만 Chordino로 확인합니다. 원래 전체 곡 코드표는 유지됩니다.'),
        ('Isolated guitar', 'Prepare the stems and run guitar analysis to check the guitar part with Chordino. No WAV export is needed. The full song chart stays intact.')),
    'practice': (
        ('연습 반주', '근음과 박자를 고르고 코드 블록을 칸에 끌어 놓거나 블록과 칸을 차례로 누르세요. 베이스를 고르면 분수코드가 됩니다. 빈 칸은 앞 코드를 이어 가며 쉼 블록은 연주를 쉽니다. 우클릭으로 지우고 마디 번호로 이동하세요. 6/8은 점4분음표 기준입니다. 붙여넣기는 블록에 적용을 눌러야 반영됩니다.'),
        ('Practice backing', 'Pick the root and meter, then drag a chord or click a block and a beat. Choose Bass for slash chords. Empty slots hold the previous chord. Rest stops it. Right-click to clear. Click a bar number to seek. 6/8 uses dotted-quarter BPM. To import text choose Apply to blocks.')),
    'cadence': (
        ('2–5–1 연습', '시작 키와 장조 또는 단조를 고르세요. 한 키에서 반복하거나 4도씩 이동하는 12키 순환을 선택하세요.\n\n코드표에 적용한 뒤 느린 BPM부터 연습하세요.'),
        ('Practising ii–V–I', 'Choose the starting key and major or minor. Stay in one key or cycle through all twelve in fourths.\n\nApply the progression to the chart and start at a slow tempo.')),
    'prompt': (
        ('AI 질문', '제목과 원하는 키를 적고 질문을 복사하세요. 외부 AI에 직접 보낸 뒤 받은 코드표만 붙여넣으세요. 원곡과 다를 수 있으니 미리보기에서 확인하세요.'),
        ('AI question', 'Enter the title and optional key. Copy the question, send it to your chosen AI and paste just the returned bars. Check them against the song.')),
    'practice_mix': (
        ('반주 믹스', 'BPM으로 빠르기를 바꾸고 카운트로 시작 전 준비 시간을 정하세요. 각 악기의 음량과 뮤트·솔로를 조절한 뒤 믹스를 내보내세요.'),
        ('Backing mix', 'Set the tempo with BPM and use the count-in to prepare. Adjust part levels, mute and solo before exporting the mix.')),
    'feedback': (
        ('피드백 보내기', '어떤 작업에서 무엇이 잘못됐는지 적고 내용을 미리 보세요. 곡명, 개인 정보, 경로는 빼 주세요.\n\n비공개 제출 버튼이 없으면 내용을 복사하거나 JSON을 저장해 개발자에게 개인 메시지로 전달하세요.'),
        ('Send feedback', 'Describe what you did and what went wrong. Preview the report without song titles, personal details or paths.\n\nIf private submission is unavailable, copy the report or save JSON and share it privately with the developer.')),
    'harmony': (
        ('코드와 스케일 찾기', '근음을 고른 뒤 코드, 스케일, 다이아토닉 중에서 선택하세요. 구성음과 도수를 보면서 분석 결과에 나온 음과 비교할 수 있습니다.'),
        ('Chord and scale reference', 'Choose a root and select chords, scales or diatonic harmony. Compare the notes and degrees with the detected chord.')),
    'remove': (
        ('MR 만들기', '원본 파일이나 허용된 링크를 넣고 MR에서 뺄 악기를 선택하세요. 기타를 고르면 기타 소리를 줄인 반주 WAV가 저장됩니다. 분리 후 소리가 일부 남을 수 있습니다.'),
        ('Make MR', 'Choose a file or permitted link, then select the instruments to reduce in your backing WAV. Some sound can remain after separation.')),
    'spectrum': (
        ('실시간 소리 확인', '입력 장치를 선택하고 측정을 시작하세요. 연주하면서 레벨과 주파수 분포를 확인하고 끝나면 측정을 멈추세요.'),
        ('Live spectrum', 'Select an input and start monitoring. Watch the level and spectrum as you play. Stop monitoring when you finish.')),
    'reference': (
        ('기준음과 비교', '먼저 분석을 마친 뒤 연주에 사용할 입력 장치를 고르세요. 같은 프레이즈를 연주하며 기준음과 음색 차이를 비교하세요.'),
        ('Compare a reference', 'Analyze your reference first, then choose a live input. Play the same phrase to compare its tone with the reference.')),
    'transpose': (
        ('코드표 이조', '미리보기에서 마디를 확인한 다음 +1 또는 −1 반음 버튼을 누르세요. 분수코드는 베이스도 같이 바뀝니다. 예를 들어 C/E를 두 반음 올리면 D/F#이 됩니다.'),
        ('Transposing a chart', 'Review the preview, then move by a semitone in either direction. Both the root and the bass of a slash chord move with the key.')),
    'compute': (
        ('분리 가속', '장치 확인 후 사용할 수 있는 처리 방식을 고르세요. 그래픽 장치 사용에 문제가 생기면 CPU로 다시 시도하세요.'),
        ('Isolation acceleration', 'Check available processing devices. If graphics acceleration fails, try separation again on the CPU.')),
}


if sys.platform == "darwin":
    HELP.update({
        'youtube': (
            ('파일 선택', '이 macOS 버전에서는 Mac에 저장된 오디오나 영상 파일을 선택하세요.'),
            ('Choose a file', 'Select an audio or video file saved on your Mac.')),
        'method': (
            ('코드 분석 방식 고르기', '근음 확인에는 ChordFormer를, 장·단화음 확인에는 madmom을 추천합니다. 처음 분석할 때 모델을 내려받습니다.'),
            ('Choosing a method', 'Use ChordFormer to check roots and madmom for major or minor chords. The first analysis downloads the model.')),
        'ui.input_method': (
            ('입력 방법', 'Mac에 저장된 파일을 고르세요. 직접 연주를 분석하려면 녹음 입력을 고르고 마이크나 오디오 인터페이스를 확인하세요.'),
            ('Input method', 'Choose a local file. To record a performance, select the recording input and check your microphone or audio interface.')),
        'mixer': (
            ('악기별 믹서', 'MR 탭에서 파일을 선택하고 믹서에서 악기 분리를 시작하세요. 다른 탭의 파일을 쓸 때만 입력을 복사합니다. 원본 비교는 현재 믹스에 맞춰 음량을 낮추며 저장에는 영향을 주지 않습니다. 솔로나 뮤트로 연습할 파트를 조절하세요. 각 악기 옆 WAV는 개별 저장, 믹스 WAV 저장은 조절한 반주 저장입니다.'),
            ('Stem mixer', 'Choose a file in MR and start separation in the mixer. Copy input only to reuse the other tab’s file. Solo or mute parts as needed. Original comparison follows the mix level without changing exports. Use WAV beside a part for a single stem and Save mix WAV for the adjusted backing.')),
        'guitar': (
            ('분리한 기타 분석', '분리 후 기타 분석을 누르면 WAV를 따로 저장하지 않고 ChordFormer로 기타 파트를 분석합니다. 전체 곡 코드표는 유지됩니다.'),
            ('Isolated guitar', 'Prepare stems and run ChordFormer on the guitar part without exporting a WAV. This keeps the original full song chart.')),
        'remove': (
            ('MR 만들기', '파일을 선택하고 MR에서 뺄 악기를 고르세요. 해당 악기를 줄인 반주 WAV를 저장합니다. 분리 후 소리가 일부 남을 수 있습니다.'),
            ('Make MR', 'Choose a local file and select the instruments to reduce in the backing WAV. Some sound can remain after separation.')),
    })


def _pick_images(root):
    """현재 배율에 맞는 일반·강조 피크를 확대 없이 한 번만 읽는다."""
    size = max(18, min(64, round(21 * root.winfo_fpixels("1i") / 96)))
    cached = getattr(root, "_help_pick_images", None)
    if cached and cached[0].width() == size:
        return cached
    # 한 행에 일반·강조 각 64px, 첫 행은 18px이며 이후 1px씩 커진다.
    sheet = tk.PhotoImage(master=root, file=str(Path(__file__).with_name("resources") / "help_pick.png"))
    y = (size - 18) * 64
    icons = []
    for x in (0, 64):
        icon = tk.PhotoImage(master=root, width=size, height=size)
        root.tk.call(str(icon), "copy", str(sheet), "-from", x, y, x + size, y + size)
        icons.append(icon)
    root._help_pick_images = tuple(icons)
    return root._help_pick_images


def configure_help_style(root, style, font):
    """피크 이미지를 공유하고 리소스가 손상된 경우에도 도움말을 열 수 있게 한다."""
    try:
        normal, active = _pick_images(root)
        root.help_image = (normal, "pressed", active, "active", active, "focus", active)
    except tk.TclError:
        root.help_image = None
    style.layout("Help.TButton", [("Button.padding", {"sticky": "nsew", "children": [
        ("Button.label", {"sticky": "nsew"})]})])
    style.configure("Help.TButton", anchor="center", foreground="#b7f8e6", padding=(3, 2),
                    font=(font, 11), borderwidth=0, background="#182430")
    style.map("Help.TButton", foreground=[("pressed", "#ffffff"), ("active", "#5ae5be"),
                                          ("focus", "#5ae5be")])


def help_button(parent, key, language):
    title, text = HELP[key][0 if language == 'ko' else 1]
    images = getattr(parent._root(), "help_image", None)
    button = ttk.Button(parent, text="?", image=images, style='Help.TButton',
                        takefocus=True, cursor='hand2',
                        command=lambda: show_help(button, title, text, language))

    def activate(_event):
        button.invoke()
        return 'break'

    button.bind('<Return>', activate)
    return button


def show_help(button, title, text, language):
    """One dismissible, nonblocking explanation per owning window. Never take a modal grab."""
    owner = button.winfo_toplevel()
    previous = getattr(owner, '_field_help', None)
    if previous is not None and previous.winfo_exists():
        previous.destroy()
    popup = tk.Toplevel(button)
    owner._field_help = popup
    popup.withdraw()
    popup.title(title)
    popup.transient(owner)
    popup.configure(bg='#13212c')
    font = ui_font_family(language)
    width = min(420, popup.winfo_screenwidth() - 80)
    tk.Label(popup, text=title, font=(font, 13, 'bold'), bg='#13212c', fg='#76ead1',
             wraplength=width, justify='left').pack(anchor='w', padx=18, pady=(16, 6))
    tk.Label(popup, text=text, font=(font, 11), bg='#13212c', fg='#f2f6f8',
             wraplength=width, justify='left').pack(anchor='w', padx=18, pady=(0, 14))

    def close(_event=None):
        popup.destroy()
        if button.winfo_exists():
            button.focus_set()
        return 'break'

    dismiss = ttk.Button(popup, text='닫기' if language == 'ko' else 'Close', command=close)
    dismiss.pack(anchor='e', padx=18, pady=(0, 14))
    popup.bind('<Escape>', close)
    popup.bind('<Return>', close)
    popup.protocol('WM_DELETE_WINDOW', close)
    popup.update_idletasks()
    x = min(button.winfo_rootx(), popup.winfo_screenwidth() - popup.winfo_reqwidth() - 16)
    y = button.winfo_rooty() + button.winfo_height() + 5
    if y + popup.winfo_reqheight() > popup.winfo_screenheight() - 52:
        y = button.winfo_rooty() - popup.winfo_reqheight() - 5
    popup.geometry(f'+{max(0, x)}+{max(0, y)}')
    popup.deiconify()
    dismiss.focus_set()
