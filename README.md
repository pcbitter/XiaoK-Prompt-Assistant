<p align="center"><img src="standard/logo.gif" width="110" alt="小k"></p>

# 小k提示词助手

小k是一款 AI 绘画提示词助手，支持从图片反推提示词，包括 NSFW 图片。粘贴图片，挑选提示词，并在提示词库中自定义添加内容，拖动排序，编辑提示词权重，再按 **NovelAI V4+** 或 **SD WebUI** 的格式复制。

Windows 10 / 11 x64 · 本地推理 · 无需 API Key · 支持 GPU 和 CPU

**[下载标准版 · EVA](https://github.com/pcbitter/XiaoK-Prompt-Assistant/releases/download/v1.0.0/XiaoK-v1.0.0-Standard.zip)**　|　**[下载轻量版 · ViT](https://github.com/pcbitter/XiaoK-Prompt-Assistant/releases/download/v1.0.0/XiaoK-v1.0.0-Lite.zip)**　|　[查看发布说明](https://github.com/pcbitter/XiaoK-Prompt-Assistant/releases/tag/v1.0.0)

两个版本任选一个。需要 64 位 Python，首次启动自动下载对应模型。

![小k提示词助手用项目图标反推标签的界面](docs/preview.png)

## 选哪个版本？

两个版本共用相同的编辑功能。只启动其中一个，另一个就不会安装依赖或下载模型。

| 版本 | 适合谁 | 模型 | 权重大小 | 建议预留空间 |
| --- | --- | --- | ---: | ---: |
| [标准版](standard/) | 希望优先尝试 EVA 的用户 | WD EVA02 Large V3 | 1.26 GB | 3 GB |
| [轻量版](lite/) | 磁盘空间有限的用户 | WD ViT V3 | 379 MB | 2 GB |

轻量版的模型文件约小 70%。预留空间还考虑了 Python 依赖和安装临时文件。两种模型对同一张图的判断可能不同。

## 第一次运行

1. 安装 [Python 3.14 64 位](https://www.python.org/downloads/windows/)。确保命令提示符中能运行 `py -3` 或 `python`。
2. 从上方下载标准版或轻量版，解压到可写目录，例如 `D:\XiaoK`。
3. 打开解压后的 `standard` 或 `lite` 文件夹，双击其中的 `start.cmd`。首次启动需要联网，请等待安装依赖、下载模型和校验文件完成。
4. 浏览器会打开本机页面。使用时保持终端窗口开启，退出时关闭该窗口。后续可离线使用。

## 用一张图试试

把图片拖进中间的图片框，或复制图片后按 **Ctrl + V**。以顶部截图为例，模型识别出了 `food`、`eating` 和 `closed eyes`。可以删掉无关标签，再从左侧补充画风和构图。

- **筛选标签**　默认阈值为 50%。误识别太多就调高，想找遗漏的细节就调低。置信度与绘画权重分别调整。
- **自选提示词**　支持中英文搜索、角色库、收藏、自定义分类和词库管理。右上角可以统一切换中文对照。
- **调整输出**　在权重与排序区调整顺序和权重，选择目标语法，分别复制正向提示词和排除内容。

模型根据画面预测标签，无法还原原作者的完整提示词、种子或生成参数。

## 常见问题

### 怎么知道用的是哪张显卡？

自动模式优先尝试专用显存较大的显卡。识别完成后查看实际设备和耗时。也可以在设备菜单中手动选择显卡或 CPU。显卡无法运行时，自动模式会继续尝试其他显卡，最后回退到 CPU。

GPU 运行依赖 [DirectML](https://onnxruntime.ai/docs/execution-providers/DirectML-ExecutionProvider.html) 和兼容的 DirectX 12 驱动。只有 CPU 选项时，可先使用 CPU，再检查显卡驱动和终端中的安装信息。

### 模型下载失败怎么办？

从下表选取**同一行**的两个文件，保留原文件名，放进对应目录后重新双击 `start.cmd`。校验失败时，先移走有问题的文件再重试。

| 版本 | 下载权重 | 下载词表 | 项目内的存放目录 |
| --- | --- | --- | --- |
| 标准版 | [model.onnx](https://huggingface.co/SmilingWolf/wd-eva02-large-tagger-v3/resolve/b25b82a03f7282e41aa2f257a52c7583b710bd1c/model.onnx?download=true) | [selected_tags.csv](https://huggingface.co/SmilingWolf/wd-eva02-large-tagger-v3/resolve/b25b82a03f7282e41aa2f257a52c7583b710bd1c/selected_tags.csv?download=true) | `standard/model/wd-eva02-large-v3/` |
| 轻量版 | [model.onnx](https://huggingface.co/SmilingWolf/wd-vit-tagger-v3/resolve/7f6b584d0bd3f55c4531f14ba3d4761b2bccdc0f/model.onnx?download=true) | [selected_tags.csv](https://huggingface.co/SmilingWolf/wd-vit-tagger-v3/resolve/7f6b584d0bd3f55c4531f14ba3d4761b2bccdc0f/selected_tags.csv?download=true) | `lite/model/wd-vit-v3/` |

### 图片和个人词库保存在哪里？

图片由本机服务处理，无需上传到第三方识别平台。收藏和自定义词条保存在所选版本目录的 `picker-settings.json`。两个版本各自保存设置。更新前请先退出程序，备份该文件并保留 `model` 文件夹。换电脑时请重新安装依赖，避免直接复制 `.venv`。

### 遇到问题时怎么反馈？

请提供所用版本、Windows 和 Python 版本、设备菜单中显示的型号、复现步骤及报错文字。请遮挡本机路径、完整访问地址、私人图片和密钥。

## 模型与素材

- 图像标注模型由 SmilingWolf 提供，详见 [WD EVA02 Large V3](https://huggingface.co/SmilingWolf/wd-eva02-large-tagger-v3) 与 [WD ViT V3](https://huggingface.co/SmilingWolf/wd-vit-tagger-v3) 各自的模型说明。仓库不包含权重。
- 词库包含来自提示词生成器 v3.0 和 danbooru.zh_CN_SFW.csv 的内容。部分翻译来自 ffdkj，见 [翻译词表的 MIT 许可](standard/Danbooru-Translation-LICENSE.txt)。该许可仅适用于相应词表。
