"""입력 한 줄을 받아 비서의 답을 돌려주는 곳. 주인이 직접 채운다."""

from __future__ import annotations

from .config import Config

PLACEHOLDER_REPLY = "(아직 구현 전)"


def respond(user_text: str, config: Config) -> str:
    """사용자 입력 한 줄을 받아 화면에 찍을 답을 돌려준다.

    user_text: 사용자가 친 문장 (예: "내일 오후 2시에 회의 알려줘")
    config: config.api_key, config.model을 쓸 수 있다.
    """
    # TODO(주인): 도구 호출
    return PLACEHOLDER_REPLY
