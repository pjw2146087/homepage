"""Generate editable WebPlus HTML fragments locally. No network access or publishing."""
import argparse
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import unquote, urlsplit


DATA = Path(__file__).resolve().parents[1] / "_data"
HOMEPAGE = "https://pjw2146087.github.io/homepage/"
SELF = re.compile(
    r"(?<!\w)(?:Pan\s+J|Jiawen\s+Pan|潘家文)(?!\w)"
    r"\*?(?:\s*(?:（[^（）]*）|\([^()]*\)))?", re.IGNORECASE
)
VENUE_DOI = re.compile(r"\s*DOI\s*[:：]\s*(10\.\d{4,9}/\S+)$", re.IGNORECASE)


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
    authors = SELF.sub(
        r'<strong style="color:#C00000;text-decoration:underline">\g<0></strong>',
        escape(paper["authors"].strip().rstrip(".")),
    )
    venue = paper["venue"].strip().rstrip(".")
    url = paper.get("url", "").strip()
    # Keep publisher landing pages as targets, even if the DOI is in the citation.
    match = VENUE_DOI.search(venue)
    doi = ""
    if match:
        doi = match.group(1)
        venue = venue[:match.start()].rstrip(". ")
        url = url or f"https://doi.org/{doi}"
    result = f'{authors}. {escape(paper["title"])}{escape(venue)}.'
    if url:
        address = urlsplit(url)
        if address.scheme != "https" or not address.hostname:
            raise ValueError(f"请核对论文链接 {url!r}")
        if not doi:
            path = unquote(address.path)
            if address.hostname in {"doi.org", "dx.doi.org"}:
                doi = path.lstrip("/")
            elif "/doi/10." in path:
                doi = path.split("/doi/", 1)[1]
        label = f"DOI:{doi}" if doi else "论文链接"
        result += (f' <a href="{escape(url)}" style="color:#0070C0;'
                   f'text-decoration:underline;overflow-wrap:anywhere">{escape(label)}</a>')
    note = paper.get("note", "").strip()
    if note:
        result += f' （<strong style="color:#0000FF">{escape(note)}</strong>）'
    return f'<li style="color:#000000">{result}</li>'


def intellectual_property(profile):
    parts = []
    patents = profile.get("patents", [])
    software = profile.get("software_copyrights", [])
    if patents:
        parts.extend([heading("专利"), listing([
            "，".join(filter(None, [p["title"], f'申请号 {p["application_number"]}', p.get("type")]))
            for p in patents
        ])])
    parts.append(heading("软件著作"))
    if software:
        parts.append(listing([
            f'{s["title"]}，{s["year"]}，{s["registration_number"]}，软件著作权登记。'
            for s in software
        ]))
    return parts


def awards_by_year(awards):
    years = {}
    for entry in awards:
        year = str(entry["year"])
        fields = (year, entry["name"], entry.get("award"), entry.get("role"))
        years.setdefault(year, []).append("，".join(filter(None, fields)))
    parts = []
    for year in sorted(years, reverse=True):
        parts.extend([
            f'<h2 style="color:#1E709B;font-weight:400">{escape(year)}</h2>',
            listing(years[year]),
        ])
    return parts


def render(profile, publications):
    bio = [
        *profile["intro"],
        profile["publication_summary"],
        profile["project_summary"],
        *profile["service"],
    ]
    homepage_link = f'<a href="{HOMEPAGE}" style="color:#0070C0;text-decoration:underline">{HOMEPAGE}</a>'
    intro = [paragraph(line).replace(HOMEPAGE, homepage_link) for line in bio if line.strip()]
    if not any(HOMEPAGE in line for line in bio):
        intro.append(f'<p>更多信息请参阅<a href="{HOMEPAGE}">个人学术主页</a>。</p>')
    fields = []
    for area in profile["research"]:
        fields.extend([heading(area["name"]), paragraph(area["description"])])
    fields.extend(recruitment(profile))
    papers = [citation(p) for p in publications if p["source"] in ("school", "resume")]
    if not papers:
        raise ValueError("没有可供学校主页展示的论文，请核对数据来源")
    period = profile["publication_period"].strip()
    return {
        "01-自我介绍": intro,
        "02-教育经历": [
            paragraph(f'{e["period"]}，{e["school"]}，{e["description"]}'
                      + (f'，导师为 {e["advisor"]}' if e.get("advisor") else ""))
            for e in profile["education"]
        ],
        "03-工作经历": [
            paragraph("，".join(filter(None, [e["period"], e["organization"], e.get("description")])))
            for e in profile["experience"] if e["source"] in ("school", "resume")
        ],
        "04-研究领域": fields,
        "05-科研项目": [
            paragraph("，".join(filter(None, [p["name"], p["fund"], p.get("period"), p["role"]])))
            for p in profile["projects"]
        ],
        "06-论文著作": ([paragraph(period)] if period else []) + ["<ol>", *papers, "</ol>"],
        "07-科技成果-知识产权": intellectual_property(profile),
        "08-荣誉及奖励": awards_by_year(profile.get("awards", [])),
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
