import csv
import datetime
import os
import shutil
import xml.sax.saxutils as saxutils
# Update this to your real Cloudflare Pages URL once deployed (e.g., https://pages.dev)
SITE_URL = "https://pages.dev"
os.makedirs("dist", exist_ok=True)
shutil.copy("style.css", "dist/style.css")
with open("template.html", "r", encoding="utf-8") as f:
    template = f.read()
links_html = []
generated_slugs = []
today = datetime.date.today().isoformat()
with open("pages.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        slug = row["SLUG"].strip().removesuffix(".html")
        page = template
        for key, value in row.items():
            page = page.replace(f"{{{{{key}}}}}", value or "")
        filename = f"{slug}.html"
        with open(f"dist/{filename}", "w", encoding="utf-8") as out:
            out.write(page)
        title_safe = saxutils.escape(row.get("TITLE", slug))
        links_html.append(f'<li><a href="{filename}">{title_safe}</a></li>')
        generated_slugs.append(filename)
index_page = (
    template.replace("{{TITLE}}", "Complete Directory")
    .replace("{{SUBTITLE}}", "Browse all published guides below")
    .replace("{{BODY_CONTENT}}", f"<ul>{''.join(links_html)}</ul>")
    .replace("{{PRICE}}", "Free Access")
)
with open("dist/index.html", "w", encoding="utf-8") as out:
    out.write(index_page)
base_url = SITE_URL.rstrip("/")
url_entries = [
    f"  <url>\n    <loc>{base_url}/</loc>\n    <lastmod>{today}</lastmod>\n    <priority>1.0</priority>\n  </url>"
]
for filename in generated_slugs:
    loc = saxutils.escape(f"{base_url}/{filename}")
    url_entries.append(
        f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{today}</lastmod>\n    <priority>0.8</priority>\n  </url>"
    )
sitemap_xml = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://sitemaps.org">\n'
    + "\n".join(url_entries)
    + "\n</urlset>\n"
)
with open("dist/sitemap.xml", "w", encoding="utf-8") as out:
    out.write(sitemap_xml)
robots_txt = (
    "User-agent: *\n"
    "Allow: /\n\n"
    f"Sitemap: {base_url}/sitemap.xml\n"
)
with open("dist/robots.txt", "w", encoding="utf-8") as out:
    out.write(robots_txt)
print(f"Success! Generated {len(generated_slugs)} pages + index.html + sitemap.xml + robots.txt.")
