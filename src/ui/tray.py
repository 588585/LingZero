# -*- coding: utf-8 -*-
# 系统托盘应用
import ctypes
from pynput import mouse as pynput_mouse
import keyboard
import pyperclip

from PySide6.QtCore import Signal, QUrl, QTimer, Qt
from PySide6.QtGui import QCursor, QIcon, QDesktopServices
from PySide6.QtWidgets import QApplication, QMainWindow, QSystemTrayIcon, QMenu, QStyle, QDialog

from src.config import config, secret_config, current_version
from src.services import get_translator, tencent, argos
from src.utils import copy_selected_text, HotkeyManager
from src.utils.memory_monitor import get_memory_usage
from .text_window import TextWindow
from .screenshot import ScreenShotWindow
from .settings_dialog import SettingsDialog
from .translate_dialog import TranslateDialog

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

tencent_trans = tencent.Trans(secret_config)


class TrayApp(QMainWindow):
    """主程序，启动后直接缩小到托盘"""
    
    # Qt 信号定义
    capture_triggered = Signal()
    clipboard_changed_triggered = Signal()
    esc_triggered = Signal()
    click_triggered = Signal(int, int, str, bool)
    copy_into_english_triggered = Signal()
    translate_triggered = Signal()

    def __init__(self):
        super().__init__()
        
        # 预初始化 Argos 翻译器（避免首次使用时卡顿）
        self.argos_translator = argos.ProcessTrans()
        self.stop_trans = False
        self.hotkeys = HotkeyManager()
        self.hook_restart_timer = QTimer(self)
        self.hook_restart_timer.timeout.connect(self._restart_hooks)

        self.memory_monitor_timer = QTimer(self)
        self.memory_monitor_timer.timeout.connect(self._log_memory_usage)
        self.memory_monitor_timer.start(3000)
        
        self._init_tray()
        self.capture_triggered.connect(self.capture)
        self.translate_triggered.connect(self.open_translate)
        self._init_hotkeys()
        self._init_mouse_listener()
        self._configure_hook_restart_timer()
        
        self.clipboard = QApplication.clipboard()
        self.on_hotkey_stoptrans()
        app = QApplication.instance()
        if app is not None:
            app.aboutToQuit.connect(self._cleanup)

    def _cleanup(self):
        self.hotkeys.clear()
        try:
            self.hook_restart_timer.stop()
        except Exception:
            pass
        try:
            self.memory_monitor_timer.stop()
        except Exception:
            pass
        if hasattr(self, "mouse_listener") and self.mouse_listener:
            try:
                self.mouse_listener.stop()
            except Exception:
                pass

    def _init_tray(self):
        """初始化系统托盘"""
        self.tray = QSystemTrayIcon(self)
        icon = QIcon("assets/a.ico")
        if icon.isNull():
            icon = self.style().standardIcon(QStyle.SP_ComputerIcon)
        self.tray.setIcon(icon)
        
        # 创建右键菜单
        self.menu = QMenu()
        self.menu.setStyleSheet("QMenu::item { padding: 5px 10px; icon: none; }")
        
        # 菜单项
        self.menu.addAction(f"检查更新（当前 V{current_version}）").triggered.connect(
            lambda: QDesktopServices.openUrl(QUrl("https://github.com/eee555/LingZero")))
        self.menu.addAction(f"截屏翻译（{config.get('DEFAULT', 'capture_triggered_hotkey')}）").triggered.connect(self.capture)
        
        self.action_stoptrans = self.menu.addAction(f"禁用复制翻译（{config.get('DEFAULT', 'stoptrans_triggered_hotkey')}）")
        self.action_stoptrans.triggered.connect(self.on_hotkey_stoptrans)
        
        self.menu.addAction(f"中英互译（{config.get('DEFAULT', 'translate_dialog_hotkey', fallback='alt+t')}）").triggered.connect(self.open_translate)
        self.menu.addAction("设置").triggered.connect(self.open_settings)
        self.menu.addAction("退出").triggered.connect(QApplication.quit)
        
        self.tray.setContextMenu(self.menu)
        self.tray.show()

    def _init_hotkeys(self):
        """初始化全局快捷键"""
        # 截屏翻译
        self.hotkeys.add_hotkeys(config.get('DEFAULT', 'capture_triggered_hotkey'), self.capture_triggered.emit)
        
        # 停止翻译
        self.hotkeys.add_hotkeys(config.get('DEFAULT', 'stoptrans_triggered_hotkey'), self.on_hotkey_stoptrans)
        
        # 选中转英文
        self.hotkeys.add_hotkeys(config.get('DEFAULT', 'copy_into_english_triggered_hotkey'), self.on_hotkey_copy_into_english)
        
        # 中英互译窗口
        self.hotkeys.add_hotkeys(config.get('DEFAULT', 'translate_dialog_hotkey', fallback='alt+t'), self.translate_triggered.emit)
        
        # ESC 关闭窗口
        self.hotkeys.add_hotkey('esc', self.esc_triggered.emit)
        self.hotkeys.add_windows_lock_fix()

    def _restart_mouse_listener(self):
        if hasattr(self, "mouse_listener") and self.mouse_listener:
            try:
                self.mouse_listener.stop()
            except Exception:
                pass
        self._init_mouse_listener()

    def _log_memory_usage(self):
        """打印内存占用"""
        print(f"当前内存占用: {get_memory_usage()}")

    def _get_hook_restart_interval_seconds(self) -> int:
        try:
            seconds = config.getint('DEFAULT', 'hook_restart_interval_seconds', fallback=0)
        except Exception:
            seconds = 0
        if seconds < 0:
            seconds = 0
        return seconds

    def _configure_hook_restart_timer(self):
        seconds = self._get_hook_restart_interval_seconds()
        if seconds <= 0:
            self.hook_restart_timer.stop()
            return
        self.hook_restart_timer.setInterval(seconds * 1000)
        if not self.hook_restart_timer.isActive():
            self.hook_restart_timer.start()

    def _restart_hooks(self):
        self.hotkeys.clear()
        self._init_hotkeys()
        self._restart_mouse_listener()
        self._configure_hook_restart_timer()

    def _init_mouse_listener(self):
        """初始化鼠标监听器"""
        def on_click(x, y, button, pressed):
            # 使用 QCursor.pos() 确保与 Qt 坐标系统一致（解决高 DPI 问题）
            pos = QCursor.pos()
            self.click_triggered.emit(pos.x(), pos.y(), button.name, pressed)
        
        self.mouse_listener = pynput_mouse.Listener(on_click=on_click)
        self.mouse_listener.start()

    # ==================== 功能方法 ====================

    def clipboard_changed_trans(self):
        """剪切板变化时翻译"""
        text = self.clipboard.text().strip()
        
        # 显式清理旧窗口资源
        if hasattr(self, 'textWindow') and self.textWindow:
            try:
                self.textWindow.close()
                self.textWindow.deleteLater()
            except RuntimeError:
                pass
            
        self.textWindow = TextWindow(text)
        if not get_translator().translate(text):
            self.textWindow.close()
            self.textWindow.deleteLater()
            return
        self.textWindow.open_or_close_triggered.connect(self.on_hotkey_stoptrans)
        self.textWindow.show()
        self.esc_triggered.connect(self.textWindow.close)
        self.click_triggered.connect(self.textWindow.mouseClick)

    def on_hotkey_stoptrans(self):
        """启用/停用复制翻译"""
        hotkey = config.get('DEFAULT', 'stoptrans_triggered_hotkey')
        if self.stop_trans:
            self.clipboard.dataChanged.disconnect(self.clipboard_changed_triggered.emit)
            self.clipboard_changed_triggered.disconnect(self.clipboard_changed_trans)
            self.action_stoptrans.setText(f"启用复制翻译（{hotkey}）")
        else:
            self.clipboard.dataChanged.connect(self.clipboard_changed_triggered.emit)
            self.clipboard_changed_triggered.connect(self.clipboard_changed_trans)
            self.action_stoptrans.setText(f"禁用复制翻译（{hotkey}）")
        self.stop_trans = not self.stop_trans

    def on_hotkey_copy_into_english(self):
        """选中文本转英文并粘贴"""
        self.on_hotkey_stoptrans()
        if result := tencent_trans.translate(copy_selected_text(), target="en"):
            pyperclip.copy(result)
            keyboard.press_and_release('ctrl+v')
        self.on_hotkey_stoptrans()

    # ==================== 窗口管理（单例） ====================

    def _reset_shot_window(self):
        self.shot_window = None

    def capture(self):
        """打开截屏翻译窗口"""
        if hasattr(self, 'shot_window') and self.shot_window:
            try:
                if self.shot_window.isVisible():
                    self.shot_window.activateWindow()
                    return
            except RuntimeError:
                # 窗口对象已被删除（例如被意外销毁）
                self.shot_window = None

        self.shot_window = ScreenShotWindow()
        # 窗口销毁时清理引用
        self.shot_window.destroyed.connect(self._reset_shot_window)
        
        self.esc_triggered.connect(self.shot_window.esc_triggered.emit)
        self.shot_window.text_window_open_or_close_triggered.connect(self.on_hotkey_stoptrans)
        self.shot_window.show()
        self.click_triggered.connect(self.shot_window.click_triggered)

    def open_settings(self):
        """打开设置对话框"""
        if hasattr(self, 'settings_dialog') and self.settings_dialog and self.settings_dialog.isVisible():
            self.settings_dialog.activateWindow()
            return
        self.settings_dialog = SettingsDialog(self)
        result = self.settings_dialog.exec()
        if result == QDialog.Accepted:
            self._restart_hooks()

    def open_translate(self):
        """打开中英互译对话框"""
        if hasattr(self, 'translate_dialog') and self.translate_dialog:
            try:
                self.translate_dialog.show()
                self.translate_dialog.activateWindow()
                return
            except RuntimeError:
                self.translate_dialog = None

        self.translate_dialog = TranslateDialog(self.argos_translator, self)
        self.translate_dialog.show()
