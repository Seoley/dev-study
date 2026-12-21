# 01. 음성 비서

일정, 알림, 대화만 다루는 개인 음성 비서입니다. (예: "내일 오후 2시에 회의 알려줘")
6주 동안 공부 삼아 만듭니다. 지금은 텍스트를 한 줄씩 입력받는 뼈대만 있고, 답하는 부분은 비어 있습니다.

## 실행 방법

Windows PowerShell에서 이 폴더로 와서 실행합니다.

```powershell
cd ai/01-voice-assistant
Copy-Item .env.example .env    # 그다음 .env를 열어 ANTHROPIC_API_KEY= 뒤에 키를 붙여 넣고 저장
./run.ps1
```

- 처음 실행하면 `.venv` 가상환경을 만들고 `requirements.txt`의 패키지(anthropic, python-dotenv)를 설치합니다. 다음부터는 바로 실행됩니다.
- `> ` 프롬프트가 뜨면 문장을 입력합니다. `exit`나 Ctrl+C로 끝냅니다.
- 테스트는 `./run.ps1 -Test`로 돌립니다.
- 필요한 것: Windows PowerShell 5.1 이상, Python 3.11 이상 (`py` 런처나 `python`이 PATH에 있어야 합니다).
- "이 시스템에서 스크립트를 실행할 수 없으므로" 에러가 나면 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`를 한 번 실행하거나, `powershell -ExecutionPolicy Bypass -File .\run.ps1`로 실행합니다.

## 설정

| 변수 | 필수 | 기본값 | 설명 |
|---|---|---|---|
| `ANTHROPIC_API_KEY` | 예 | 없음 | Claude API 키. Claude Console의 API Keys 메뉴에서 만듭니다. |
| `MODEL` | 아니오 | `claude-haiku-5-5` | 쓸 모델 id |

- 읽는 순서: 프로세스 환경 변수를 먼저 보고, 없으면 이 폴더의 `.env`를 봅니다.
- 키가 없으면 어디에 넣으면 되는지 알려 주고 종료 코드 2로 끝납니다.
- 키 값은 화면에 찍지 않습니다. 시작할 때 `설정됨`만 보여 줍니다.
- `.env`는 `.gitignore`로 막혀 있습니다. 공개 저장소이니 실제 키는 `.env`에만 넣습니다.

## 폴더 지도

```
ai/01-voice-assistant/
├── run.ps1               실행 스크립트 (가상환경 준비 → 앱 실행, -Test로 테스트)
├── requirements.txt      의존성: anthropic, python-dotenv
├── .env.example          설정 예시 (복사해서 .env로)
├── voice_assistant/
│   ├── app.py            텍스트 입력 루프 (> 프롬프트, exit / Ctrl+C로 종료)
│   ├── assistant.py      respond(): 입력 한 줄 → 답. 주인이 채울 곳
│   ├── config.py         API 키와 모델 읽기
│   └── __main__.py       python -m voice_assistant 진입점
├── tests/
│   └── test_config.py    config 테스트 (가짜 키만 씀)
└── docs/                 프롬프트 구성 그림이 들어갈 자리
```

## 도구 호출을 짤 자리

`voice_assistant/assistant.py`의 `respond()`입니다. 지금은 `(아직 구현 전)`만 돌려주고, 그 자리에 `# TODO(주인): 도구 호출` 주석이 있습니다.

- 받는 것: `user_text` (입력한 문장), `config` (`config.api_key`, `config.model`)
- 돌려줄 것: 화면에 찍을 문자열
- 일부러 비워 둔 것: LLM API 호출, 도구 정의와 스키마, 도구 호출 응답 파싱, 시스템 프롬프트, 시각 해석
- `anthropic` 패키지는 이미 설치되어 있습니다. `.env`에서 읽은 값은 환경 변수에 올리지 않으니, 키는 `config.api_key`에서 꺼내 쓰면 됩니다.
