# -*- coding: utf-8 -*-
# 翻译弹窗组件
import re
from typing import Optional, Tuple

from PySide6.QtCore import Qt, QRect, QPoint, Signal
from PySide6.QtGui import QGuiApplication, QColor, QCursor, QMouseEvent, QImage
from PySide6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout, QGraphicsDropShadowEffect

from src.config import config
from src.services import get_translator


class RightClickIgnoreLabel(QLabel):
    """不处理右键鼠标事件的QLabel"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def mousePressEvent(self, event):
        if event.button() == Qt.RightButton:
            # 忽略右键事件，让其传递给父控件
            event.ignore()
        else:
            # 其他按钮（如左键）使用默认处理方式
            super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.RightButton:
            event.ignore()
        else:
            super().mouseReleaseEvent(event)

    def contextMenuEvent(self, event):
        # 忽略上下文菜单事件，让其传递给父控件
        event.ignore()


class TextWindow(QWidget):
    """翻译弹窗，用于展示翻译结果"""
    open_or_close_triggered = Signal()
    update_result_signal = Signal(str, int)

    def __init__(
        self,
        raw_text,
        position: QRect = None,
        bg_color: Optional[Tuple[int, int, int]] = None,
        parent=None,
    ):
        super(TextWindow, self).__init__(parent=parent)
        self.trans_text = ""
        self.raw_text = raw_text
        self.position = position
        self.bg_color = bg_color
        self.setup_ui()
        self.update_result_signal.connect(self.update_result)
        QApplication.instance().installEventFilter(self)
        screen = QApplication.primaryScreen()
        self.scale_factor = screen.devicePixelRatio()
        get_translator().set_ui(self)
        # 初始化标志变量，用于记录当前文本是否可复制
        self.text_selectable = False
        self.priority_level = 5

    def _relative_luminance(self, rgb: Tuple[int, int, int]) -> float: # 计算RGB颜色的相对亮度
        r, g, b = rgb
        return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0

    def _average_color_from_qimage(self, image: QImage) -> Tuple[int, int, int]: # 从QImage获取平均颜色
        if image.isNull():
            return (255, 255, 255)

        scaled = image.convertToFormat(QImage.Format.Format_RGB32).scaled(
            32,
            32,
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        r_sum = g_sum = b_sum = 0
        total = scaled.width() * scaled.height()
        for y in range(scaled.height()):
            for x in range(scaled.width()):
                c = scaled.pixelColor(x, y)
                r_sum += c.red()
                g_sum += c.green()
                b_sum += c.blue()
        if total <= 0:
            return (255, 255, 255)
        return (int(r_sum / total), int(g_sum / total), int(b_sum / total))

    def _screen_bg_color_near(self, point: QPoint) -> Tuple[int, int, int]: # 获取鼠标所在屏幕的背景颜色（平均颜色）
        screen = QGuiApplication.screenAt(point) or QGuiApplication.primaryScreen()
        if screen is None:
            return (255, 255, 255)
        radius = 24
        x = point.x() - radius
        y = point.y() - radius
        w = radius * 2
        h = radius * 2
        pixmap = screen.grabWindow(0, x, y, w, h)
        return self._average_color_from_qimage(pixmap.toImage()) # 获取屏幕指定区域平均颜色

    def _pick_text_color(self, bg_rgb: Tuple[int, int, int]) -> Tuple[int, int, int]: # 选择翻译弹窗文本颜色
        return (20, 20, 20) if self._relative_luminance(bg_rgb) >= 0.58 else (245, 245, 245)

    def _apply_auto_colors(self, pad: int):
        font_size = None
        try:
            font_size = config.getint('DEFAULT', 'translation_font_size', fallback=None)
        except Exception:
            font_size = None

        bg_rgb = self.bg_color or self._screen_bg_color_near(QCursor.pos())
        text_rgb = self._pick_text_color(bg_rgb)

        raw_style = config.get('DEFAULT', 'background_style').strip("' ()[]" + '"')
        raw_style = re.sub(r"background-color\s*:\s*[^;]+;\s*", "", raw_style, flags=re.IGNORECASE)
        raw_style = re.sub(r"\bcolor\s*:\s*[^;]+;\s*", "", raw_style, flags=re.IGNORECASE)
        raw_style = re.sub(r"font-size\s*:\s*[^;]+;\s*", "", raw_style, flags=re.IGNORECASE)
        if font_size is None:
            m = re.search(r"font-size\s*:\s*(\d+)px", config.get('DEFAULT', 'background_style', fallback=''), flags=re.IGNORECASE)
            font_size = int(m.group(1)) if m else 16

        bg_css = f"background-color: rgba({bg_rgb[0]}, {bg_rgb[1]}, {bg_rgb[2]}, 235);"
        fg_css = f"color: rgb({text_rgb[0]}, {text_rgb[1]}, {text_rgb[2]});"
        font_css = f"font-size: {font_size}px;"

        self.content.setStyleSheet(f"""
            QLabel {"{"}
                {bg_css}
                {fg_css}
                {font_css}
                {raw_style}
                margin: 8px;
                padding: {pad}px;
            {"}"}
        """)

    def setup_ui(self):
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowFlags(Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        self.content = RightClickIgnoreLabel(self)
        self.content.setContextMenuPolicy(Qt.NoContextMenu)
        if self.position:
            pad = min(self.position.width(), self.position.height())
            pad = int(pad / 10)
            pad = min(pad, 10)
        else:
            self.content.setFixedWidth(config.getint('DEFAULT', 'copy_trans_fixed_width'))
            pad = 3

        self._apply_auto_colors(pad)

        # 创建阴影效果
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(15)  # 阴影模糊程度
        shadow.setOffset(0, 0)     # 阴影不偏移
        shadow.setColor(QColor(30, 144, 255, 180))  # 淡蓝色，透明度约70%
        self.content.setGraphicsEffect(shadow)

        self.trans_flag = True
        layout.addWidget(self.content)
        self.setLayout(layout)
        self.drag_pos = None
        # 移动窗口位置、调整窗口尺寸
        if self.position:
            self.position.adjust(-8, -8, 8, 8)
            self.setGeometry(self.position)
        else:
            mouse_pos = QCursor.pos()
            self.setFixedWidth(config.getint('DEFAULT', 'copy_trans_fixed_width'))
            self.move(mouse_pos + QPoint(-8, -8))
        self.update()

    def update_result(self, trans_result, priority_level=4):
        # 离线翻译的优先度为4，腾讯翻译为3，DeepSeek为2，词典翻译为1，优先度越低越优先采用
        if self.priority_level > priority_level:
            self.priority_level = priority_level
        else:
            return
        self.trans_text = trans_result
        if len(self.trans_text) > 30:
            self.content.setAlignment(Qt.AlignLeft)
        else:
            self.content.setAlignment(Qt.AlignCenter)
        self.content.setWordWrap(True)
        if self.trans_flag:
            self.content.setText(self.trans_text)
        if not self.position:
            hint_size = self.content.sizeHint()
            self.setFixedHeight(hint_size.height())
            self.setMinimumHeight(0)
        self.layout().update()
        self.update()

    def switch(self):
        """切换原文/翻译"""
        if self.trans_flag:
            self.content.setText(self.raw_text)
        else:
            self.content.setText(self.trans_text)
        if not self.position:
            hint_size = self.content.sizeHint()
            # 和self.content.setFixedHeight(hint_size.height())、self.content.setMinimumHeight(0)
            # 相比，前者会向中间收缩，而窗口高度不变
            # 首先设置固定尺寸，再设置最小尺寸，也就是取消固定尺寸，方便下次尺寸修改
            self.setFixedHeight(hint_size.height())
            self.setMinimumHeight(0)
        else:
            hint_size = self.content.sizeHint()
            max_height = max(self.position.height(), hint_size.height())
            self.setFixedHeight(max_height)
            self.setMinimumHeight(0)

        self.trans_flag = not self.trans_flag

    # 窗口拖动逻辑（保持不变）
    def mousePressEvent(self, event: QMouseEvent):
        # 按下且拖动过
        self.drag_flag = False
        if event.button() == Qt.LeftButton:
            self.drag_pos = event.globalPosition().toPoint() - self.pos()

    def mouseMoveEvent(self, event: QMouseEvent):
        if self.drag_pos and event.buttons() == Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_pos)
            self.drag_flag = True

    def mouseReleaseEvent(self, event: QMouseEvent):
        self.drag_pos = None
        if event.button() == Qt.LeftButton:
            if not self.drag_flag:
                self.switch()
        if event.button() == Qt.RightButton:
            if not self.text_selectable:
                self.content.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            else:
                self.content.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)
            self.text_selectable = not self.text_selectable

    def mouseClick(self, x, y, name, flag):
        # 使用 Qt 的框架几何获取窗口在屏幕上的真实位置确保与界面坐标一致
        # 处理鼠标点击事件，判断是否点击在窗口外以关闭窗口
        frame_rect = self.frameGeometry()
        client_rect = QRect(frame_rect.x(), frame_rect.y(),
                            frame_rect.width(), frame_rect.height())

        # 直接判断点击坐标是否在窗口范围内（不需要缩放，因为使用 Qt 坐标系统）
        if not client_rect.contains(x, y):
            self.close()

    def showEvent(self, event):
        self.open_or_close_triggered.emit()
        super().showEvent(event)

    def closeEvent(self, event):
        self.open_or_close_triggered.emit()
        QApplication.instance().removeEventFilter(self)
        return super().closeEvent(event)
