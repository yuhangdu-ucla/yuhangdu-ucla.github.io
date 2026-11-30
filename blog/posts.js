/* The posts listed under "Blogs" on the homepage, newest first. The section and its menu entry appear once this
   list is not empty.

   A post that lives on this site:
     1. add the text as blog/<slug>.md (Markdown; see blog/_template.md)
     2. add a line with its slug: the file name without .md, lowercase letters, digits and hyphens only
        { slug: "why-edge-ai-is-slow", title: "Why edge AI is slow", date: "2026-12-01", summary: "One sentence about it." },

   A post that lives somewhere else: give its address instead of a slug
        { url: "https://example.com/my-post", title: "My post", date: "2026-12-01", summary: "One sentence about it." },

   A post that is not in English: add its language, so the browser picks the right fonts and line breaks
        lang: "zh-CN"
*/
window.POSTS = [
];
