# yuhangdu-ucla.github.io

Source of [yuhangdu-ucla.github.io](https://yuhangdu-ucla.github.io/), the homepage of Yuhang Du.

A static site: plain HTML, one stylesheet, one small script. No build step, no framework, and nothing loaded from
other servers, so it opens fast everywhere. GitHub Pages serves the `main` branch as it is; a change is live about a
minute after it is committed.

```
index.html          the whole page: every section is plain HTML, edit it directly
assets/site.css     colors (night and ivory paper), fonts, layout
assets/fonts/       Cormorant Garamond for headings (OFL), cut down to Latin
assets/site.js      theme switch, menu highlight, the list of blog posts
assets/img/         the planet painting and canvas, project pictures, the link-preview card, the icon
tools/paint_planet.py optional: repaints the planet picture and the black canvas on the first screen
blog/               posts.js lists the posts; a post is one Markdown file, or a link to a post elsewhere
post.html           shows one post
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

**加一个项目**：在 `<ul class="projects">` 里复制一个 `<li class="project">` 块，改标题、一句话、正文和链接。图片可选：
放一张宽图到 `assets/img/`，或者把 `<a class="shot">…</a>` 整段删掉。

**写一篇博客**（Blogs 板块在有第一篇之前不显示），两种方式都是在 `blog/posts.js` 的列表里加一行：

- 文章放在本站：把 `blog/_template.md` 复制为 `blog/<slug>.md`，用 Markdown 写正文（`<slug>` 只能用小写字母、数字和连字符），然后加

```js
{ slug: "why-edge-ai-is-slow", title: "Why edge AI is slow", date: "2026-12-01", summary: "One sentence about it." },
```

  中文文章在这一行里加上 `lang: "zh-CN"`，浏览器会用合适的中文字体和行距。表格、待办清单（`- [ ]`）、代码块都支持。

- 文章在别处（公众号、知乎、其他网站）：直接给地址

```js
{ url: "https://example.com/my-post", title: "My post", date: "2026-12-01", summary: "One sentence about it." },
```

**首屏的星球画**：是一张程序生成的"油画"（`assets/img/planet-800.webp`、`planet-1600.webp`，透明背景），叠在刷过的黑色画布
`assets/img/canvas.jpg`（可平铺）上。首屏在深浅两种主题下都保持深色，像挂在页面上的一幅画。想重画：编辑
`tools/paint_planet.py`（环的大小 `RX`、`RY`、倾角 `TILT`，颜色 `SILVER`、`GOLD`，随机种子在开头），运行
`python3 tools/paint_planet.py <输出目录>`（需要 numpy、Pillow、scipy），把生成的三个文件拷回 `assets/img/`。
主色在 `site.css` 顶部：`--accent` 金色、`--violet` 群青、`--ink` 象牙白。

**加 GitHub 链接**：在 `index.html` 首屏的 `<div class="links">` 里有一行注释，照着做即可。

**改默认配色**：页面默认跟随访客系统的深浅色（深色"夜空"、浅色"象牙纸面"），右上角按钮可切换。想固定为深色，把 `index.html` 第二行改成
`<html lang="en" class="no-js" data-theme="dark">`。

**页脚的 "Last updated"**：改完内容后顺手更新一下 `index.html` 最底部的日期。

## Third-party code

`assets/vendor/marked.umd.js` is [marked](https://github.com/markedjs/marked) 18.3.0 (MIT), used to show blog posts.
Its license is in `assets/vendor/marked.LICENSE.txt`.

`assets/fonts/cormorant-garamond*.woff2` are [Cormorant Garamond](https://github.com/CatharsisFonts/Cormorant) by the
Cormorant Project Authors, under the SIL Open Font License 1.1 (`assets/fonts/OFL.txt`), subset to Latin, weights 400–600.
