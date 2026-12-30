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
  {% assign homepage_url = site.url | append: site.baseurl | append: "/" %}
  {% capture homepage_link %}<a class="profile-homepage" href="{{ homepage_url | escape }}" rel="noopener">{{ homepage_url | escape }}</a>{% endcapture %}
  {% for paragraph in profile.intro %}
  <p>{{ paragraph | escape | replace: homepage_url, homepage_link }}</p>
  {% endfor %}

  {% if profile.publication_summary.size > 0 %}<p>{{ profile.publication_summary | escape }}</p>{% endif %}

  {% for area in profile.research %}
  <p><strong>{{ area.name | escape }}</strong>　{{ area.description | escape }}</p>
  {% endfor %}
  <p class="openings-link">
    <a href="#-opportunities" target="_self">招生信息</a>
    <span class="openings-notice">{{ profile.recruitment_notice | escape }}</span>
  </p>

  <h1 id="-educations">📖 教育背景</h1>
  <ul>
    {% for entry in profile.education %}
    <li><em>{{ entry.period | escape }}</em>，{{ entry.school | escape }}，{{ entry.description | escape }}{% if entry.advisor.size > 0 %}，导师为 {{ entry.advisor | escape }}{% endif %}。</li>
    {% endfor %}
  </ul>

  <h1 id="-experience">💼 工作经历</h1>
  <ul>
    {% for entry in profile.experience %}
    <li><em>{{ entry.period | escape }}</em>，{{ entry.organization | escape }}{% if entry.description.size > 0 %}，{{ entry.description | escape }}{% endif %}。</li>
    {% endfor %}
  </ul>

  <h1 id="-projects">🔬 科研项目</h1>
  {% if profile.project_summary.size > 0 %}<p>{{ profile.project_summary | escape }}</p>{% endif %}
  <ul class="projects">
    {% for project in profile.projects %}
    <li>{{ project.name | escape }}，{{ project.fund | escape }}{% if project.period.size > 0 %}，<em>{{ project.period | escape }}</em>{% endif %}{% if project.role.size > 0 %}，<strong>{{ project.role | escape }}</strong>{% endif %}。</li>
    {% endfor %}
  </ul>

  <h1 id="-publications">📝 学术成果</h1>
  {% if profile.publication_period.size > 0 %}<p>{{ profile.publication_period | escape }}</p>{% endif %}
  {% include publication-list.html papers=site.data.publications %}

  <h1 id="-intellectual-property">💡 知识产权</h1>
  <h2 id="patents">专利</h2>
  <ol class="ip-list">
    {% for patent in profile.patents %}
    <li>{{ patent.title | escape }}，<span>申请号 {{ patent.application_number | escape }}</span>{% if patent.type.size > 0 %}，<span>{{ patent.type | escape }}</span>{% endif %}</li>
    {% endfor %}
  </ol>

  <h2 id="software-copyrights">软件著作</h2>
  {% if profile.software_copyrights.size > 0 %}
  <ol class="ip-list">
    {% for software in profile.software_copyrights %}
    <li>{{ software.title | escape }}，{{ software.year | escape }}，<span>{{ software.registration_number | escape }}</span>，软件著作权登记。</li>
    {% endfor %}
  </ol>
  {% endif %}

  {% assign service_text = profile.service | join: "" | strip %}
  {% if service_text.size > 0 %}
  <h1 id="-academic-service">📚 Academic Service</h1>
  <ul>
    {% for item in profile.service %}
    {% if item.size > 0 %}<li>{{ item | escape }}</li>{% endif %}
    {% endfor %}
  </ul>
  {% endif %}

  {% if profile.awards.size > 0 %}
  <h1 id="-honors-and-awards">🏆 荣誉奖励</h1>
  {% assign award_years = profile.awards | group_by: "year" | sort: "name" | reverse %}
  {% for group in award_years %}
  <section class="award-year" aria-labelledby="awards-{{ group.name | escape }}">
    <h2 id="awards-{{ group.name | escape }}">{{ group.name | escape }}</h2>
    <ol>
      {% for item in group.items %}
      <li>{{ item.year | escape }}，{{ item.name | escape }}{% if item.award.size > 0 %}，{{ item.award | escape }}{% endif %}{% if item.role.size > 0 %}，{{ item.role | escape }}{% endif %}</li>
      {% endfor %}
    </ol>
  </section>
  {% endfor %}
  {% endif %}

  <h1 id="-opportunities">📬 招生信息</h1>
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
