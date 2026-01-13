# LingZero

[![](https://img.shields.io/github/release/eee555/LingZero.svg)](https://github.com/eee555/LingZero/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://opensource.org/licenses/MIT)
![UI](https://img.shields.io/badge/UI-PySide6-lightgrey.svg)
[![pytesseract](https://img.shields.io/badge/Powered_by-pytesseract-brightgreen)](https://github.com/madmaze/pytesseract)
[![ECDICT](https://img.shields.io/badge/Powered_by-ECDICT-brightgreen)](https://github.com/skywind3000/ECDICT)
[![Argos_Translate](https://img.shields.io/badge/Powered_by-Argos_Translate-brightgreen)](https://github.com/argosopentech/argos-translate)
[![](https://img.shields.io/github/downloads/eee555/LingZero/total.svg)](https://github.com/eee555/LingZero/releases)



# 588585测试版，改自LingZero 1.6
# 这个版本ai写的，我暂时也不知道跑出来了啥，冗余代码太多太乱，简直就是屎山。已知内存管理可能有问题，仅用于个人测试，内存占用似乎不超过1g。
# 但是能跑！还挺好用。



由于市面上的翻译软件体验不佳，作者开发了这款自用的翻译软件——LingZero！

卡片式悬浮窗设计，无边框、无干扰。截屏翻译+离线翻译+复制翻译，无需注册登录、无需充会员。左键点击即可对比原文和译文，右键复制文本。0切屏、0等待，保护心流状态，完全为英文文献阅读而设计！

## ✨ 核心功能

- 🚀 **开箱即用**：自动创建默认配置，无需复杂环境配置。
- 🛸 **卡片式悬浮窗**：
  - 左键拖动，点击外部关闭。
  - 左键点击内容切换原文/译文。
  - 右键点击切换为“文本选择”模式，方便复制部分内容。
- 📸 **截屏翻译**：
  - 基于 [pytesseract](https://github.com/madmaze/pytesseract) 的本地 OCR。
  - 支持多屏幕截取。
- 📋 **复制翻译**：后台监听剪贴板，复制即翻译。
- 💎 **词典翻译**：
  - 查询单个单词或短语时，自动调用本地词典 (基于 [ECDICT](https://github.com/skywind3000/ECDICT)，69w+ 词条)。
- 🧠 **离线翻译**：
  - 集成深度学习翻译引擎 [Argos Translate](https://github.com/argosopentech/argos-translate)，无需联网即可翻译长难句。
- 🐧 **腾讯翻译** (可选)：
  - 支持调用腾讯翻译 API（每月免费额度足够个人使用），提供更精准的在线翻译。
- 🤖 **DeepSeek API** (可选)：
  - 支持接入 DeepSeek API，可自定义 Prompt，体验大模型翻译的魅力。
- 💨 **中改英**：
  - 选中可编辑的中文文本，快捷键一键替换为英文（需联网），适合写代码命名或搜索。
- 🔍 **调试模式**：控制台输出详细翻译日志。

## 💯 翻译质量对比

以 `Attention Is All You Need` 论文前言为例：

> The dominant sequence transduction models are based on complex recurrent or convolutional neural networks that include an encoder and a decoder. The best performing models also connect the encoder and decoder through an attention mechanism. We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely.

- **LingZero (离线)**: 主导序列转录模型基于复杂的反复或演化神经网络,其中包括一个编码器和一个解码器. 性能最好的模型也通过注意机制连接编码器和解码器. ...
- **LingZero (腾讯API)**: 主要的序列转换模型基于复杂的循环或卷积神经网络，其中包括编码器和解码器。性能最好的模型还通过注意力机制连接编码器和解码器。...
- **DeepL**: 主导的序列转换模型基于复杂的循环或卷积神经网络，这些网络包含编码器和解码器。...
- **DeepSeek-R1**: 主流的序列转导模型基于复杂的循环或卷积神经网络，这些网络通常包含编码器和解码器结构。...

*(注：离线翻译虽然不如在线大模型通顺，但胜在隐私安全且完全无需网络，足以辅助阅读理解。)*

## 📈 效果展示

- **截屏翻译大段段落**
  ![截屏翻译](./pic/2.png)

- **词典翻译** (详细解释单词含义)
  ![词典翻译](./pic/3.png)

## 👣 使用方法

### 1. 普通用户 (下载即用)
1. 从 [Releases](https://github.com/eee555/LingZero/releases) 下载最新版本的压缩包。
2. 解压到任意目录。
3. 运行 `translation.exe`。
4. (可选) 修改 `config.ini` 自定义快捷键。
5. (可选) 修改 `secret.ini` 配置腾讯翻译或 DeepSeek API Key。

### 2. 开发者 (源码运行)
**环境要求**: Python 3.12+, Windows

1. **克隆项目**:
   ```bash
   git clone https://github.com/eee555/LingZero.git
   cd LingZero
   ```

2. **创建并激活虚拟环境**:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate
   ```

3. **安装依赖**:
   ```bash
   pip install -r requirements.txt
   ```
   *(注: 确保安装了 pytesseract, PySide6, argostranslate 等核心库)*

4. **配置 OCR (Tesseract)**:
   - **开发模式**: 默认检测 `.github` 文件夹存在时，读取 `D:/Tesseract-OCR/tesseract.exe`。请确保安装了 Tesseract 并配置路径，或修改 `src/config/settings.py`。
   - **生产模式**: 读取 `./assets/tesseract/tesseract.exe`。

5. **运行**:
   ```bash
   python main.py
   ```

## 🏗️ 项目结构

本项目采用 Node.js 风格的目录结构，清晰模块化：

```
LingZero/
├── assets/             # 静态资源 (图标, 模型, OCR数据等)
├── src/                # 源代码目录
│   ├── config/         # 配置文件读写 (settings.py)
│   ├── services/       # 核心业务逻辑 (翻译, OCR, 数据清洗)
│   ├── ui/             # UI 组件 (托盘, 截图, 翻译窗口)
│   └── utils/          # 通用工具 (钩子, 剪贴板)
├── main.py             # 程序入口
├── config.ini          # 用户配置文件 (自动生成)
├── secret.ini          # 密钥配置文件 (自动生成)
└── README.md           # 说明文档
```

## ⚙️ 配置文件说明

- **config.ini**:
  - `capture_triggered_hotkey`: 截屏翻译快捷键
  - `copy_triggered_hotkey`: 复制翻译快捷键
  - `translation_font_size`: 字体大小
  - `deepseek_trans_prompt_en_to_zh`: DeepSeek 翻译提示词
  - ...以及更多 UI 和行为配置

- **secret.ini**:
  - `tencent_secret_id` / `tencent_secret_key`: 腾讯翻译 API 密钥
  - `deepseek_api_key`: DeepSeek API 密钥

## 📦 编译打包

使用 PyInstaller 进行打包：

```bash
# 激活虚拟环境后
cd LingZero
cd "c:\Users\jim\git\LingZero"; python -m PyInstaller -w main.py -i "./assets/a.ico" --add-data "./config.ini;." --onedir --noconfirm --name translation
```

**打包后手动操作**:
1. 将 Tesseract OCR 完整文件夹放入 `dist/translation/assets/tesseract/`。
2. 下载 Argos Translate 模型 (`.argosmodel`) 放入 `dist/translation/assets/`。
3. 将 `ecdict.json` 放入 `dist/translation/` 根目录。
4. 确保 `assets/a.ico` 存在于 `dist/translation/assets/`。

## 🛠️ 主要依赖

- **GUI**: PySide6
- **OCR**: pytesseract
- **Input**: pynput, keyboard
- **Translate**: argostranslate (离线), requests (在线)
- **Utils**: pyperclip, Pillow

---

欢迎 Star ⭐ 和 Fork 🍴，如有问题请提 Issue！
