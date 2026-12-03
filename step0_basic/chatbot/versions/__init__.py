"""chatbot/versions 폴더의 v*.py 파일을 찾아 버전 목록을 만든다.

새 버전은 이 폴더에 `v숫자_이름.py` 파일로 추가하면 앱에 자동으로 나타난다.
"""

import importlib
from pathlib import Path

VERSIONS_DIR = Path(__file__).resolve().parent


def list_versions() -> list[str]:
    """버전 파일 이름 목록 (확장자 없이). 예: ["v0_basic", "v1_prompt"]"""
    return sorted(p.stem for p in VERSIONS_DIR.glob("v*.py"))


def load_version(stem: str):
    """버전 모듈을 불러온다. 모듈에는 NAME, DESCRIPTION, build_graph()가 있어야 한다."""
    return importlib.import_module(f"chatbot.versions.{stem}")
