# -*- coding: utf-8 -*-
# 键盘和剪贴板工具函数
import time
import keyboard
import pyperclip


class HotkeyManager:
    def __init__(self):
        self._handles = []

    def add_hotkey(self, hotkey: str, callback):
        if not hotkey:
            return None
        hotkey = hotkey.strip()
        if not hotkey:
            return None
        handle = keyboard.add_hotkey(hotkey, callback)
        self._handles.append(handle)
        return handle

    def add_hotkeys(self, hotkeys: str, callback):
        if not hotkeys:
            return
        for hotkey in hotkeys.split(","):
            self.add_hotkey(hotkey, callback)

    def add_windows_lock_fix(self):
        def clear_pressed_events():
            with keyboard._pressed_events_lock:
                keyboard._pressed_events.clear()
        self.add_hotkey("windows+l", clear_pressed_events)

    def clear(self):
        for handle in self._handles:
            try:
                keyboard.remove_hotkey(handle)
            except Exception:
                pass
        self._handles.clear()


def wait_for_all_keys_up(timeout=2.0, interval=0.1):
    """等待所有物理按键抬起（超时时间内）"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        if not any(keyboard.is_pressed(key) for key in keyboard.all_modifiers | set("abcdefghijklmnopqrstuvwxyz1234567890")):
            return True
        time.sleep(interval)
    return False


def copy_selected_text():
    """模拟 Ctrl+C 并返回复制的文本"""
    if not wait_for_all_keys_up():
        return None
    # 模拟 Ctrl+C
    keyboard.press('ctrl')
    keyboard.press('c')
    time.sleep(0.1)  # 等待复制完成
    keyboard.release('c')
    keyboard.release('ctrl')
    # 获取剪贴板内容
    return pyperclip.paste()
