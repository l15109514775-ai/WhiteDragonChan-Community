# WhiteDragonChan · 白龙娘

**[下载 Blender 模型](https://github.com/l15109514775-ai/WhiteDragonChan-Community/releases/download/B72/WhiteDragonChan-B72-Blender.zip)**　·　[观看 4K60 动作演示](https://github.com/l15109514775-ai/WhiteDragonChan-Community/releases/download/B72/WhiteDragonChan-V73-4K60.mp4)　·　[发行页与校验文件](https://github.com/l15109514775-ai/WhiteDragonChan-Community/releases/tag/B72)

[![白龙娘长发造型，单眼眨眼并抬手比耶](docs/showcase.jpg)](https://github.com/l15109514775-ai/WhiteDragonChan-Community/releases/download/B72/WhiteDragonChan-V73-4K60.mp4)

白龙娘是一套可编辑的 Blender 角色。B72 提供长发、高盘发和两份工程，内嵌贴图并附带动作缓存。V73 演示用 28 秒展示眼神、手势、步态、水袖、翼尾和眨眼比耶。

## 打开模型

完整解压 **WhiteDragonChan-B72-Blender.zip**，保留工程旁的缓存文件夹。使用 Blender 5.2.6 LTS 即可离线查看，无需开启自动脚本。

| 想看什么 | 打开哪个文件 |
| --- | --- |
| 角色结构与自拍姿势 | `static/WhiteDragonChan_Selfie.blend` |
| 抬手、比耶、眨眼与放下 | `animation/WhiteDragonChan_Wink.blend`，24 fps，共 108 帧 |

在 `WDC.Appearance` 上切换 `Bun` 可以更换发型。工程按整数帧回放，关闭运动模糊。修改骨姿或网格点序后，需要重算相应缓存。头发仍有非流形区域，打印前需要另外处理。

[AI 入口](AI_INDEX.json) · [文件清单](ai/package.json) · [校验与分段渲染](USAGE.md) · [演示分镜](docs/SHOWCASE.md)

## 署名与许可

- **角色模型**、配套贴图与工程文件的可授权部分按 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans) 免费分享。请保留署名，注明修改，限非商业使用，分享改编时遵守相同方式共享条款。
- **独立工具与工具文档**采用 [MIT](LICENSE)，可在保留许可声明的前提下商用和修改。模型、图像及视频分别适用其权利说明。
- 原设 [ZipZipPipe](https://space.bilibili.com/4168597) · 社区补全 [lmy414](https://github.com/lmy414/ai-chan-sheets) · 三维改编与维护 WhiteDragon · 初始头模 Tripo Studio。完整来源与改动见 [NOTICE](NOTICE.txt)。

独立非官方同人项目。欢迎通过 Issues 提交可复现的问题，附上 Blender 版本、工程名、发型、帧号和截图。
