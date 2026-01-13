# -*- coding: utf-8 -*-
# 配置文件处理模块
import os
import configparser
import pytesseract

current_version = "1.6.1"

DEFAULT_CONFIG = {
    'copy_trans_fixed_width': '300',
    'translation_font_size': '16',
    'hook_restart_interval_seconds': '0',
    'background_style': '"background-color:rgb(255, 255, 255); border-radius: 3px; color: black; font-size: 16px;"',
    'capture_triggered_hotkey': 'ctrl+space,ctrl+b,ctrl+k,alt+shift+m',
    'copy_triggered_hotkey': 'ctrl+shift+d,ctrl+8',
    'copy_into_english_triggered_hotkey': 'alt+c,alt+v',
    'stoptrans_triggered_hotkey': 'ctrl+1,f8',
    'text_selectable_triggered_hotkey': 'a,z,space',
    'translate_dialog_hotkey': 'alt+t',
    'deepseek_trans_prompt_en_to_zh': '请将以下英文文本翻译成中文，保持原意不变，尽量简洁：',
}

DEFAULT_SECRET_CONFIG = {
    'tencent_secret_id': 'A*********************************ZO',
    'tencent_secret_key': '',
    'tencent_region': 'ap-shanghai',
    'deepseek_api_key': '',
}

# 判断是开发环境还是生产环境，配置 Tesseract OCR 路径
if os.path.exists("./.github"):
    pytesseract.pytesseract.tesseract_cmd = r'D:/Tesseract-OCR/tesseract.exe'
    os.environ["TESSDATA_PREFIX"] = r'D:/Tesseract-OCR/tessdata'
else:
    pytesseract.pytesseract.tesseract_cmd = r'./assets/tesseract/tesseract.exe'
    os.environ["TESSDATA_PREFIX"] = r'./assets/tesseract/tessdata'

config = configparser.ConfigParser()

if not os.path.exists('config.ini'):
    # 创建默认配置
    config['DEFAULT'] = DEFAULT_CONFIG.copy()

    # 写入配置文件
    with open('config.ini', 'w', encoding='utf-8') as f:
        config.write(f)
else:
    config.read('config.ini', encoding="utf-8")

secret_config = configparser.ConfigParser()

if not os.path.exists('secret.ini'):
    # 创建默认配置
    secret_config['DEFAULT'] = DEFAULT_SECRET_CONFIG.copy()
    # 写入配置文件
    with open('secret.ini', 'w', encoding='utf-8') as f:
        secret_config.write(f)
else:
    secret_config.read('secret.ini', encoding="utf-8")


def write_default_config(file_path: str = 'config.ini'):
    cfg = configparser.ConfigParser()
    cfg['DEFAULT'] = DEFAULT_CONFIG.copy()
    with open(file_path, 'w', encoding='utf-8') as f:
        cfg.write(f)


def write_default_secret_config(file_path: str = 'secret.ini'):
    cfg = configparser.ConfigParser()
    cfg['DEFAULT'] = DEFAULT_SECRET_CONFIG.copy()
    with open(file_path, 'w', encoding='utf-8') as f:
        cfg.write(f)
