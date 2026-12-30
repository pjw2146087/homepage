"""Generate editable WebPlus HTML fragments locally. No network access or publishing."""
import argparse
import json
from html import escape
from pathlib import Path
from urllib.parse import urlsplit


DATA = Path(__file__).resolve().parents[1] / "_data"
HOMEPAGE = "https://pjw2146087.github.io/homepage/"


def paragraph(text):
    return f"<p>{escape(text)}</p>"


def heading(text):
    return f"<p><strong>{escape(text)}</strong></p>"


def listing(items):
    return "<ol>\n" + "\n".join(f"<li>{escape(s)}</li>" for s in items) + "\n</ol>"


def recruitment(profile):
    parts = [heading("招生信息")]
    for group in profile["recruitment"]:
        parts.append(heading(group["title"]))
        parts.extend(map(paragraph, group["paragraphs"]))
        if group.get("label"):
            parts.append(heading(group["label"]))
        if group.get("items"):
            parts.append(listing(group["items"]))
        if group.get("benefits"):
            parts.append(heading("聘用方式及待遇"))
            parts.extend(map(paragraph, group["benefits"]))
    email = escape(profile["email"])
    parts.append(f'<p>请将个人简历发送至 <a href="mailto:{email}">{email}</a>。</p>')
    return parts


def citation(paper):
    title = escape(paper["title"])
    url = paper.get("url", "")
    if url:
        address = urlsplit(url)
        if address.scheme != "https" or not address.hostname:
            raise ValueError(f"请核对论文链接 {url!r}")
        title = f'<a href="{escape(url)}">{title}</a>'
    note = f'（{escape(paper["note"])}）' if paper.get("note") else ""
    authors = escape(paper["authors"].rstrip("."))
    venue = escape(paper["venue"].rstrip("."))
    return f'<li>{authors}. {title}{venue}.{note}</li>'


def render(profile, publications):
    bio = [
        *profile["intro"],
        profile["publication_summary"],
        profile["project_summary"],
        *profile["service"],
    ]
    fields = []
    for area in profile["research"]:
        fields.extend([heading(area["name"]), paragraph(area["description"])])
    fields.extend(recruitment(profile))
    papers = [citation(p) for p in publications if p["source"] in ("school", "resume")]
    if not papers:
        raise ValueError("没有可供学校主页展示的论文，请核对数据来源")
    return {
        "01-自我介绍": [
            *map(paragraph, bio),
            f'<p>更多信息请参阅<a href="{HOMEPAGE}">个人学术主页</a>。</p>',
        ],
        "02-教育经历": [
            paragraph(f'{e["period"]}，{e["school"]}，{e["description"]}'
                      + (f'，导师为 {e["advisor"]}' if e.get("advisor") else ""))
            for e in profile["education"]
        ],
        "03-工作经历": [
            paragraph(f'{e["period"]}，{e["organization"]}，{e["description"]}')
            for e in profile["experience"] if e["source"] in ("school", "resume")
        ],
        "04-研究领域": fields,
        "05-科研项目": [
            paragraph("，".join(filter(None, [p["name"], p["fund"], p.get("period"), p["role"]])))
            for p in profile["projects"]
        ],
        "06-论文著作": [paragraph(profile["publication_period"]), "<ol>", *papers, "</ol>"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="WebPlus 片段输出目录")
    output = parser.parse_args().output
    profile = json.loads((DATA / "profile.json").read_text(encoding="utf-8"))
    publications = json.loads((DATA / "publications.json").read_text(encoding="utf-8"))
    sections = render(profile, publications)
    output.mkdir(parents=True, exist_ok=True)
    for name, parts in sections.items():
        (output / f"{name}.html.txt").write_text("\n".join(parts) + "\n", encoding="utf-8")
    (output / "使用提示.txt").write_text(
        "请逐栏核对后将 HTML 片段粘贴到 WebPlus 对应栏目的代码视图，保留原自定义 CSS，并在保存前预览。\n",
        encoding="utf-8",
    )
    print(f"Generated {len(sections)} WebPlus fragments in {output}")


if __name__ == "__main__":
    main()
