# 新プリセット追加ガイド

`presets/{name}/` ディレクトリを1つ作って、以下の4〜6ファイルを置けば新プリセット完成です。

## 必須ファイル

### 1. `meta.json`

プリセットのメタ情報。

```json
{
  "name": "your-preset-name",
  "title": "（短い日本語タイトル）",
  "description": "（このプリセットがどんなセクションを作るか、1〜2文）",
  "required_inputs": ["items"],
  "optional_inputs": ["headline", "subtitle"],
  "input_schema_example": {
    "headline": "...",
    "items": [{"title": "...", "body": "..."}]
  },
  "supports_mode_c": false
}
```

### 2. `section.html.tmpl` (Jinja2)

挿入HTML本体。`for v in items` 等のループも書ける。
[`templates/section_skeleton.html`](../templates/section_skeleton.html) を真似ると統一感が出る。

### 3. `section.css`

追加スタイル。**プリセット名のプレフィックスをつけたクラス命名**を推奨（例: `Vc...` / `Tc...`）。
本番CSSは無改変前提なので、`!important` は基本不要。

### 4. `build.py`

エントリーポイント。以下のシグネチャを実装する。

```python
from pathlib import Path

def build(inputs: dict, output_dir: Path) -> dict:
    """
    inputs:   meta.json の input_schema_example と同形式の dict
    output_dir: 生成アセットを置く場所（assets/ サブディレクトリは自由に作成）
    returns:  {"html": str, "css": str, "js": str (任意), "assets": list[Path] (任意)}
    """
    from jinja2 import Template
    here = Path(__file__).parent
    tmpl = (here / "section.html.tmpl").read_text(encoding="utf-8")
    css = (here / "section.css").read_text(encoding="utf-8")
    html = Template(tmpl).render(**inputs)
    return {"html": html, "css": css, "js": "", "assets": []}
```

## 任意ファイル

### 5. `section.js`

インタラクションが必要なら。`document.querySelectorAll('.YourClass').forEach(...)` のような
**Vanilla JS** で書く（外部ライブラリ依存は避ける）。

### 6. `build_figma_structured.py`

Mode C 対応するなら必須。`scripts/figma_push_structured.py` から呼ばれる。

```python
import json

def build_figma_structured(inputs: dict, x: int = 0, y: int = 0) -> str:
    # 返り値: mcp__figma__use_figma に渡す JavaScript 文字列
    return f"""
    const root = figma.createFrame();
    root.name = 'your-section';
    // ... figma plugin API でフレーム階層構築 ...
    return {{ rootId: root.id }};
    """
```

### 7. `sample_inputs.json`

`required_inputs` を全て埋めた動作する例。ドキュメント用＋スモーク用。

## プリセット動作確認

```bash
# 1. プリセットだけのテスト
python3 -c "
import sys; sys.path.insert(0, '.claude/skills/live-page-augment-wf/scripts')
from common import load_preset_build
m = load_preset_build('your-preset-name')
out = m.build(inputs={'headline': 'テスト'}, output_dir=Path('/tmp'))
print(out['html'][:200])
"

# 2. 全パイプライン通しテスト
python scripts/inject_section.py \
  --base mirror/page/index.html \
  --preset your-preset-name \
  --inputs presets/your-preset-name/sample_inputs.json \
  --marker '<挿入マーカー>'
```

## ベストプラクティス

- **CSS クラス名は2文字プレフィックス**: Vc (video-carousel) / Tc (text-cta) など。本番CSSとの衝突回避
- **CSS は CSS変数で色を指定**: `--your-accent` のような変数を `:root` で定義 → ユーザーが accent_color パラメータで上書き可能に
- **JS は IIFE で名前空間を閉じる**: `(function(){ ... })();`
- **Jinja2 必須**: for ループや conditional は Jinja2 が必要。`pip install Jinja2` を SKILL.md に書く
- **画像系プリセット**: nanobanana / banner-creator スキルを呼んで生成、または assets パス指定で外部から渡せる設計に
