# -*- coding: utf-8 -*-
# 设置对话框
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
                               QLineEdit, QPushButton, QTabWidget, QWidget, 
                               QLabel, QMessageBox, QComboBox, QTextEdit)

from src.config import config, secret_config
from src.config.settings import DEFAULT_CONFIG


class SettingsDialog(QDialog):
    """设置对话框"""
    
    # 预设提示词列表
    PRESET_PROMPTS = [
        ("自定义", ""),
        ("简洁翻译", "请将以下英文文本翻译成中文，保持原意不变，尽量简洁。注意只输出翻译结果。"),
        ("保留专业名词", "请将以下英文文本翻译成中文，保持原意不变，对于专业名词和缩写，保持原有的英文名称。注意只输出翻译结果。"),
        ("意译", "专注于意译翻译，旨在捕捉不仅仅是文字，而是背后的意义和语调。确保在目标语言中传达原文的精髓，确保文化细微差别和隐含意义不会在翻译中丢失。注意只输出翻译结果。"),
        ("关键词记忆", "请将以下英文文本翻译成中文，保持原意不变，尽量简洁，并将英文关键词保留并在括号中显示中文翻译，帮助用户加深对词汇的记忆。注意只输出翻译结果。"),
        ("东北话", "老铁，把下面这段洋文给我整成东北话，意思别整岔劈了，能省字儿就省字儿，听着得劲儿就行！注意只输出翻译结果"),
        ("词汇注释", "你是一个英语阅读助手。假设你的用户雅思成绩为5分。当用户发送文本时，请为文本中你认为用户可能感到困惑的单词和短语提供中文注释。注释应包含单词原文、音标和翻译。使用以下格式：单词 /音标/ 翻译。注意只输出翻译结果。"),
        ("专业翻译", "请将以下英文文本翻译成中文，保持原意不变，尽量专业。注意只输出翻译结果。"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("设置")
        self.setMinimumWidth(500)
        self._init_ui()
        self._load_settings()

    def _init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        tabs = QTabWidget()

        # 快捷键设置标签页
        tabs.addTab(self._create_hotkey_tab(), "快捷键")
        # API设置标签页
        tabs.addTab(self._create_api_tab(), "API")
        # 其他设置标签页
        tabs.addTab(self._create_other_tab(), "其他")

        layout.addWidget(tabs)

        # 按钮
        btn_layout = QHBoxLayout()
        reset_btn = QPushButton("恢复默认")
        reset_btn.clicked.connect(self._restore_defaults)
        btn_layout.addStretch()
        save_btn = QPushButton("保存")
        save_btn.clicked.connect(self._save_settings)
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(reset_btn)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

    def _create_hotkey_tab(self):
        """创建快捷键标签页"""
        tab = QWidget()
        layout = QFormLayout(tab)
        self.capture_hotkey = QLineEdit()
        self.stoptrans_hotkey = QLineEdit()
        self.copy_english_hotkey = QLineEdit()
        self.translate_dialog_hotkey = QLineEdit()
        layout.addRow("截图翻译:", self.capture_hotkey)
        layout.addRow("启/停复制翻译:", self.stoptrans_hotkey)
        layout.addRow("选中转英文:", self.copy_english_hotkey)
        layout.addRow("中英互译窗口:", self.translate_dialog_hotkey)
        return tab

    def _create_api_tab(self):
        """创建API标签页"""
        tab = QWidget()
        layout = QFormLayout(tab)
        
        # 状态显示
        self.status_label = QLabel()
        self.status_label.setWordWrap(True)
        layout.addRow("当前状态:", self.status_label)
        
        # DeepSeek 设置
        layout.addRow(QLabel("─── DeepSeek ───"))
        self.deepseek_key = QLineEdit()
        self.deepseek_key.setEchoMode(QLineEdit.Password)
        self.deepseek_key.textChanged.connect(self._update_status)
        layout.addRow("API Key:", self.deepseek_key)
        tip1 = QLabel("💡 为空则不启用。DeepSeek翻译较慢但可自定义提示词")
        tip1.setStyleSheet("color: gray; font-size: 11px;")
        tip1.setWordWrap(True)
        layout.addRow("", tip1)
        
        # 腾讯翻译设置
        layout.addRow(QLabel("─── 腾讯翻译 ───"))
        self.tencent_id = QLineEdit()
        self.tencent_key = QLineEdit()
        self.tencent_key.setEchoMode(QLineEdit.Password)
        self.tencent_region = QLineEdit()
        self.tencent_id.textChanged.connect(self._update_status)
        self.tencent_key.textChanged.connect(self._update_status)
        layout.addRow("Secret ID:", self.tencent_id)
        layout.addRow("Secret Key:", self.tencent_key)
        layout.addRow("Region:", self.tencent_region)
        tip2 = QLabel("💡 用于「选中转英文」功能，ID和Key均填写才启用")
        tip2.setStyleSheet("color: gray; font-size: 11px;")
        tip2.setWordWrap(True)
        layout.addRow("", tip2)
        
        return tab

    def _create_other_tab(self):
        """创建其他设置标签页"""
        tab = QWidget()
        layout = QFormLayout(tab)
        
        self.window_width = QLineEdit()
        layout.addRow("悬浮窗宽度:", self.window_width)

        self.translation_font_size = QLineEdit()
        layout.addRow("翻译字体大小(px):", self.translation_font_size)

        self.hook_restart_interval_seconds = QLineEdit()
        layout.addRow("热键自动重启间隔(秒)（默认为0，不重启）:", self.hook_restart_interval_seconds)
        
        # 提示词预设下拉框
        self.prompt_preset = QComboBox()
        for name, _ in self.PRESET_PROMPTS:
            self.prompt_preset.addItem(name)
        self.prompt_preset.currentIndexChanged.connect(self._on_preset_changed)
        layout.addRow("提示词预设:", self.prompt_preset)
        
        # 提示词编辑框
        self.deepseek_prompt = QTextEdit()
        self.deepseek_prompt.setMaximumHeight(100)
        layout.addRow("翻译提示词:", self.deepseek_prompt)
        
        return tab

    def _on_preset_changed(self, index):
        """预设提示词选择改变时更新文本框"""
        if index > 0:  # 非"自定义"选项
            self.deepseek_prompt.setPlainText(self.PRESET_PROMPTS[index][1])

    def _update_status(self):
        """更新API状态显示"""
        deepseek_ok = bool(self.deepseek_key.text().strip())
        tencent_ok = bool(self.tencent_id.text().strip() and self.tencent_key.text().strip())
        self.status_label.setText(
            f"DeepSeek: {'✅ 已启用' if deepseek_ok else '❌ 未启用'}\n"
            f"腾讯翻译: {'✅ 已启用' if tencent_ok else '❌ 未启用'}"
        )

    def _load_settings(self):
        """加载当前设置"""
        # 快捷键
        self.capture_hotkey.setText(config.get('DEFAULT', 'capture_triggered_hotkey'))
        self.stoptrans_hotkey.setText(config.get('DEFAULT', 'stoptrans_triggered_hotkey'))
        self.copy_english_hotkey.setText(config.get('DEFAULT', 'copy_into_english_triggered_hotkey'))
        self.translate_dialog_hotkey.setText(config.get('DEFAULT', 'translate_dialog_hotkey', fallback='alt+t'))
        
        # 其他
        self.window_width.setText(config.get('DEFAULT', 'copy_trans_fixed_width'))
        self.translation_font_size.setText(config.get('DEFAULT', 'translation_font_size', fallback='16'))
        self.hook_restart_interval_seconds.setText(config.get('DEFAULT', 'hook_restart_interval_seconds', fallback='0'))
        current_prompt = config.get('DEFAULT', 'deepseek_trans_prompt_en_to_zh').strip('"')
        self.deepseek_prompt.setPlainText(current_prompt)
        for i, (_, prompt) in enumerate(self.PRESET_PROMPTS):
            if prompt == current_prompt:
                self.prompt_preset.setCurrentIndex(i)
                break
        
        # API
        self.deepseek_key.setText(secret_config.get('DEFAULT', 'deepseek_api_key'))
        self.tencent_id.setText(secret_config.get('DEFAULT', 'tencent_secret_id'))
        self.tencent_key.setText(secret_config.get('DEFAULT', 'tencent_secret_key'))
        self.tencent_region.setText(secret_config.get('DEFAULT', 'tencent_region'))
        
        self._update_status()

    def _save_settings(self):
        """保存设置到文件"""
        # 更新 config
        config.set('DEFAULT', 'capture_triggered_hotkey', self.capture_hotkey.text())
        config.set('DEFAULT', 'stoptrans_triggered_hotkey', self.stoptrans_hotkey.text())
        config.set('DEFAULT', 'copy_into_english_triggered_hotkey', self.copy_english_hotkey.text())
        config.set('DEFAULT', 'translate_dialog_hotkey', self.translate_dialog_hotkey.text())
        config.set('DEFAULT', 'copy_trans_fixed_width', self.window_width.text())
        config.set('DEFAULT', 'translation_font_size', self.translation_font_size.text())
        config.set('DEFAULT', 'hook_restart_interval_seconds', self.hook_restart_interval_seconds.text())
        config.set('DEFAULT', 'deepseek_trans_prompt_en_to_zh', f'"{self.deepseek_prompt.toPlainText()}"')
        
        # 更新 secret_config
        secret_config.set('DEFAULT', 'deepseek_api_key', self.deepseek_key.text())
        secret_config.set('DEFAULT', 'tencent_secret_id', self.tencent_id.text())
        secret_config.set('DEFAULT', 'tencent_secret_key', self.tencent_key.text())
        secret_config.set('DEFAULT', 'tencent_region', self.tencent_region.text())
        
        # 写入文件
        with open('config.ini', 'w', encoding='utf-8') as f:
            config.write(f)
        with open('secret.ini', 'w', encoding='utf-8') as f:
            secret_config.write(f)
        
        QMessageBox.information(self, "提示", "设置已保存，部分设置需重启生效")
        self.accept()

    def _restore_defaults(self):
        reply = QMessageBox.question(
            self,
            "恢复默认设置",
            "将恢复除 API 密钥外的默认设置，是否继续？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        for k, v in DEFAULT_CONFIG.items():
            config.set('DEFAULT', k, v)

        with open('config.ini', 'w', encoding='utf-8') as f:
            config.write(f)

        self._load_settings()
        QMessageBox.information(self, "提示", "已恢复默认设置（API 密钥未修改）")
