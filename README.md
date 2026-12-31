# 大黄乐园（AlphaPi One S 掌上三合一）

给 **AlphaPi One S**（ESP32-S2R2 / 160×128 ST7789 / A·B·C·D 四键 / MicroPython）写的三合一掌上小游戏机：
语文拼音越野答题、乘法口诀空战、英语单词喂猫，全部离线运行，进度存在板子本地。

> 本仓库是**通用版（public）**源码：无调试菜单、无定制开机图/头像。
> 许可：**PolyForm Noncommercial 1.0.0** —— 个人学习、实验、爱好项目等非商业用途可自由使用和修改；**禁止商业用途、售卖或盈利**，详见 [LICENSE](LICENSE)。

> **直接下载安装包**：到 [Releases](https://github.com/DavidXu007/alphapi-dahuang-park/releases/latest) 下载 `alphapi-dahuang-park-firmware-v2.1.9.zip`（板端程序包 + 一键安装脚本）。

---

## 由来

这是给家里二年级孩子做的掌上学习机，也是我第一次在 AlphaPi 板子上做开发。

三个游戏都从他的兴趣出发：语文拼音做成「越野学堂」，因为他喜欢越野车和穿越场景，答对赚金币就能买车、买改装件、跑更远；乘法口诀做成「空战数学」，因为他觉得战斗机很帅，答对开火、答错挨打；英语单词做成「喂大黄」—— 家附近有只叫大黄的流浪猫，我们一直在喂，就把这份感情放了进去：背对单词得星、攒小鱼干喂猫，把奶猫一路养成大橘。

<p align="center">
  <img src="docs/images/dahuang.jpg" width="460" alt="大黄 · 四宫格实拍">
  <br><sub>大黄本猫 · 家附近的流浪猫，我们一直在喂</sub>
</p>

冬天到了，希望在外边生活的猫猫狗狗们都能吃饱睡暖、平安过冬。

---

## 界面预览

> 全部截图由 `firmware/tools/preview.py` 在 PC 上运行真实游戏绘制代码导出（160×128 放大 2 倍），不是手绘示意图。

| 主菜单 | 越野学堂（语文） | 空战数学 |
|---|---|---|
| ![主菜单](docs/images/menu.png) | ![越野学堂](docs/images/quest.png) | ![空战数学](docs/images/air.png) |

| 喂大黄 · 猫窝 | 喂大黄 · 答题 | 喂大黄 · 关卡地图 |
|---|---|---|
| ![猫窝](docs/images/feed_home.png) | ![答题](docs/images/feed_quiz.png) | ![关卡地图](docs/images/feed_map.png) |

| 喂大黄 · 图鉴 | 越野学堂 · 车库 | 空战数学 · 机库 |
|---|---|---|
| ![图鉴](docs/images/feed_dex.png) | ![车库](docs/images/quest_garage.png) | ![机库](docs/images/air_hangar.png) |

---

## 三个游戏

| 游戏 | 内容 | 玩法 |
|---|---|---|
| **越野学堂**（语文 / 拼音） | 小学低年级拼音、生字、组词 | 答题赚金币 → 升级 / 买新车 / 买改装件 → 跑更远；包含数学、英语题型 |
| **空战数学**（乘法口诀） | 乘法口算 | 答对开火、答错挨打；3 连击/2 连击大招、护甲、三种飞机与机库改装 |
| **喂大黄**（英语单词） | 120 个主题单词（6 主题 × 20 词，12 关） | 猫窝养成 + 12 关闯关：答题得星 → 熟练星进化猫形态（奶猫→小橘→大橘→王者）→ 护盾/复活；小鱼干喂猫换猫心；图鉴收集；单词发音 |

操作统一为 **A / B 选择或翻页，C 确认 / 开火 / 喂食，D 返回**；各游戏内界面底部都有按键提示。
详细数值与机制见 [docs/玩法设计.md](docs/玩法设计.md)。

---

## 工作原理与目录结构

```
alphapi-dahuang-park/
├── firmware/                     # 板端 MicroPython 源码
│   ├── apps/
│   │   ├── home/main.py          #   主菜单（选游戏）
│   │   ├── home/boot_main.py     #   开机入口：铺开机图 → 预热主菜单（上板为 /main.py）
│   │   ├── quest/main.py         #   越野学堂
│   │   ├── air/main.py           #   空战数学
│   │   ├── feed/main.py          #   喂大黄
│   │   ├── quest_data.py / feed_data.py   # 题目 / 词表 / UI 文案数据（由 tools 生成）
│   │   ├── _brand.py             #   品牌、版本、EDITION / DEBUG 开关
│   │   ├── _board.py             #   板级公共层：ST7789 屏幕、按键、颜色、WiFi
│   │   ├── _ui.py                #   通用绘制组件（渐变、卡片、文字等）
│   │   ├── _zh.py / _zhstr.py    #   GB2312 点阵渲染（板载 /HZK16）
│   │   ├── _font*.py / _fp*.py   #   ASCII / 数字点阵字体
│   │   └── _cat.py / _cat_art.py #   猫咪位图素材加载
│   ├── assets/
│   │   ├── boot_splash_public.bin#   通用版开机图（160×128 RGB565，40KB）
│   │   ├── fonts/HZK16           #   16×16 中文字库
│   │   ├── cat/                  #   猫咪贴图源 PNG
│   │   └── feed_voice/           #   120 个单词发音 WAV（24kHz / 8bit / 单声道）
│   ├── build/
│   │   ├── cat/                  #   home/quest/air 用的 RGB565 位图 bin
│   │   └── cat2/                 #   feed 用的 RGB565 位图 bin（含猫 4 形态、道具）
│   └── tools/
│       ├── preview.py            #   PC 端预览：桩掉硬件模块，跑真实游戏代码导出 PNG
│       ├── make_quest_data.py    #   生成 quest_data.py
│       ├── make_feed_data.py     #   生成 feed_data.py
│       ├── make_splash.py        #   重新生成通用版开机图 bin
│       ├── install.py            #   USB 一键安装（mpremote，逐文件 CRC32 校验）
│       ├── install_manifest.json #   安装清单：板上路径 ↔ 仓库内文件
│       └── _syntax_all.py        #   四个游戏入口语法自检
├── docs/
│   ├── 玩法设计.md               #   三游戏数值与喂大黄机制
│   └── images/                   #   preview.py 导出的界面截图
├── README.md  LICENSE  .gitignore  .gitattributes
```

数据流：`boot_main.py` 铺开机图并预热 → 进 `home` 主菜单 → 按 C 进入三个游戏之一。
每个游戏独立读写自己的存档文件（`/quest_save.txt`、`/air_save.txt`、`/feed_save.txt`、`/feed_words.bin`、`/feed_levels.bin`），互不影响。

---

## 本地预览（不需要板子）

依赖 Python 3.8+ 和 Pillow，在仓库根目录执行：

```bash
pip install pillow

python firmware/tools/_syntax_all.py          # 四个游戏入口语法自检

# 渲染各游戏代表性界面到 preview_out/
python firmware/tools/preview.py firmware/apps/home/main.py  --out preview_out --scale 2
python firmware/tools/preview.py firmware/apps/quest/main.py --out preview_out --scale 2
python firmware/tools/preview.py firmware/apps/air/main.py   --out preview_out --scale 2
python firmware/tools/preview.py firmware/apps/feed/main.py  --out preview_out --scale 2
```

`preview.py` 注入与 MicroPython 行为一致的 framebuf 模拟层，并用桩模块顶掉 `machine / st7789 / hal` 等硬件模块，让游戏的绘制代码原封不动跑在 PC 上。

重新生成数据 / 开机图：

```bash
python firmware/tools/make_quest_data.py      # 需要 firmware/assets/fonts/HZK16
python firmware/tools/make_feed_data.py
python firmware/tools/make_splash.py          # 重新生成 firmware/assets/boot_splash_public.bin
```

---

## 装到板子

板子需已刷好 MicroPython 1.19.1。**一键安装（推荐）**：`firmware/` 自带 `install.py` 与 `install_manifest.json`，会把源码、位图、开机图、中文字库 `/HZK16` 和 120 个单词发音（`assets/feed_voice/*.wav` 在板上改名为 `/w/NNN.dat`）一次装好，逐文件校验长度 + CRC32：

```bash
pip install mpremote pyserial
cd firmware
python install.py COM3            # 串口号按实际改（Linux 如 /dev/ttyACM0）；也可用 MP_PORT 环境变量
python install.py COM3 --fresh    # 顺便清空三个游戏的存档
python install.py --dry-run       # 只列清单，不连板子
```

也可以手动用 [mpremote](https://docs.micropython.org/en/latest/reference/mpremote.html) 安装（等价于 `install.py` 做的事，在仓库根目录执行，串口号按实际改）：

```bash
# 1) 开机入口与公共库
mpremote connect COMx fs mkdir :/lib
mpremote connect COMx fs cp firmware/apps/_board.py firmware/apps/_font6x12.py firmware/apps/_zh.py firmware/apps/_zhstr.py :/lib/
mpremote connect COMx fs cp firmware/apps/_brand.py firmware/apps/_ui.py firmware/apps/_font7.py firmware/apps/_font10.py firmware/apps/_font12.py firmware/apps/_fontbig.py firmware/apps/_fp10.py firmware/apps/_fp12.py firmware/apps/_cat_art.py firmware/apps/quest_data.py firmware/apps/feed_data.py :/apps/
mpremote connect COMx fs cp firmware/apps/home/boot_main.py :/main.py

# 2) 三个游戏
mpremote connect COMx fs cp firmware/apps/home/main.py :/apps/home.py
mpremote connect COMx fs cp firmware/apps/quest/main.py :/apps/quest.py
mpremote connect COMx fs cp firmware/apps/air/main.py :/apps/air.py
mpremote connect COMx fs cp firmware/apps/feed/main.py :/apps/feed.py

# 3) 位图素材、开机图
mpremote connect COMx fs cp firmware/build/cat2/cat_1.bin firmware/build/cat2/cat_2.bin firmware/build/cat2/cat_3.bin firmware/build/cat2/cat_4.bin firmware/build/cat2/cat_head.bin firmware/build/cat2/cat_head64.bin firmware/build/cat2/prop_fish.bin firmware/build/cat2/prop_bowl.bin firmware/build/cat2/prop_poop.bin :/
mpremote connect COMx fs cp firmware/assets/boot_splash_public.bin :/boot_splash.bin

# 4) 单词发音：wav 在板上就叫 .dat（/w/000.dat … /w/119.dat），无需转码
mpremote connect COMx fs mkdir :/w
# 逐个把 firmware/assets/feed_voice/NNN.wav 传到板上 /w/NNN.dat（一键安装脚本已自动处理）

mpremote connect COMx reset
```

说明：
- `feed/main.py` 复制为 `/apps/feed.py` 即可运行（解释执行）；追求启动速度可自行用 `mpy-cross`（与板上 MicroPython 版本匹配，v6）编译成 `/apps/feed.mpy`。
- 喂大黄单词发音在板子上读取 `/w/000.dat … /w/119.dat`：内容就是 `assets/feed_voice/*.wav`（24kHz / 8bit / 单声道 WAV），在板上改后缀名为 `.dat` 即可，无需转码。
- 想改开机图：编辑 `make_splash.py` 里的绘制内容后运行即可重新生成 `boot_splash_public.bin`；也可以替换成自己的 160×128 RGB565 图。
- 串口被 Thonny 等工具占用时会报 `failed to access COMx`，先关掉其它串口程序。

---

## 许可与致谢

- 代码、素材、文档版权归作者所有，采用 **[PolyForm Noncommercial 1.0.0](LICENSE)**：可自由用于个人学习、实验、教学、爱好项目等非商业场景，可修改；**不得用于商业用途、销售、付费分发或任何以盈利为目的的二次开发**。商业授权请联系作者。
- 中文字库为通用 16×16 点阵 HZK16；音乐/音效与单词发音为自行生成或公开素材，如涉及第三方版权请以原许可为准。
- 本项目为个人作品，与 AlphaPi 官方无关。
