# 我用 AI 做视频的工作流

**[打开工作流，直接复制给 AI](工作流.md)**　　[下载完整素材和 Skill](https://github.com/Lovlace777/video-director-cn/archive/refs/heads/main.zip)

从选题、写稿、配音到做画面、剪辑、审片和复盘，这些步骤都可以复用。做出来好不好看，还得自己挑。工作流里附了六个具体的改片例子，帮你把“看着别扭”说得更准确。

## 最简单的用法

把[这段工作流](工作流.md)和允许使用的项目材料一起发给 AI，告诉它给谁看、在哪儿放、预计时长，再补一句你喜欢的风格。先看一小段，决定哪些地方值得继续做。普通对话工具能写脚本和分镜，出片还需要剪辑工具或有执行能力的智能体。

## 在智能体里使用

解压后把整个 [video-director-cn 文件夹](skills/video-director-cn) 放进支持 SKILL.md 的工具的技能目录。Codex 用户可以放到个人目录下的 `.agents/skills/`，然后开启新会话。可以直接这样说。

```text
$video-director-cn 我准备做一个一分钟的项目介绍。请先根据这份材料提取有出处的事实，给我两个完全不同的开场，再把其中一个拆成 15 秒可试拍的分镜。资料里没有的内容标为待核实。
```

## 可选示例，剪出 15 秒图书漂流分镜

![三镜审片图](example/preview.jpg)

[竖屏示例](example/demo.mp4)　[分镜表](example/shots.csv)

以下是脚本的运行示例，可以直接换成自己的素材。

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
