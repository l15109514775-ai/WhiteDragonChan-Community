# 核验与分段渲染

[V73 演示](https://github.com/l15109514775-ai/WhiteDragonChan-Community/releases/download/B72/WhiteDragonChan-V73-4K60.mp4) 可直接播放。Blender ZIP 中包含静态和自拍动画两份工程。

## 核验文件

使用 Python 3.11 或更新版本，在此目录执行。可传入 ZIP 或完整解压目录。工具不联网。校验资产完整性时，先从可信来源核实发布者和包的 SHA-256。

```text
python tools/check_package.py WhiteDragonChan-B72-Blender.zip --sha256 ed2bd4a2d56cea5905a9182cc39a4ff45f0ae8130fe87a29dfd2a55d6b6aee5e
```

## 分配渲染

以下示例在 Blender 可执行文件可用、且已把完整资产包解压到名为 bundle 的目录后使用。第一个命令只检查和列出任务，不会写图片。

```text
blender -b --factory-startup --disable-autoexec --offline-mode bundle/animation/WhiteDragonChan_Wink.blend --python-exit-code 1 -P tools/render_part.py -- --part 1/4
```

只渲染一张小图时用 `--frame 52 --preview --render --output <绝对输出目录>` 替换最后的 `--part 1/4`。盘发全身可加 `--style bun --view full`。

四个协作者分别使用 `--part 1/4` 到 `--part 4/4`，并追加 `--render --output <绝对输出目录>`。对应 1–27、28–54、55–81、82–108 帧。统一 Blender 版本、设备、镜头、发型与渲染选项，按编号合并 PNG。已有同名帧会停止，重复试验宜另开输出目录。

已验证动作的时基为 24 fps 整帧，运动模糊关闭。针对本镜头的 294 份缓存不适用于改动作、改网格或直接插帧。本工具提供已有动作的回放与渲染。服装和头发的重新解算需独立工程。
