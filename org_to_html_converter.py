"""
This Python script converts a simple Org-mode file to an HTML+CSS+JS file with collapsible <details>/<summary> sections.
"""
import sys
import re
import os

from pathlib import Path

def parse_org_metadata(lines):
    metadata = {}
    for line in lines:
        if line.startswith("#+"):
            key, _, value = line[2:].partition(":")
            metadata[key.strip().upper()] = value.strip()
        else:
            break
    return metadata
import re

def convert_org_links(text: str) -> str:
    def replacer(match):
        link = match.group(1).strip()
        desc = match.group(2).strip() if match.group(2) else link

        # 1. Handle YouTube links
        if "youtube.com/watch?v=" in link or "youtu.be/" in link:
            video_id = None
            if "youtube.com/watch?v=" in link:
                video_id = link.split("v=")[-1].split("&")[0]
            elif "youtu.be/" in link:
                video_id = link.split("/")[-1].split("?")[0]
            if video_id:
                return (
                    f'<div class="youtube-container">'
                    f'<iframe width="560" height="315" '
                    f'src="https://www.youtube.com/embed/{video_id}" '
                    f'frameborder="0" allow="accelerometer; autoplay; '
                    f'clipboard-write; encrypted-media; gyroscope; picture-in-picture" '
                    f'allowfullscreen></iframe></div>'
                )

        # 2. Handle bare file: omitted
        if not link.startswith("file:") and not link.startswith("http"):
            link = f"file:{link}"

        # 3. Media embedding
        if link.startswith("file:"):
            path = link[5:]
            if re.search(r"\.(png|jpe?g|gif|svg)$", path, re.I):
                return f'<img src="{path}" alt="{desc}">'
            elif re.search(r"\.(mp4|webm|ogg)$", path, re.I):
                return f'<video controls src="{path}">{desc}</video>'
            elif re.search(r"\.(mp3|wav|ogg)$", path, re.I):
                return f'<audio controls src="{path}">{desc}</audio>'
            else:
                return f'<a href="{path}">{desc}</a>'

        # 4. Fallback: external links
        return f'<a href="{link}" target="_blank">{desc}</a>'

    return re.sub(r"\[\[([^\]\[]+)\](?:\[([^\]]+)\])?\]", replacer, text)

def org_to_html(org_text: str) -> str:
    lines = org_text.splitlines()

    metadata = parse_org_metadata(org_content.splitlines())
    print(f"metadata:\n{metadata}")  # Debugging output

    content_stack = []
    html_sections = []

    for line in lines:
        if line.startswith('#+'):
            key, val = line[2:].split(':', 1)
            metadata[key.strip().upper()] = val.strip()
        elif line.startswith('*'):
            level = len(line) - len(line.lstrip('*'))
            title = line.lstrip('*').strip()
            # Close previous sections if necessary
            while content_stack and content_stack[-1] >= level:
                html_sections.append('</div></details>')
                content_stack.pop()
            html_sections.append('<details>')
            html_sections.append(f'<summary><span class="summary-text">{title}</span></summary>')
            html_sections.append('<div class="section-body">')
            content_stack.append(level)
        else:
            if line.strip():
               converted_line = convert_org_links(line.strip())
               html_sections.append(f'<p>{converted_line.strip()}</p>')

    while content_stack:
        html_sections.append('</div></details>')
        content_stack.pop()

    # HTML template with embedded CSS+JS
    html_template = f"""<!DOCTYPE html>
<html lang=\"en\">
<head>
<meta charset=\"utf-8\" />
<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
<title>{metadata.get('TITLE','')}</title>
<meta name=\"description\" content=\"{metadata.get('DESCRIPTION','')}\" />
<meta name=\"keywords\" content=\"{metadata.get('KEYWORDS','')}\" />
<meta name=\"author\" content=\"{metadata.get('EMAIL','')}\" />
<style>
{Path('styles.css').read_text(encoding='utf-8')}
</style>
</head>
<body>
<div class=\"container\">
<header class=\"site-header\">
<h1>{metadata.get('TITLE','')}</h1>
"""

    # ✅ Insert keywords right after the H1
    if metadata.get("KEYWORDS"):
        html_template += f"<p class='keywords'><em>Keywords:</em> {metadata['KEYWORDS']}</p>\n"

    # Continue with the rest of the template
    html_template += f"""<div class="meta" aria-label="Document metadata">
  <!-- DATE -->
  <!-- parse the DATE value and render <time datetime="...">... -->
  <!-- EMAIL -->
  <!-- show mailto: link -->
  <!-- FILETAGS -->
  <!-- show tags joined by commas -->
</div>
<nav class="controls" aria-label="Collapsible controls">
  <button class="btn" id="expand-all" type="button" aria-controls="main-article">Expand all</button>
  <button class="btn" id="collapse-all" type="button" aria-controls="main-article">Collapse all</button>
</nav>
</header>
<main id="content" role="main">
<article id="main-article">
{''.join(html_sections)}
</article>
</main>
</div>
<script>
{Path('script.js').read_text(encoding='utf-8')}
</script>
</body>
</html>"""
    return html_template

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python org_to_html_converter.py input.org output.html")
        sys.exit(1)

    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])

    org_content = input_path.read_text(encoding='utf-8')

    html_content = org_to_html(org_content)

    output_path.write_text(html_content, encoding='utf-8')
    print(f"Converted {input_path} → {output_path}")
