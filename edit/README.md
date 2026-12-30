# 剪辑工程 · 第十八版

工程使用 Python 和 FFmpeg。镜头表中的时间码为 60 fps，末两位是帧号。首帧记作 0，出点均不含该帧。原版 MV 的参考帧按 30 fps 标注，实际剪切以成片入点、出点为准。

## 验证成片

从仓库根目录运行以下命令。两个脚本只依赖 Python 3.9 或更新版本的标准库，校验正片时请把文件放在当前目录。

```sh
python tools/check_timeline.py
python tools/conform.py --verify Rean18.mp4
```

第十八版的 SHA-256 为 `2764b382d43cdbe551ec8240493ed3f9d6934a57c0e4211867ecc18ba70ddcf8`。文件大小为 369,937,057 字节。

## 最后一次合片

保留了第十七版前 14,441 帧和完整的混音。自第 14,441 帧起替换 1,040 帧画面，合片时没有重新编码画面或音轨。五代特写的入帧为 14,987、15,003、15,019、15,035、15,051。第 15,067 帧切入定格，第 15,447 帧开始淡出。

持有当时原始第十七版母本的剪辑者可以用下列命令逐字节复现正片。工程包仅附最终采用的片尾，未附旧版成片。脚本会先核验两份输入的 SHA-256，并拒绝覆盖已有文件。

```sh
python tools/conform.py --base Rean17.mp4 --ending edit/Rean_Finale_Retimed_HD.mp4 --output Rean18.mp4
```

## 继续剪辑

完整工程包包含角色底图、蒙版、角色卡、对白干声、拟音素材、片尾中间成片和两种尺寸的封面。要修改单个镜头，请先查看 Shots.csv。下载仓库代码可直接阅读剪辑表和脚本，重渲染需使用完整工程包及对应片源。

1. 解压 Rean18_Edit.zip。进入 edit 目录。建议使用 64 位 Python 3.12、带 libass 和 libx264 的 FFmpeg。安装 Noto Sans CJK SC 或将 NotoSansCJK-Bold.ttc 放在 fonts 下。
2. 用 `python -m pip install -r requirements.txt` 安装依赖。Media.csv 列出了基础工程的 42 段视频及 1 份歌曲文件。只使用自备且有权使用的文件。运行下列命令时，替换尖括号内的路径。bind.py 会按文件名与字节数匹配片源。
3. 使用 `python rebuild.py` 重渲染。输出文件为 Rean18-rebuild.mp4。重渲染会重新编码，结果与发布母版的文件校验值会不同。

```sh
cd edit
python -m pip install -r requirements.txt
python bind.py "<原视频所在目录>" "<原曲文件路径>"
python rebuild.py
```

| 位置 | 用途 |
| --- | --- |
| cut.py、act.py、fight4.py | 主时间轴、剧情与战斗段 |
| castplate.py、cards/、tmp/masks/ | 角色卡合成、原始底图与修过的蒙版。tmp/masks 和 tmp/dialog 是工程素材，请保留 |
| Stills/01.png 至 Stills/11.png | 11 位角色的介绍定格 |
| finale.py、render.py | 从已确认的片尾中间成片读取 12 个角色和 5 个时期的画面。镜头起点以片尾局部帧标记 |
| Stills/12.png、title.py | 片尾定格源，和 16:9 的 PNG 封面相同 |
| spoken.py、sub.ass、Rean18.srt | 日语对白排布和中文字幕。成片已有硬字幕 |
| Dialogue.flac、voice/、sound/、tmp/dialog/ | 对齐正片的干声和原声片段 |
| sound4.py、mix4.py、sync14.py | 拟音、混音和原曲同步 |
| QA/ref_cues.csv | 参考 MV 的原始节点，包含没有沿用的镜头 |

最后五个时期的原始选段及裁切见 Finale.csv。界轨镜头的原始文件名没有可靠记录，保留工程编号 n19。闪Ⅲ面部跟踪增强已合成在片尾中间成片中。请直接使用该文件，单靠游戏原帧放大无法得到同样的细节。片尾中间成片的声音只用于预览，正片使用全片混音。
