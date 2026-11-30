# samuel-yuhang.github.io

Source of [samuel-yuhang.github.io](https://samuel-yuhang.github.io/), the homepage of Yuhang Du.

A static site: plain HTML, one stylesheet, one small script. No build step, no framework, and nothing loaded from
other servers, so it opens fast everywhere. GitHub Pages serves the `main` branch as it is; a change is live about a
minute after it is committed.

```
index.html          the whole page: every section is plain HTML, edit it directly
assets/site.css     colors (dark and light), layout
assets/site.js      theme switch, menu highlight, the notes list
assets/img/         the portrait (two sizes, JPEG and WebP), the link-preview card, the icon
notes/              notes.js lists the notes; each note is one Markdown file
note.html           shows one note
```

## 怎么更新

所有内容都在 `index.html` 里，直接在 GitHub 网页上点铅笔图标编辑即可。每个板块上方都有一行注释说明怎么加条目。

**加一条 News**：在 `<ul class="news">` 里复制一个 `<li>`，放到最上面，改日期和文字。保留最近六条左右。

```html
<li><time datetime="2027-03">Mar 2027</time><p><b>Paper name</b> accepted to VENUE 2027.</p></li>
```

**加一篇论文**：在 `<ul class="pubs">` 里复制一个 `<li>` 块，放到最上面。自己的名字用 `<b>` 包起来；只放确实存在的链接。

```html
<li>
  <span class="venue">VENUE '27</span>
  <div>
    <h3>Paper title</h3>
    <p class="authors">First Author, <b>Yuhang Du</b>, Last Author</p>
    <p class="where">Full name of the venue (VENUE), 2027</p>
    <div class="plinks"><a href="https://doi.org/...">Paper</a><a href="https://arxiv.org/abs/...">arXiv</a><a href="https://github.com/...">Code</a></div>
  </div>
</li>
```

**加一段经历 / 荣誉**：在对应的 `<ul class="timeline">` 里复制一个 `<li>`。

**写一篇笔记**（Notes 板块在有第一篇笔记之前不显示）：

1. 把 `notes/_template.md` 复制为 `notes/<slug>.md`，用 Markdown 写正文。`<slug>` 只能用小写字母、数字和连字符，例如 `why-edge-ai-is-slow`。
2. 在 `notes/notes.js` 的列表里加一行：

```js
{ slug: "why-edge-ai-is-slow", title: "Why edge AI is slow", date: "2026-12-01", summary: "One sentence about it." },
```

**换照片**：替换 `assets/img/` 下的四个 `yuhang-du-*` 文件（360 和 720 像素的正方形，JPEG 和 WebP 各一份）。

**加 GitHub 链接**：在 `index.html` 首屏的 `<div class="links">` 里有一行注释，照着做即可。

**改默认配色**：页面默认跟随访客系统的深浅色，右上角按钮可切换。想固定为深色，把 `index.html` 第二行改成
`<html lang="en" class="no-js" data-theme="dark">`。

**页脚的 "Last updated"**：改完内容后顺手更新一下 `index.html` 最底部的日期。

## Third-party code

`assets/vendor/marked.umd.js` is [marked](https://github.com/markedjs/marked) 18.3.0 (MIT), used to show notes.
Its license is in `assets/vendor/marked.LICENSE.txt`.
