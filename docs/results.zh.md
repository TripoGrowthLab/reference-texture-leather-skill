# 参考图贴好后，怎么检查接缝、背面和网格变化

[English](results.md) · **简体中文** · [返回项目](../README.zh.md)

**原件与贴好图的模型外形尺寸相同，能按顶点直接套回去吗？** 先检查两份网格和 UV 的对应关系。这个样例从 210,644 面变为 210,636 面，少了 8 个三角面。先保留两份文件，用导出副本检查外观。

## 先确认真正执行贴图的工具

在 ChatGPT 网页草稿中，我们成功同时附上 GLB 和参考图，发送前移除了文件。这个操作只验证附件能加入。实际贴图从 Codex 调用 Tripo Studio MCP，输入为[白模](../examples/white.glb)和[参考图](../examples/reference.png)。输出的[皮箱](../examples/textured.glb)有一张 2,048 × 2,048 的底色贴图。另一次补 PBR 的任务失败，返回值未说明原因。

[附件记录](attachment-check.json) · [正面](front.jpg) · [背面](back.jpg)

## 分开查三项

| 检查项 | 本例结果 | 该怎么读 |
| --- | --- | --- |
| 有效 UV 表面积 | 99.992% | 用三维表面积加权。未测 UV 岛重叠和排布效率。 |
| 接缝色差 | 8,356 条配对边中，7,216 条两侧均为暖棕色 | 这组边的色差第 95 百分位为 0.0884。先放大看提手和底边。 |
| glTF 校验 | 清理后 0 错误、0 警告 | 原始导出有两个零长度切线。本例只移除了未使用的切线通道。 |

![色差较高的八个位置](locations.jpg)

黄铜件与皮革交界也可能颜色骤变。应看清材料分界再决定是否补画。有法线贴图的模型要另查切线基，不能直接套用本例的清理方式。

## 本地复查

在仓库根目录分别运行下面两条 Blender 5.2.2 命令。第二条故意在内存中压平部分 UV，有效表面积降到 89.989%，预期返回非零状态。

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py -- --control
```

[原记录](sample.json) · [反例](control.json) · [各阶段文件校验值](results.md#gltf-validation) · [实际工作流](workflow.md)
