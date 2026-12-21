"""설정 읽기.

- ANTHROPIC_API_KEY: 필수
- MODEL: 선택 (비우면 DEFAULT_MODEL)

읽는 순서는 1) 프로세스 환경 변수, 2) 프로젝트 폴더의 .env 파일이다.
키 값은 화면, 로그, 예외 메시지 어디에도 넣지 않는다.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import dotenv_values

PROJECT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_ENV_FILE = PROJECT_DIR / ".env"

API_KEY_VAR = "ANTHROPIC_API_KEY"
MODEL_VAR = "MODEL"
DEFAULT_MODEL = "claude-haiku-5-5"


class ConfigError(Exception):
    """설정이 빠졌거나 읽을 수 없을 때 낸다. 메시지에 키 값을 넣지 않는다."""


@dataclass(frozen=True)
class Config:
    # repr=False: print(config)나 에러 추적에 키가 찍히지 않게 한다.
    api_key: str = field(repr=False)
    model: str

    def describe(self) -> str:
        """화면에 보여 줄 요약. 키는 '설정됨'으로만 표시한다."""
        return f"{API_KEY_VAR}: 설정됨 | {MODEL_VAR}: {self.model}"


def load_config(
    environ: Mapping[str, str] | None = None,
    env_file: Path | None = None,
) -> Config:
    """환경 변수 -> .env 순서로 설정을 읽는다. 키가 없으면 ConfigError."""
    environ = os.environ if environ is None else environ
    env_file = DEFAULT_ENV_FILE if env_file is None else env_file
    file_values = _read_env_file(env_file)

    def lookup(name: str) -> str | None:
        for source in (environ, file_values):
            value = (source.get(name) or "").strip()
            if value:
                return value
        return None

    api_key = lookup(API_KEY_VAR)
    if api_key is None:
        raise ConfigError(_missing_key_message(env_file))
    return Config(api_key=api_key, model=lookup(MODEL_VAR) or DEFAULT_MODEL)


def _read_env_file(env_file: Path) -> Mapping[str, str | None]:
    if not env_file.is_file():
        return {}
    try:
        # utf-8-sig: 메모장이 붙이는 BOM이 있어도 읽힌다.
        return dotenv_values(env_file, encoding="utf-8-sig")
    except UnicodeDecodeError:
        # 원래 예외는 버린다(from None). 파일 내용이 메시지에 섞이지 않게 한다.
        raise ConfigError(
            f".env 파일을 읽지 못했습니다: {env_file}\n"
            "파일을 UTF-8로 저장해 주세요. 메모장이라면 '다른 이름으로 저장'에서 인코딩을 UTF-8로 고르면 됩니다."
        ) from None


def _missing_key_message(env_file: Path) -> str:
    return "\n".join(
        [
            f"{API_KEY_VAR}가 설정되지 않았습니다.",
            "",
            "아래 둘 중 한 곳에 넣어 주세요.",
            f"  1) .env 파일 (권장): {env_file}",
            "     PowerShell에서 Copy-Item .env.example .env 로 만든 뒤,",
            f"     {API_KEY_VAR}= 뒤에 키를 붙여 넣고 저장합니다.",
            f'  2) 환경 변수 (지금 연 PowerShell 창에서만 유지): $env:{API_KEY_VAR} = "여기에-키"',
            "",
            "키는 Claude Console(https://platform.claude.com)의 API Keys 메뉴에서 만들 수 있습니다.",
        ]
    )
