"""Vendored Gemini client init — standalone fallback for common.py.

`common.get_gemini_client()` はリポジトリ内では tools/bootcamp_utils.py を使うが、
このスキルを単独 zip として配布した場合（tools/ が import path に無い）でも
Gemini を初期化できるよう、bootcamp_utils.get_client() と同等の処理をここに内包する。

依存するシークレットは環境変数（.env の GEMINI_API_KEY もしくは GOOGLE_API_KEY）のみ。
実キーをこのファイルに書かないこと。
"""
from __future__ import annotations

import os


def get_client():
    """google-genai の Client を返す。APIキー未設定なら None。"""
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except Exception:
        # python-dotenv 未導入でも、既に環境変数が入っていれば動く
        pass

    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        return None

    from google import genai

    return genai.Client(api_key=api_key)
