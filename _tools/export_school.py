"""Generate editable WebPlus HTML fragments locally. No network access or publishing."""
import argparse
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import unquote, urlsplit


DATA = Path(__file__).resolve().parents[1] / "_data"
SCHOOL_CSS = Path(__file__).with_name("webplus.css")
HOMEPAGE = "https://pjw2146087.github.io/homepage/"
SELF = re.compile(
    r"(?<!\w)(?:Pan\s+J|Jiawen\s+Pan|潘家文)(?!\w)"
    r"\*?(?:\s*(?:（[^（）]*）|\([^()]*\)))?", re.IGNORECASE
)
VENUE_DOI = re.compile(r"\s*DOI\s*[:：]\s*(10\.\d{4,9}/\S+)$", re.IGNORECASE)


def paragraph(text):
    return f"<p>{escape(text)}</p>"


def heading(text, anchor=""):
    where = f' id="{anchor}"' if anchor else ""
    return f'<p{where} class="pjw-heading"><strong>{escape(text)}</strong></p>'


def listing(items):
    return "<ol>\n" + "\n".join(f"<li>{escape(s)}</li>" for s in items) + "\n</ol>"


def recruitment(profile):
    parts = [heading("招生信息", "pjw-admissions")]
    email = escape(profile["email"])
    parts.append(f'<p>请将个人简历发送至 <a href="mailto:{email}">{email}</a>。</p>')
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
    doi = paper.get("doi", "").strip()
    if match:
        doi = match.group(1)
        venue = venue[:match.start()].rstrip(". ")
        url = url or f"https://doi.org/{doi}"
    if doi and not url:
        url = f"https://doi.org/{doi}"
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
    parts = [heading("知识产权", "pjw-ip")]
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


def navigation(profile):
    links = [
        ("header", "个人简介"), ("pjw-edu", "教育与工作"), ("pjw-research", "研究领域"),
        ("pjw-projects", "科研项目"), ("pjw-papers", "学术成果"), ("pjw-ip", "知识产权"),
    ]
    if profile.get("awards"):
        links.append(("pjw-awards", "荣誉奖励"))
    links.append(("pjw-admissions", "招生信息"))
    if profile.get("mentoring"):
        links.append(("pjw-students", "指导学生"))
    return '<p class="pjw-nav">' + ' '.join(
        f'<a href="#{target}">{label}</a>' for target, label in links
    ) + '</p>'


def render(profile, publications):
    bio = [
        *profile["intro"],
        profile["publication_summary"],
    ]
    homepage_link = f'<a href="{HOMEPAGE}" style="color:#0070C0;text-decoration:underline">{HOMEPAGE}</a>'
    intro = [navigation(profile), heading("个人简介", "pjw-about")]
    intro.extend(paragraph(line).replace(HOMEPAGE, homepage_link) for line in bio if line.strip())
    if not any(HOMEPAGE in line for line in bio):
        intro.append(f'<p>更多信息请参阅<a href="{HOMEPAGE}">个人学术主页</a>。</p>')
    notice = profile.get("recruitment_notice", "").strip()
    if notice:
        intro.append('<p><a href="#pjw-admissions">招生信息</a>　'
                     f'<strong style="color:#FF0000">{escape(notice)}</strong></p>')
    css = SCHOOL_CSS.read_text(encoding="utf-8")
    intro.append("<style>" + "".join(s.strip() for s in css.splitlines()) + "</style>")
    fields = []
    for area in profile["research"]:
        fields.append(f'<p><strong>{escape(area["name"])}</strong>　{escape(area["description"])}</p>')
    fields.extend(recruitment(profile))
    if profile.get("mentoring"):
        fields.append(heading("指导学生", "pjw-students"))
        for item in profile["mentoring"]:
            fields.append(f'<p><strong>{escape(item["title"])}</strong>　{escape(item["text"])}</p>')
    papers = [citation(p) for p in publications]
    if not papers:
        raise ValueError("没有可供学校主页展示的论文，请核对数据来源")
    period = profile["publication_period"].strip()
    projects = [paragraph(profile["project_summary"])] if profile["project_summary"].strip() else []
    projects.append('<ul class="pjw-project-list">')
    for p in profile["projects"]:
        text = "，".join(filter(None, [p["name"], p["fund"], p.get("period")]))
        role = f'，<strong>{escape(p["role"])}</strong>' if p.get("role") else ""
        projects.append(f"<li>{escape(text)}{role}。</li>")
    projects.append("</ul>")
    achievements = intellectual_property(profile)
    if any(profile["service"]):
        achievements.append(heading("学术服务"))
        achievements.extend(paragraph(line) for line in profile["service"] if line.strip())
    sections = {
        "01-自我介绍": intro,
        "02-教育经历": [
            paragraph(f'{e["period"]}，{e["school"]}，{e["description"]}'
                      + (f'，导师为 {e["advisor"]}' if e.get("advisor") else ""))
            for e in profile["education"]
        ],
        "03-工作经历": [
            paragraph("，".join(filter(None, [e["period"], e["organization"], e.get("description")])))
            for e in profile["experience"]
        ],
        "04-研究领域": fields,
        "05-科研项目": projects,
        "06-论文著作": ([paragraph(period)] if period else []) + ['<ol class="pjw-papers">', *papers, "</ol>"],
        "07-科技成果-知识产权": achievements,
    }
    for key, target in (("02-教育经历", "edu"), ("04-研究领域", "research"),
                        ("05-科研项目", "projects"), ("06-论文著作", "papers")):
        if sections[key]:
            sections[key][0] = sections[key][0].replace(">", f' id="pjw-{target}">', 1)
    if profile.get("awards"):
        sections["08-荣誉及奖励"] = [heading("荣誉奖励", "pjw-awards"), *awards_by_year(profile["awards"])]
    return sections


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="WebPlus 片段输出目录")
    output = parser.parse_args().output
    profile = json.loads((DATA / "profile.json").read_text(encoding="utf-8"))
    publications = json.loads((DATA / "publications.json").read_text(encoding="utf-8"))
    sections = render(profile, publications)
    output.mkdir(parents=True, exist_ok=True)
    panels = []
    for name, parts in sections.items():
        source = "\n".join(parts)
        (output / f"{name}.html.txt").write_text(source + "\n", encoding="utf-8")
        panels.append(f'<h2>{escape(name)}</h2><textarea readonly>{escape(source)}</textarea>')
    instructions = (
        "在中文信息中打开对应栏目，点击「代码」，备份原文后全选替换。切到「可视化」核对，再点「保存」。\n"
        "02、03、08 和 01 在「个人简介」下，07 对应「科技成果」。初次更新时请最后保存 01，它包含导航和页面样式。\n"
        "保存后打开 https://teacher.fafu.edu.cn/pjw/ 检查。GitHub 不会自动登录或修改学校网站。\n"
    )
    (output / "使用提示.txt").write_text(
        instructions, encoding="utf-8",
    )
    (output / "WebPlus.html").write_text(
        '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>学校主页 · 分栏发布</title><style>body{max-width:950px;margin:32px auto;padding:0 5%;'
        'font:16px/1.75 system-ui;color:#36404a}h2{font-size:18px;color:#166684}textarea{width:100%;'
        'height:9em;padding:12px;box-sizing:border-box;border:1px solid #c7d4df;border-radius:6px;'
        'font:14px/1.6 monospace}p{white-space:pre-line}</style><h1>学校主页 · 分栏发布</h1>'
        f'<p>{escape(instructions)}</p>' + "".join(panels) + '</html>', encoding="utf-8",
    )
    print(f"Generated {len(sections)} WebPlus fragments in {output}")


if __name__ == "__main__":
    main()
