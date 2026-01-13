# -*- coding: utf-8 -*-
# 中英互译对话框
from PySide6.QtCore import QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, 
                               QLabel, QPushButton, QTextEdit)

from src.config import config


class TranslateDialog(QDialog):
    """中英互译对话框（Argos离线翻译）"""
    
    def __init__(self, translator, parent=None):
        super().__init__(parent)
        self.setWindowTitle("中英互译（Argos离线）")
        self.setMinimumSize(450, 300)
        self.translator = translator
        
        # 初始化防抖定时器
        self.debounce_timer = QTimer(self)
        self.debounce_timer.setSingleShot(True)
        self.debounce_timer.setInterval(1000)  # 1秒延迟
        self.debounce_timer.timeout.connect(self._perform_translate)
        
        self._init_ui()

    def _init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)

        font_size = 16
        try:
            font_size = config.getint('DEFAULT', 'translation_font_size', fallback=16)
        except Exception:
            font_size = 16
        font = QFont()
        font.setPixelSize(max(8, int(font_size)))
        
        # 输入区域
        layout.addWidget(QLabel("输入文本:"))
        self.input_edit = QTextEdit()
        self.input_edit.setFont(font)
        self.input_edit.setMaximumHeight(100)
        self.input_edit.setPlaceholderText("输入中文或英文，自动检测翻译方向...")
        self.input_edit.textChanged.connect(self._on_text_changed)
        layout.addWidget(self.input_edit)
        
        # 翻译方向标签
        self.direction_label = QLabel("翻译方向: -")
        layout.addWidget(self.direction_label)
        
        # 翻译结果区域
        layout.addWidget(QLabel("翻译结果:"))
        self.result_text = QTextEdit()
        self.result_text.setFont(font)
        self.result_text.setReadOnly(True)
        layout.addWidget(self.result_text)
        
        # 关闭按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.close)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

    def _on_text_changed(self):
        """输入文本改变时触发防抖"""
        text = self.input_edit.toPlainText().strip()
        if not text:
            self.debounce_timer.stop()
            self.result_text.clear()
            self.direction_label.setText("翻译方向: -")
            return
            
        # 只要有输入变化，就重置定时器，延迟 1秒 后执行
        self.debounce_timer.start()

    def _perform_translate(self):
        """执行翻译（定时器触发）"""
        text = self.input_edit.toPlainText().strip()
        if not text:
            return
        
        # 判断翻译方向：中文字符占比>50%则中→英，否则英→中
        chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
        is_chinese = chinese_chars / len(text) > 0.5
        target = "en" if is_chinese else "zh"
        direction = "中文 → 英文" if is_chinese else "英文 → 中文"
        self.direction_label.setText(f"翻译方向: {direction}")
        
        # 执行翻译
        result = self.translator.translate(text, target=target)
        self.result_text.setPlainText(result)
