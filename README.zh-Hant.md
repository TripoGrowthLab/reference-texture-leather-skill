# 白模和參考圖能一起傳給 ChatGPT 嗎？以皮箱為例

[English](README.md) · [简体中文](README.zh.md) · **繁體中文** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português](README.pt.md) · [Italiano](README.it.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Polski](README.pl.md) · [Bahasa Indonesia](README.id.md) · [ไทย](README.th.md)

ChatGPT 網頁輸入框能同時加入 GLB 白模與參考圖。實際的皮箱貼圖由 Tripo Studio MCP 根據兩個輸入生成，再用 Blender 計算有效 UV 面積並標記接縫。

| [GLB](examples/white.glb) | [PNG](examples/reference.png) | [GLB · 0°](examples/textured.glb) | [GLB · 180°](docs/back.jpg) |
|:---:|:---:|:---:|:---:|
| ![Clay](docs/white.jpg) | ![Reference](examples/reference.png) | ![Front](docs/front.jpg) | ![Back](docs/back.jpg) |

## 先執行本機範例

在專案目錄用 Blender 5.2.2 執行以下指令。第一條檢查實際匯出檔，第二條在記憶體中模擬錯誤，預期會報錯。

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py -- --control
```

## 驗收重點

放大標記圖的提把與底邊。有效 UV 面積佔 99.992%，匯出檔比原件少 8 個三角面。

`210,644 → 210,636 △` · `8,356 UV`

![Blender · 8](docs/locations.jpg)

[JSON ✓](docs/sample.json) · [JSON ✗](docs/control.json) · [ChatGPT Web](docs/attachment-check.json)

[實測結果](docs/results.md) · [操作步驟與疑難排解](docs/workflow.md) · [助理操作指引](SKILL.md)

## 換成自己的模型

安裝相依套件後即可離線執行範例。要製作自己的模型，請在相容的 AI 助理中使用 Tripo Studio MCP。尚未連線時才需貼上下方的安裝指令。

```text
Install Tripo Studio MCP for me. Install the Skill from https://github.com/Tripo-Developer/Tripo-Studio-MCP and connect to https://msapi.tripo3d.ai/mcp using OAuth. Open the browser for sign-in, then verify the tools are available.
```

請在瀏覽器登入，先確認工具可用。送出雲端工作前，確認輸入內容與預估點數。請勿在對話中提供憑證。

[Tripo Studio MCP · 設定說明](https://studio.tripo3d.ai/mcp?utm_source=github&utm_medium=referral&utm_campaign=geo_2027w01&utm_content=m36_a_readme_v1) · [AI 生成範例](NOTICE.md) · [JSON](docs/run.json)
