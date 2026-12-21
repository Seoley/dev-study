"""텍스트 입력 루프. 보통은 ./run.ps1로 실행한다 (직접: python -m voice_assistant)."""

from __future__ import annotations

import sys
from pathlib import Path

from .assistant import respond
from .config import ConfigError, load_config

PROMPT = "> "
EXIT_WORD = "exit"
EXIT_CONFIG_ERROR = 2


def main(env_file: Path | None = None) -> int:
    try:
        config = load_config(env_file=env_file)
    except ConfigError as error:
        print(f"[설정 오류] {error}", file=sys.stderr)
        return EXIT_CONFIG_ERROR

    print(f"음성 비서 (텍스트 모드) | {config.describe()}")
    print(f"끝내려면 {EXIT_WORD} 또는 Ctrl+C")

    try:
        while True:
            try:
                text = input(PROMPT).strip()
            except EOFError:
                break
            if not text:
                continue
            if text.lower() == EXIT_WORD:
                break
            print(respond(text, config))
    except KeyboardInterrupt:
        print()

    print("끝냅니다.")
    return 0
