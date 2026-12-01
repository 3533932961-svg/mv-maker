# MV Maker

MV Maker 是一个 Codex 技能，可以在本地将视频或音频转成 MP3，也可以根据歌曲和带时间轴的歌词制作叙事 MV。

## 安装

将仓库克隆到个人 Codex 技能目录。若自定义了 `CODEX_HOME`，命令会使用该目录。

```sh
git clone https://github.com/3533932961-svg/mv-maker.git "${CODEX_HOME:-$HOME/.codex}/skills/mv-maker"
```

也可以用 GitHub 的 **Code → Download ZIP**，解压后把整个技能目录放到个人 Codex 的 `skills` 目录中并命名为 `mv-maker`。安装后，在 Codex 中使用 `$mv-maker`。

## 用法

- **转 MP3**。对 Codex 说「用 `$mv-maker` 把这个本地视频转成 MP3」。可选音轨，导出后会检查文件能否解码。
- **制作 MV**。对 Codex 说「用 `$mv-maker` 根据这首歌和 LRC 做听感笔记，再和我选画风」。可从音乐分析、视觉开发、分段审片或修改某个时间点开始。
- **命令行转 MP3**。运行 `python3 scripts/to_mp3.py "输入.mp4" "输出.mp3"`。参见[转换说明](references/mp3.md)。

本地转码需要 Python 3、FFmpeg 和 FFprobe。其他制作环节按项目选择工具。完整工作流程见 [SKILL.md](SKILL.md)。

[MIT License](LICENSE)
