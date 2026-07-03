# 🍎 苹果接接乐 (Apple Catch)

一款简单有趣的接苹果小游戏，控制篮子接住从树上掉落的苹果！

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)

## 🎮 游戏特色

- **简单上手**：简单的操作，老少皆宜
- **丰富音效**：11种音效 + 背景音乐
- **精美画面**：可爱的背景图和精灵
- **计分系统**：挑战高分

## 🎯 操作方式

- **方向键/鼠标**：移动篮子
- **接住苹果**：得分
- **躲避坏东西**：扣分或减命

## 🛠️ 运行方式

```bash
# 需要 Python 3.10+ 和 Pygame
pip install pygame
python apple_catch.py
```

## 📁 项目结构

```
apple-catch/
├── apple_catch.py    # 主游戏文件
├── bgm.wav           # 背景音乐
├── grass_bg.png      # 草地背景
├── tree_bg.png       # 树木背景
├── sfx_*.wav         # 各种音效（11个）
└── sprite_*.png      # 精灵图
```

## 🎵 音效列表

| 文件名 | 说明 |
|--------|------|
| sfx_catch.wav | 接住苹果 |
| sfx_gold.wav | 金色苹果 |
| sfx_diamond.wav | 钻石 |
| sfx_boom.wav | 爆炸 |
| sfx_bad.wav | 坏东西 |
| sfx_damage.wav | 受伤 |
| sfx_buy.wav | 购买 |
| sfx_frozen.wav | 冰冻 |
| sfx_lvup.wav | 升级 |
| sfx_shoot.wav | 射击 |

## 📝 许可证

MIT License

---

**作者**: 开开大人  
**开发工具**: Python + Pygame
