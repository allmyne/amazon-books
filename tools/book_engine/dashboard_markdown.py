"""Render the dashboard's documented Markdown subset without external resources."""

from html import escape
import re


INLINE = re.compile(
    r"(?P<code>`[^`\n]+`)|(?P<link>!?\[[^\]\n]+\]\((?:[^()\n]|\([^()\n]*\))+\))"
    r"|(?P<strong>\*\*[^*\n]+\*\*|__[^_\n]+__)|(?P<em>\*[^*\n]+\*|(?<!\w)_[^_\n]+_(?!\w))"
)
HEADING = re.compile(r"^(#{1,6})\s+(.+)")
LIST_ITEM = re.compile(r"^(\s*)([-+*]|\d+\.)\s+(.+)")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
RULE = re.compile(r"^\s*(?:-{3,}|\*{3,}|_{3,})\s*$")


def inline(text, resolve):
    parts = []
    end = 0
    for match in INLINE.finditer(text):
        parts.append(escape(text[end:match.start()].replace(r"\|", "|")))
        token = match[0]
        if match.lastgroup == "code":
            parts.append(f"<code>{escape(token[1:-1])}</code>")
        elif match.lastgroup == "link":
            label, location = token.lstrip("!")[1:-1].split("](", 1)
            label = inline(label, resolve)
            target = resolve(location.strip("<>"))
            parts.append(f'<a href="{escape(target, quote=True)}">{label}</a>' if target else label)
        else:
            width = 2 if match.lastgroup == "strong" else 1
            tag = match.lastgroup
            parts.append(f"<{tag}>{inline(token[width:-width], resolve)}</{tag}>")
        end = match.end()
    parts.append(escape(text[end:].replace(r"\|", "|")))
    return "".join(parts)


def cells(line):
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def table_at(lines, i):
    return (i + 1 < len(lines) and "|" in lines[i] and "|" in lines[i + 1]
            and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells(lines[i + 1])))


def render_markdown(text, resolve=lambda location: None):
    """Render headings, paragraphs, lists, tables, quotations and code. Escape raw HTML."""
    lines = text.splitlines()
    result = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif heading := HEADING.match(line):
            level = min(len(heading[1]) + 2, 6)
            result.append(f"<h{level}>{inline(heading[2], resolve)}</h{level}>")
            i += 1
        elif fence := FENCE.match(line):
            i += 1
            code = []
            while i < len(lines) and not lines[i].strip().startswith(fence[1]):
                code.append(lines[i])
                i += 1
            result.append(f"<pre><code>{escape(chr(10).join(code))}</code></pre>")
            i += 1
        elif table_at(lines, i):
            headers = cells(line)
            columns = "".join(f'<th scope="col">{inline(cell, resolve)}</th>' for cell in headers)
            rows = []
            i += 2
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                values = (cells(lines[i]) + [""] * len(headers))[:len(headers)]
                rows.append("<tr>" + "".join(f"<td>{inline(cell, resolve)}</td>" for cell in values) + "</tr>")
                i += 1
            result.append(f'<div class="table-wrap"><table><thead><tr>{columns}</tr></thead>'
                          f'<tbody>{"".join(rows)}</tbody></table></div>')
        elif RULE.match(line):
            result.append("<hr>")
            i += 1
        elif item := LIST_ITEM.match(line):
            indent = len(item[1])
            ordered = item[2].endswith(".")
            tag = "ol" if ordered else "ul"
            first = f' start="{int(item[2][:-1])}"' if ordered else ""
            result.append(f"<{tag}{first}>")
            while i < len(lines) and (item := LIST_ITEM.match(lines[i])):
                if len(item[1]) != indent or item[2].endswith(".") != ordered:
                    break
                content = [item[3]]
                i += 1
                while i < len(lines) and len(lines[i]) - len(lines[i].lstrip()) > indent:
                    content.append(lines[i][indent + 2:])
                    i += 1
                result.append(f"<li>{render_markdown(chr(10).join(content), resolve)}</li>")
            result.append(f"</{tag}>")
        elif line.lstrip().startswith(">"):
            quote = []
            while i < len(lines) and lines[i].lstrip().startswith(">"):
                quote.append(lines[i].lstrip()[1:].lstrip())
                i += 1
            result.append(f"<blockquote>{render_markdown(chr(10).join(quote), resolve)}</blockquote>")
        else:
            paragraph = [line.strip()]
            i += 1
            while (i < len(lines) and lines[i].strip()
                   and not (HEADING.match(lines[i]) or LIST_ITEM.match(lines[i]) or FENCE.match(lines[i])
                            or RULE.match(lines[i]) or lines[i].lstrip().startswith(">") or table_at(lines, i))):
                paragraph.append(lines[i].strip())
                i += 1
            result.append(f"<p>{inline(' '.join(paragraph), resolve)}</p>")
    return "\n".join(result)
