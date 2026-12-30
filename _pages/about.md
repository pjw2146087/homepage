---
permalink: /
title: ""
author_profile: true
redirect_from:
  - /about/
  - /about.html
---

{% assign profile = site.data.profile %}
<div class="academic-profile">
  <span class="anchor" id="about-me"></span>
  {% for paragraph in profile.intro %}
  <p>{{ paragraph | escape }}</p>
  {% endfor %}

  <p>{{ profile.publication_summary | escape }}</p>

  {% for area in profile.research %}
  <p><strong>{{ area.name | escape }}</strong>　{{ area.description | escape }}</p>
  {% endfor %}
  <p class="openings-link"><a href="#-opportunities" target="_self">招生与招聘信息</a>　研究生、本科实习与毕业设计、工程师与科研助理</p>

  <h1 id="-educations">📖 Education</h1>
  <ul>
    {% for entry in profile.education %}
    <li><em>{{ entry.period | escape }}</em>，{{ entry.school | escape }}，{{ entry.description | escape }}{% if entry.advisor %}，导师为 {{ entry.advisor | escape }}{% endif %}。</li>
    {% endfor %}
  </ul>

  <h1 id="-experience">💼 Work Experience</h1>
  <ul>
    {% for entry in profile.experience %}
    <li><em>{{ entry.period | escape }}</em>，{{ entry.organization | escape }}，{{ entry.description | escape }}。</li>
    {% endfor %}
  </ul>

  <h1 id="-projects">🔬 Research Projects</h1>
  <p>{{ profile.project_summary | escape }}</p>
  <ul class="projects">
    {% for project in profile.projects %}
    <li>{{ project.name | escape }}，{{ project.fund | escape }}{% if project.period.size > 0 %}，<em>{{ project.period | escape }}</em>{% endif %}，<strong>{{ project.role | escape }}</strong>。</li>
    {% endfor %}
  </ul>

  <h1 id="-publications">📝 Publications</h1>
  <p>{{ profile.publication_period | escape }}</p>
  <p class="publication-key">* 表示通讯作者，# 表示导师。作者贡献见各条标注。</p>
  {% assign main_papers = site.data.publications | where_exp: "paper", "paper.source != 'github'" %}
  {% assign other_papers = site.data.publications | where: "source", "github" %}
  {% include publication-list.html papers=main_papers %}
  {% if other_papers.size > 0 %}
  <h2 id="other-publications">其他论文</h2>
  {% include publication-list.html papers=other_papers %}
  {% endif %}

  <h1 id="-academic-service">📚 Academic Service</h1>
  <ul>
    {% for item in profile.service %}
    <li>{{ item | escape }}</li>
    {% endfor %}
  </ul>

  <h1 id="-honors-and-awards">🎖 Honors and Awards</h1>
  <ul>
    {% for item in profile.awards %}
    <li><em>{{ item.period | escape }}</em>，{{ item.name | escape }}。</li>
    {% endfor %}
  </ul>

  <h1 id="-opportunities">📬 招生与招聘</h1>
  <p>请将个人简历发送至 <a href="mailto:{{ profile.email | escape }}">{{ profile.email | escape }}</a>。</p>
  {% for group in profile.recruitment %}
  <h2>{{ group.title | escape }}</h2>
  {% for paragraph in group.paragraphs %}
  <p>{{ paragraph | escape }}</p>
  {% endfor %}
  <p><strong>{{ group.label | escape }}</strong></p>
  <ol>
    {% for item in group.items %}
    <li>{{ item | escape }}</li>
    {% endfor %}
  </ol>
  {% if group.benefits.size > 0 %}
  <p><strong>聘用方式及待遇</strong></p>
  <ul>
    {% for benefit in group.benefits %}
    <li>{{ benefit | escape }}</li>
    {% endfor %}
  </ul>
  {% endif %}
  {% endfor %}

  <h1 id="-students">🎓 指导学生</h1>
  <ul class="student-guidance">
    {% for item in profile.mentoring %}
    <li><strong>{{ item.title | escape }}</strong>　{{ item.text | escape }}</li>
    {% endfor %}
  </ul>
</div>
