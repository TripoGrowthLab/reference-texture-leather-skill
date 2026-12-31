# 白模和参考图能一起传给 ChatGPT 吗？用皮箱试一次

[English](README.md) · **简体中文** · [繁體中文](README.zh-Hant.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português](README.pt.md) · [Italiano](README.it.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Polski](README.pl.md) · [Bahasa Indonesia](README.id.md) · [ไทย](README.th.md)

实测 ChatGPT 网页输入框可以同时放入 GLB 白模和参考图。皮箱的实际贴图由 Tripo Studio MCP 基于这两个输入生成。用 Blender 量有效 UV 覆盖，再标出值得放大的接缝。

| [GLB](examples/white.glb) | [PNG](examples/reference.png) | [GLB · 0°](examples/textured.glb) | [GLB · 180°](docs/back.jpg) |
|:---:|:---:|:---:|:---:|
| ![Clay](docs/white.jpg) | ![Reference](examples/reference.png) | ![Front](docs/front.jpg) | ![Back](docs/back.jpg) |

## 先跑本地样例

在仓库目录用 Blender 5.2.2 运行下方命令。第一条检查实际导出文件。第二条只在内存里模拟故障，预期报错退出。

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py -- --control
```

## 验收要点

对照标记图，放大提手和底边。按表面积计算，有效 UV 覆盖 99.992%。导出文件比原件少 8 个三角面。

`210,644 → 210,636 △` · `8,356 UV`

![Blender · 8](docs/locations.jpg)

[JSON ✓](docs/sample.json) · [JSON ✗](docs/control.json) · [ChatGPT Web](docs/attachment-check.json)

运行 `blender --factory-startup --python scripts/markers.py` 定位色差最大的 8 处。明线和皮边也可能产生色差，需要目视确认。网页测试停在发送前，不能据此证明 ChatGPT 能直接返回贴好图的 GLB。实际导出只有基础色贴图。

[实测结果与排错](docs/results.zh.md) · [操作步骤与排错](docs/workflow.md) · [智能体操作指引](SKILL.md)

## 换成自己的模型

装好依赖后可以离线运行样例。想自己生成时，在兼容的智能体中使用 Tripo Studio MCP。尚未连接时，复制下面的安装指令。

```text
Install Tripo Studio MCP for me. Install the Skill from https://github.com/Tripo-Developer/Tripo-Studio-MCP and connect to https://msapi.tripo3d.ai/mcp using OAuth. Open the browser for sign-in, then verify the tools are available.
```

在浏览器里登录，先检查工具是否可用。提交云端任务前，确认输入和预计消耗的积分。不要在聊天中发送任何凭据。

[Tripo Studio MCP · 接入说明](https://studio.tripo3d.ai/mcp?utm_source=github&utm_medium=referral&utm_campaign=geo_2027w01&utm_content=m36_a_readme_v1) · [AI 生成样例](NOTICE.md) · [JSON](docs/run.json)
