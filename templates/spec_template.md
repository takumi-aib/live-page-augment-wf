# {{ project_title }} ｜ {{ section_purpose }} 施策設計書

最終更新: {{ date }} / 作成: {{ author }}

## 0. 概要

{{ target_url }} の **{{ target_section }}** に、{{ section_type }} を追加する施策。

### 期待効果
- {{ expected_effect }}

## 1. 成果物

| ファイル | 説明 |
|---------|------|
| `mirror/.../index.html` | 本番フォームのローカルコピー（**改変なし・ベースライン**） |
| `mirror/.../index_with_section.html` | **★ セクション追加版（最終WF）** |
| `mirror/.../section.css` | 追加スタイル（本番CSSは無改変） |
| `mirror/.../section.js` | （プリセットによる）追加JS |
| `preview_mobile.png` / `preview_pc.png` | スマホ/PC 最終プレビュー |
| `sections/*.png` | セクション単位スクショ（Figma Mode B用） |
| `spec.md` | この設計書 |

## 2. 挿入位置

- マーカー: `{{ insertion_marker }}`
- 直前のセクション: `{{ previous_section }}`
- 直後のセクション: `{{ next_section }}`

## 3. プリセットと入力

- プリセット: `{{ preset_name }}`
- 入力データ: `inputs.json` を参照

## 4. UI仕様

{{ ui_description }}

## 5. 計測設計（GA4 / GTM dataLayer）

| event 名 | パラメータ | トリガー |
|---------|-----------|---------|
{{ events_table }}

### KPI

| 指標 | 計測方法 | 目標 |
|------|---------|------|
{{ kpis_table }}

## 6. 本実装時の作業手順

1. 本番リポジトリの該当コンポーネント（{{ target_component_path }}）を特定
2. 追加セクションを Reactコンポーネント化（プリセットHTMLを参考）
3. 挿入箇所の親コンポーネントから新コンポーネントを呼び出す
4. CSS は modules.css に分割
5. JS は React hooks に書き換え（必要時）
6. dataLayer.push は GTM 経由で GA4 イベントに連携

## 7. 注意事項・リスク

{{ risks_section }}

## 8. 検証チェックリスト

- [ ] ベースライン（無改変）が本番と同等表示
- [ ] 新セクションが指定位置に挿入されていること
- [ ] 既存セクションにレイアウト崩れがない
- [ ] スマホ390px / PC1280px の両方で表示OK
- [ ] 必要なリンク・ボタンが動作
- [ ] 計測イベント発火（GA4 / GTM）
- [ ] レビュー → デザイン引き継ぎ
- [ ] Figma反映（fileKey: {{ figma_file_key }} / 新ノード: {{ figma_node_label }}）

## 9. 次のアクション

{{ next_actions }}
