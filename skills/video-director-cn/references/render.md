# 本地粗剪

需要 Python 3.9 或以上。只导 SRT 时仅用标准库。可选渲染需要命令行 FFmpeg，或 Python 包 imageio-ffmpeg。烧录中文字幕还需要 libass 和中文字体。Windows 默认用微软雅黑，其他系统建议安装 Noto Sans CJK SC。

表头依次为 `start,end,caption,shot,asset,source`。用 UTF-8 CSV，每行对应一镜或一个连续片段。时间为相对片头的秒数，四舍五入到 30 fps 整帧。首镜从零起，相邻时间首尾相接。需要留白时加一行空字幕。每行写一个动作和来源，字幕只填单行纯文本。含英文逗号的值用双引号包住。路径相对 CSV 目录，只允许该目录内的文件。

```csv
start,end,caption,shot,asset,source
0,4,这本书，你读完了吗？,俯拍桌上的书,01.png,虚构分镜示意
4,10,把它递给下一位读者。,近景交接,02.png,虚构分镜示意
10,15,这周读书会，带一本来吧。,越肩翻书,03.png,虚构分镜示意
```

在 Skill 目录执行，按需改成自己的文件路径。输出目录必须是新目录。失败后也需更换目录名。

```bash
python scripts/cut.py shots.csv subtitles-v1
python scripts/cut.py shots.csv draft-v1 --render --vertical --burn --mix mix.wav
```

默认 1920×1080，竖版为 1080×1920。静态图片用 JPEG、PNG 或 WebP。视频支持 MP4、MOV、M4V、WebM，从片头取，超长截断，不足则定格尾帧。构图等比缩放，空白处填黑。先自行裁好素材。原片音轨会丢弃，混音文件须是与时间轴等长的 PCM WAV，允许一帧误差。省略 --mix 时输出无声，省略 --burn 时只给外挂字幕。脚本不调用生成式服务，不做语音识别或自动对齐。

检查 film.srt、film.mp4 以及每镜取一帧的 review 图片。每张拼图至多 80 镜。渲染失败时检查终端消息和字体。先对短样确认画面、音量与字幕，再做全片。