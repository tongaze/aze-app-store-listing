# Aze App Store Listing

[English](README.md)

## 介绍

这个 [Codex 技能](skills/aze-app-store-listing/SKILL.md) 根据 App 工程里已实现的功能和真实界面，为首发或版本更新准备 App Store 上架资料。你可以只要文案、只做截图，也可以生成完整资料包。默认提供简体中文和美式英文，支持指定其他语言。

- **多语言商店文案**　沿用你确认的各语言应用名称（商店标题），分别撰写副标题、关键词、推广文本和应用描述。版本更新时还会撰写「此版本更新内容」。
- **ASO 分析**　按目标市场分析用户会搜什么、最关心哪些功能，说明关键词的选择依据，并建议副标题和首张截图突出哪个卖点。
- **成套商店截图**　按语言和设备挑选真实界面，通常每种语言制作 3–5 张。每张配一句卖点标题，按推荐展示顺序排版，适配 iPhone、iPad、Apple Watch 和 macOS。
- **图标与推广素材**　准备应用图标，分别设计产品页标题图和搜索结果图，附安全区预览。还可按需制作社交平台海报。
- **离线审阅与交付**　校验字段长度、图片尺寸和文件完整性，生成离线审阅页和 ZIP。保留各语言原文、原始截图、可编辑源文件、上传成图及记录对应关系的 `manifest.json`。

## 怎么使用

安装 Python 3.9+，将 `APP_REPO` 设为 App 工程的绝对路径。在本仓库根目录选择一组命令运行。请将工程内的 `.venv-listing/` 加入 Git 忽略列表。

**macOS / Linux**

```sh
mkdir -p "${APP_REPO:?Set APP_REPO first}/.agents/skills"
cp -R skills/aze-app-store-listing "$APP_REPO/.agents/skills/"
python3 -m venv "$APP_REPO/.venv-listing"
"$APP_REPO/.venv-listing/bin/python" -m pip install -r skills/aze-app-store-listing/requirements.txt
```

**Windows PowerShell**

```powershell
if (-not $APP_REPO) { throw 'Set $APP_REPO first' }
$Skills = Join-Path $APP_REPO '.agents\skills'
New-Item -ItemType Directory -Force -Path $Skills | Out-Null
Copy-Item -Recurse -Force .\skills\aze-app-store-listing $Skills
python -m venv "$APP_REPO\.venv-listing"
& "$APP_REPO\.venv-listing\Scripts\python.exe" -m pip install -r .\skills\aze-app-store-listing\requirements.txt
```

苹果应用的编译和自动截图需要 Mac。Windows 可[导入真实截图并指定字体](skills/aze-app-store-listing/references/capture.md#windows)，完成文案、排版、校验和离线打包。

用 Codex 打开 App 工程，换成自己的应用名和版本后发送这句话。

> 用 `$aze-app-store-listing` 为 macOS 1.0 首发准备中英文上架资料。中文名「口袋花圃」，英文名 Pocket Plot。保留原图和可编辑源文件，生成离线审阅页和 ZIP。

## 效果

双击资料包里的 `index.html`，就能离线对照中英文文案、检查字段长度并逐项复制。

![口袋花圃的中英文文案对照与逐项复制](docs/review.png)

按上传顺序查看截图，切换原图和成图，放大检查细节，或下载单张、整组和完整资料包。

![口袋花圃的 macOS 截图顺序、原图切换和下载](docs/screenshots.png)

[MIT 开源协议](LICENSE)
