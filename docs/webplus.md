# GitHub 与学校主页同步

日常在 `v2` 分支改 [个人资料](../_data/profile.json) 和 [论文列表](../_data/publications.json)。[GitHub 主页](https://pjw2146087.github.io/homepage/) 自动部署。[学校主页](https://teacher.fafu.edu.cn/pjw/) 由教师在 WebPlus 核对并保存，仓库不持有学校的账号密码或登录会话。

## 下载本次内容

1. 推送后打开 [Export WebPlus content](https://github.com/pjw2146087/homepage/actions/workflows/webplus-export.yml)，选中对应提交的成功运行。
2. 登录 GitHub 后，在运行详情的 Artifacts 中下载 `webplus-fragments`，解压并打开 `WebPlus.html`。每个文本框都可以单独全选、复制。也可用同名的 `.html.txt` 文件。
3. 生成的文件保留 14 天。过期后可以在工作流页面选 Run workflow 和 `v2` 再生成一次。

从仓库根目录运行以下命令也能在本地生成相同内容。仅需 Python 3，输出文件放在仓库外。

```sh
python _tools/export_school.py --output "../WebPlus"
```

## 对应栏目

只更新本次改过的栏目。首次整体发布时最后更新 01，确保新导航指向的正文已经保存。

| 文件 | WebPlus 中文信息入口 | 主要来源 |
| --- | --- | --- |
| 01 自我介绍 | 个人简介 → 自我介绍 | 简介、招生提示、导航和 [_tools/webplus.css](../_tools/webplus.css) |
| 02 教育经历 | 个人简介 → 教育经历 | education |
| 03 工作经历 | 个人简介 → 工作经历 | experience |
| 04 研究领域 | 研究领域 | research、recruitment、mentoring、email |
| 05 科研项目 | 科研项目 | projects、project_summary |
| 06 论文著作 | 论文著作 | publications.json、publication_period |
| 07 科技成果 | 科技成果 | patents、software_copyrights、service |
| 08 荣誉及奖励 | 个人简介 → 荣誉及奖励 | awards，按年份倒序，年内按录入顺序，不输出学生姓名 |

1. 进入对应栏目，点「代码」，先将原文复制到本地备份。
2. 将该栏全部源码替换为新片段，切回「可视化」检查内容，点「保存」。网页上只粘贴对应文本框的内容。
3. 用原地址刷新正式页，核对更新栏目和导航。01 的样式只影响公开页的显示，职称仍保存在学校系统。若网站调整模板，优先检查原网址的显示效果。
4. 如需恢复，按同样方法粘贴该栏原文并保存。不要在个人信息的「主页地址」框填写外部网址。

学校端把标题、列表等分开保存。首次添加或清空全部荣誉、指导学生时，同时更新 01 的导航。若取消某栏目内容，还需要手动核对学校端是否仍保留原文。
