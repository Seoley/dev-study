"""config 테스트. 실제 API는 부르지 않고 가짜 키만 쓴다.

실행: ./run.ps1 -Test  (또는 프로젝트 폴더에서 python -m unittest discover -s tests -v)
"""

from __future__ import annotations

import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from voice_assistant.app import main
from voice_assistant.assistant import PLACEHOLDER_REPLY
from voice_assistant.config import (
    API_KEY_VAR,
    DEFAULT_MODEL,
    MODEL_VAR,
    ConfigError,
    load_config,
)

FAKE_KEY = "fake-key-for-tests-only-123"


class ConfigTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp_dir = Path(tmp.name)

    def _env_file(self, content: str | None) -> Path:
        """임시 .env 경로를 돌려준다. content가 None이면 파일을 만들지 않는다."""
        path = self.tmp_dir / ".env"
        if content is not None:
            path.write_text(content, encoding="utf-8")
        return path

    def _run_app(self, env_file: Path, inputs: list[str]) -> tuple[int, str]:
        """실제 환경 변수와 실제 .env를 가리고 앱을 돌린 뒤 (종료 코드, 화면 출력 전부)를 돌려준다."""
        stdout, stderr = io.StringIO(), io.StringIO()
        with mock.patch.dict(os.environ):
            os.environ.pop(API_KEY_VAR, None)
            os.environ.pop(MODEL_VAR, None)
            with (
                mock.patch("builtins.input", side_effect=inputs),
                redirect_stdout(stdout),
                redirect_stderr(stderr),
            ):
                code = main(env_file=env_file)
        return code, stdout.getvalue() + stderr.getvalue()

    def test_missing_key_gives_friendly_error(self) -> None:
        cases = {
            ".env 파일이 없음": None,
            ".env.example을 복사만 하고 키를 안 채움": f"{API_KEY_VAR}=\n{MODEL_VAR}=\n",
        }
        for name, content in cases.items():
            with self.subTest(name):
                env_file = self._env_file(content)

                with self.assertRaises(ConfigError) as caught:
                    load_config(environ={}, env_file=env_file)
                message = str(caught.exception)
                self.assertIn("설정되지 않았습니다", message)
                self.assertIn(API_KEY_VAR, message)
                self.assertIn(str(env_file), message)

                code, output = self._run_app(env_file, inputs=[])
                self.assertNotEqual(code, 0)
                self.assertIn("설정되지 않았습니다", output)

    def test_reads_key_from_dotenv(self) -> None:
        env_file = self._env_file(f"# 주석\n{API_KEY_VAR}={FAKE_KEY}\n{MODEL_VAR}=\n")

        config = load_config(environ={}, env_file=env_file)
        self.assertEqual(config.api_key, FAKE_KEY)
        self.assertEqual(config.model, DEFAULT_MODEL)

        with self.subTest("환경 변수가 .env보다 먼저"):
            config = load_config(
                environ={API_KEY_VAR: "fake-key-from-environ", MODEL_VAR: "fake-model"},
                env_file=env_file,
            )
            self.assertEqual(config.api_key, "fake-key-from-environ")
            self.assertEqual(config.model, "fake-model")

    def test_key_value_never_printed(self) -> None:
        env_file = self._env_file(f"{API_KEY_VAR}={FAKE_KEY}\n")

        config = load_config(environ={}, env_file=env_file)
        for shown in (repr(config), str(config), config.describe()):
            self.assertNotIn(FAKE_KEY, shown)

        code, output = self._run_app(env_file, inputs=["내일 오후 2시에 회의 알려줘", "exit"])
        self.assertEqual(code, 0)
        self.assertNotIn(FAKE_KEY, output)
        self.assertIn("설정됨", output)
        self.assertIn(PLACEHOLDER_REPLY, output)


if __name__ == "__main__":
    unittest.main()
