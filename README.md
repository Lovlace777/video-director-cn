# 中文视频导演 · Video Director CN

从一页材料开始，完成脚本、分镜、旁白、画面、字幕、审片和复盘。适合校园活动、课程作业和项目介绍。附一个能在本地复现的 15 秒练习。

![图书漂流示例的三镜审片图](example/preview.jpg)

[下载全套 ZIP](https://github.com/Lovlace777/video-director-cn/archive/refs/heads/main.zip)　[看 15 秒竖版示例](example/demo.mp4)　[打开分镜表](example/shots.csv)

## 直接复制给 AI

> 请当我的视频导演。我要给第一次参加读书会的同学拍一支 15 秒竖屏邀请短片。手里只有一本红书、一枚黄色书签和两位愿意出镜的同学。先挑一个观众看完能复述的动作。给我三个镜头，每镜写时间、景别、动作、旁白、字幕和素材来源。检查总时长，列出发布前还要核实的内容。不要替我编活动日期或人数。

把题材、观众和可用素材改成你自己的。参考[国内工具与镜头提示](skills/video-director-cn/references/production.md)，用手机录音，在剪映中按声音切镜。也可以选用语音合成或图生视频。需要联网的服务自行确认费用和素材使用范围。

## 使用 Skill

解压后把整个 [video-director-cn 文件夹](skills/video-director-cn) 放进支持 SKILL.md 的工具的技能目录。Codex 用户可以放到个人目录下的 `.agents/skills/`，然后开启新会话。可以直接这样说。

```text
$video-director-cn 我准备做一个一分钟的项目介绍。请先根据这份材料提取有出处的事实，给我两个完全不同的开场，再把其中一个拆成 15 秒可试拍的分镜。资料里没有的内容标为待核实。
```

## 在本地剪出样片

下载并解压仓库，在仓库根目录执行。需要 Python 3.9+。只生成字幕时无需安装额外依赖。

```bash
python skills/video-director-cn/scripts/cut.py example/shots.csv captions-v1
```

要生成 MP4，需要 FFmpeg，或者先执行 `python -m pip install imageio-ffmpeg`。烧录字幕还需要中文字体及 libass。已提供完整示例图片和混音文件。

```bash
python skills/video-director-cn/scripts/cut.py example/shots.csv sample-v1 --render --vertical --burn --mix example/mix.wav
```

查看 sample-v1 里的 film.mp4、film.srt 和 review-01.jpg。每次用新的输出目录。例子是静态分镜配乐短片，示例书籍和人物为 AI 生成，邀约是虚构的。换自己的内容时先读[素材和时长要求](skills/video-director-cn/references/render.md)。脚本会静音源视频，只使用你提供的混音。合成脚本在本机运行，不需要 API 密钥。

[完整工作流](skills/video-director-cn/SKILL.md)包括人员分工、材料核实与返工检查。可单独调用其中任何一步。

[Codex 技能说明](https://developers.openai.com/codex/skills/)　[剪映](https://www.jianying.com/web/professional)　[即梦](https://jimeng.jianying.com/tutorials/drama-studio/canvas)　[百炼配音](https://help.aliyun.com/zh/model-studio/tts-model/)　[豆包](https://www.doubao.com/)
