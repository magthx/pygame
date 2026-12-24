<div align="center">
  <h1>Pygame Arcade</h1>
  <p>用 Python 和 Pygame 制作的两款本地双人游戏。</p>
  <p>
    <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue">
    <img alt="Python 3.10-3.13" src="https://img.shields.io/badge/python-3.10--3.13-3776AB?logo=python&logoColor=white">
    <img alt="pygame 2.6+" src="https://img.shields.io/badge/pygame-2.6%2B-2EA043">
    <img alt="2 local players" src="https://img.shields.io/badge/players-2%20local-orange">
  </p>
  <p><a href="README.md">English</a> · <a href="README.es.md">Español</a> · <b>简体中文</b></p>
  <img src="docs/bomber-title.png" alt="Mini Bomber Friends" width="760">
</div>

## 游戏

| 游戏 | 简介 | 目录 |
|---|---|---|
| **Mini Bomber Friends** | 炸弹人风格对战：一张地图、炸弹、道具、中立敌人、6 个角色，支持可选的语音控制。 | [`bomber_friends/`](bomber_friends/) |
| **经典小游戏** | 最初的原型：两名玩家在可穿越边缘的画面中移动，两人相碰时本局结束。 | 仓库根目录 |

<div align="center">
  <img src="docs/bomber-match.png" alt="Mini Bomber Friends" width="760">
</div>

## Mini Bomber Friends 特色

- 同一键盘上的**本地双人对战**
- 玩家 1 可用**语音控制**，离线识别（西班牙语指令）
- **道具：**更多炸弹、更大爆炸范围、更快速度
- **音效**和背景音乐
- 窗口可调整大小，支持全屏

游戏内文字为西班牙语。规则与语音指令见[游戏指南](bomber_friends/README.md)（西班牙语）。

## 安装

需要 Python 3.10 至 3.13（pygame 2.6 没有适用于 3.14 的安装包）。

```bash
git clone https://github.com/magthx/pygame.git
cd pygame
python -m venv .venv
# Windows:       .venv\Scripts\activate
# macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## 运行

```bash
# Mini Bomber Friends
python bomber_friends/main.py

# 经典小游戏
python main.py
```

语音控制是可选功能。如需启用，请另外安装语音库；首次运行会下载语音模型（约 38 MB）。

```bash
pip install -r bomber_friends/requirements.txt
```

## 操作

### Mini Bomber Friends

| 动作 | 玩家 1 | 玩家 2 |
|---|---|---|
| 移动 | `W` `A` `S` `D` | `↑` `←` `↓` `→` |
| 放置炸弹 | `空格` | `Enter` |

`Esc` 暂停 · `R` 重新开始 · `C` 选择角色 · `F11` 全屏

### 经典小游戏

玩家 1 用 `W` `A` `S` `D` 移动，玩家 2 用方向键，`Esc` 暂停，菜单用鼠标操作。

## 项目结构

```
.
├── main.py, game.py, player.py, menu.py, settings.py   # 经典小游戏
├── assets/            # 精灵图
├── bomber_friends/    # Mini Bomber Friends
└── docs/              # 截图
```

## 许可证

代码采用 [MIT 许可证](LICENSE)。图片和音频不在该许可范围内，版权归原作者所有。字体：Press Start 2P 和 VT323（[SIL OFL](bomber_friends/assets/fonts/)）。音乐：来自 [OpenGameArt](https://opengameart.org) 的 CC0 曲目。
