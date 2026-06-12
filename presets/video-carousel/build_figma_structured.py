"""video-carousel プリセットの Mode C（フル構造化）ビルダー。

`scripts/figma_push_structured.py` から呼ばれる。inputs を受け取り、
mcp__figma__use_figma で実行する JavaScript 文字列を返す。
"""
from __future__ import annotations

import json


def build_figma_structured(inputs: dict, x: int = 0, y: int = 0) -> str:
    headline = inputs.get("headline", "見逃したコンテンツも、いつでも見放題。")
    subtitle = inputs.get("subtitle", "人気の過去コンテンツを、好きなときに何度でも。")
    cta_label = inputs.get("cta_label", "他のアーカイブ動画を見る")
    cta_url = inputs.get("cta_url", "#")
    videos = inputs.get("videos", [])

    # JS-safe JSON
    videos_json = json.dumps(videos, ensure_ascii=False)

    return f"""
await figma.loadFontAsync({{family:'Noto Sans JP', style:'Bold'}});
await figma.loadFontAsync({{family:'Noto Sans JP', style:'Regular'}});
await figma.loadFontAsync({{family:'Inter', style:'Regular'}});
await figma.loadFontAsync({{family:'Inter', style:'Bold'}});

const NS = 'Noto Sans JP';
const COLORS = {{
  text: {{r:0.102, g:0.102, b:0.102}},
  muted: {{r:0.42, g:0.42, b:0.42}},
  white: {{r:1, g:1, b:1}},
  cardBg: {{r:1, g:1, b:1}},
  thumbPlaceholder: {{r:0.07, g:0.07, b:0.07}},
  orange: {{r:0.957, g:0.471, b:0.024}},
  blackT: {{r:0, g:0, b:0}},
}};
function solidFill(c, opacity){{ return [{{type:'SOLID', color:c, opacity:opacity===undefined?1:opacity}}]; }}
function setText(t, chars, family, style, size, color){{
  t.fontName = {{family, style}};
  t.fontSize = size;
  t.characters = chars;
  t.fills = solidFill(color);
}}

const VIDEOS = {videos_json};

// root
const root = figma.createFrame();
root.name = 'sp-archive-structured';
root.layoutMode = 'VERTICAL';
root.primaryAxisSizingMode = 'AUTO';
root.counterAxisSizingMode = 'AUTO';
root.paddingTop = 64; root.paddingBottom = 72;
root.paddingLeft = 24; root.paddingRight = 24;
root.itemSpacing = 40;
root.fills = [];
root.x = {x}; root.y = {y};
figma.currentPage.appendChild(root);

const header = figma.createFrame();
header.name = 'header'; header.layoutMode = 'VERTICAL';
header.primaryAxisSizingMode = 'AUTO'; header.counterAxisSizingMode = 'AUTO';
header.itemSpacing = 10; header.fills = []; header.counterAxisAlignItems = 'CENTER';
root.appendChild(header);

const title = figma.createText();
setText(title, {json.dumps(headline, ensure_ascii=False)}, NS, 'Bold', 30, COLORS.text);
title.textAlignHorizontal = 'CENTER';
title.lineHeight = {{value: 140, unit: 'PERCENT'}};
header.appendChild(title);

const subtitle = figma.createText();
setText(subtitle, {json.dumps(subtitle, ensure_ascii=False)}, NS, 'Regular', 15, COLORS.muted);
subtitle.textAlignHorizontal = 'CENTER';
subtitle.lineHeight = {{value: 160, unit: 'PERCENT'}};
header.appendChild(subtitle);

const carousel = figma.createFrame();
carousel.name = 'carousel';
carousel.layoutMode = 'HORIZONTAL';
carousel.primaryAxisSizingMode = 'AUTO';
carousel.counterAxisSizingMode = 'AUTO';
carousel.itemSpacing = 16; carousel.paddingTop = 8; carousel.paddingBottom = 24;
carousel.fills = [];
root.appendChild(carousel);

const videoWrapIds = [];
for (const v of VIDEOS) {{
  const card = figma.createFrame();
  card.name = 'card-' + v.id;
  card.layoutMode = 'VERTICAL';
  card.primaryAxisSizingMode = 'AUTO';
  card.counterAxisSizingMode = 'FIXED';
  card.resize(420, card.height);
  card.fills = solidFill(COLORS.cardBg);
  card.cornerRadius = 16;
  card.clipsContent = true;
  card.effects = [{{type:'DROP_SHADOW', color:{{r:0,g:0,b:0,a:0.08}}, offset:{{x:0,y:4}}, radius:16, spread:0, visible:true, blendMode:'NORMAL'}}];
  carousel.appendChild(card);

  const videoWrap = figma.createFrame();
  videoWrap.name = 'videoWrap';
  videoWrap.layoutMode = 'NONE';
  videoWrap.resize(420, 236);
  videoWrap.fills = solidFill(COLORS.thumbPlaceholder);
  videoWrap.clipsContent = true;
  card.appendChild(videoWrap);

  const play = figma.createEllipse();
  play.name = 'playBtn'; play.resize(64,64);
  play.x = (420-64)/2; play.y = (236-64)/2;
  play.fills = solidFill(COLORS.blackT, 0.7);
  play.strokes = solidFill(COLORS.white);
  play.strokeWeight = 2;
  videoWrap.appendChild(play);

  const playIcon = figma.createText();
  setText(playIcon, '▶', 'Inter', 'Regular', 24, COLORS.white);
  playIcon.x = (420-18)/2 + 2; playIcon.y = (236-28)/2;
  videoWrap.appendChild(playIcon);

  if (v.duration) {{
    const dur = figma.createFrame();
    dur.name = 'duration';
    dur.layoutMode = 'HORIZONTAL';
    dur.primaryAxisSizingMode='AUTO'; dur.counterAxisSizingMode='AUTO';
    dur.paddingTop=3; dur.paddingBottom=3; dur.paddingLeft=8; dur.paddingRight=8;
    dur.cornerRadius=4;
    dur.fills = solidFill(COLORS.blackT, 0.78);
    const durText = figma.createText();
    setText(durText, v.duration, 'Inter', 'Bold', 12, COLORS.white);
    dur.appendChild(durText);
    videoWrap.appendChild(dur);
    dur.x = 420 - dur.width - 8;
    dur.y = 236 - dur.height - 8;
  }}

  const meta = figma.createFrame();
  meta.name = 'meta'; meta.layoutMode = 'VERTICAL';
  meta.primaryAxisSizingMode='AUTO'; meta.counterAxisSizingMode='FIXED';
  meta.resize(420, meta.height);
  meta.paddingTop=18; meta.paddingBottom=22; meta.paddingLeft=22; meta.paddingRight=22;
  meta.itemSpacing=12; meta.fills = solidFill(COLORS.cardBg);
  card.appendChild(meta);

  const cardTitle = figma.createText();
  setText(cardTitle, v.title || '', NS, 'Bold', 17, COLORS.text);
  cardTitle.lineHeight = {{value:150, unit:'PERCENT'}};
  cardTitle.layoutAlign = 'STRETCH';
  cardTitle.textAutoResize = 'HEIGHT';
  cardTitle.resize(420 - 44, cardTitle.height);
  meta.appendChild(cardTitle);

  const link = figma.createText();
  setText(link, (v.link_label || '全編を見る') + ' →', NS, 'Bold', 13, COLORS.orange);
  meta.appendChild(link);

  videoWrapIds.push({{vimeoId: v.id, videoWrapId: videoWrap.id}});
}}

const footer = figma.createFrame();
footer.name='footer'; footer.layoutMode='VERTICAL';
footer.primaryAxisSizingMode='AUTO'; footer.counterAxisSizingMode='AUTO';
footer.counterAxisAlignItems='CENTER'; footer.fills=[];
root.appendChild(footer);

const btn = figma.createFrame();
btn.name = 'ctaButton';
btn.layoutMode='HORIZONTAL'; btn.primaryAxisSizingMode='AUTO'; btn.counterAxisSizingMode='AUTO';
btn.paddingTop=16; btn.paddingBottom=16; btn.paddingLeft=24; btn.paddingRight=24;
btn.cornerRadius=4; btn.fills=[];
btn.strokes = solidFill(COLORS.orange); btn.strokeWeight = 2;
footer.appendChild(btn);

const btnText = figma.createText();
setText(btnText, {json.dumps(cta_label, ensure_ascii=False)}, NS, 'Bold', 14, COLORS.orange);
btnText.textAlignHorizontal='CENTER';
btn.appendChild(btnText);

return {{rootId: root.id, x: root.x, y: root.y, w: root.width, h: root.height, videoWrapIds}};
"""
