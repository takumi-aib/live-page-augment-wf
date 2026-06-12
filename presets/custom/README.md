# `custom` プリセット — 完全自作セクション

既存プリセットでカバーできない用途向けの「逃げ道」。HTML / CSS / JS を直接指定して、コアのインジェクションパイプラインだけ使う。

## 使い方

`presets/custom/build.py` を **その場で作るのではなく**、`inputs.json` に HTML/CSS/JS のテキストを埋め込むだけで動くようにしている：

```json
{
  "section_id": "my-section",
  "html": "<section id='my-section'><h2>こんにちは</h2></section>",
  "css": ".MySec { padding: 32px; }",
  "js": "console.log('loaded')"
}
```

これを `inject_section.py --preset custom --inputs path/to/inputs.json --marker '<挿入マーカー>'` で実行すれば、コアパイプラインがそのままHTML/CSS/JSを差し込んでくれる。

## 自前で build() を書きたいときは

`presets/custom/build.py` を新規作成して、以下のシグネチャを実装すれば OK：

```python
def build(inputs: dict, output_dir: Path) -> dict:
    return {
        "html": "<section>...</section>",
        "css": "/* css */",
        "js": "/* js */",
        "assets": []  # コピーすべき外部ファイル（任意）
    }
```

## いつ custom を使う？

- プリセットを増やすほどでもない一回限りのモック
- 既存プリセットのバリエーション（例: video-carousel の縦並び版）を試したい
- 既に手元にあるHTML/CSSスニペットをそのまま差し込みたい

繰り返し使うことになりそうな構造なら、新しい正式プリセット (`presets/{name}/`) として切り出すことをおすすめします（→ `references/preset_authoring_guide.md`）。
