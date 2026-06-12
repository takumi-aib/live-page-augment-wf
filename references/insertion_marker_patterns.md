# 挿入マーカー検出パターン集

フレームワーク別に「セクション境界をマーカー文字列として取り出すコツ」をまとめる。

## Next.js (CSS Modules + SSR)

CSS Modules はクラス名末尾にビルド由来のハッシュが付く（例: `FeatureList_list__a1B2c`）。

```
<section class="FeatureList_featureList__a1B2c">
  ...
</section>
<section class="PricingSection_pricingSection__X9y8Z">
```

→ マーカー候補:
```
</section><section class="PricingSection_
```
※ 末尾のハッシュ部分は文字列が長すぎると変更で壊れやすいので、`PricingSection_` までで十分。

ボタン直後など細粒度に入れたいときは:
```
>プランを見る</a></div><div class="PricingSection_accent__
```
のように 「直前要素の閉じ + 直後要素の開き」を含めると確実。

## 通常HTML / 静的サイト

```html
<section id="features">...</section>
<section id="pricing">...</section>
```

→ シンプルに `</section><section id="pricing">` でOK。

## WordPress / Gutenberg

```html
<!-- /wp:group -->
<!-- wp:heading {"level":2} -->
```

→ HTML コメントを含むマーカーが安定:
```
<!-- /wp:group -->\n<!-- wp:group {"className":"section-next"} -->
```

## Vue.js (Nuxt SSR)

ID属性が data-v-xxxx で動的に変わるが、コンポーネント名や見出しテキストは固定。例:
```
<h2 class="title">価格プラン</h2>
```
の直前を狙う。

## 注意

- ハッシュ付きクラスは**ビルドのたびに変わる**可能性がある（特に dev ↔ prod）。
  本実装時は React/Vue コンポーネント直接に挿入位置を指示する方が安定。
- 本番HTMLを長期にミラーするのではなく、**WF制作時の単発スナップショット**として使う前提。
