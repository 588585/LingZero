# -*- coding: utf-8 -*-
# 截屏窗口组件
import pytesseract
from PIL import Image

from PySide6.QtCore import Qt, QRect, QPoint, Signal
from PySide6.QtGui import QGuiApplication, QPainter, QColor, QCursor, QMouseEvent
from PySide6.QtWidgets import QDialog

# 导入 config 以确保 pytesseract 路径已配置
from src.config import config  # noqa: F401
from src.services import get_translator, data_cleaning
from .text_window import TextWindow


class ScreenShotWindow(QDialog):
    """全屏的截屏窗口，半透明，鼠标拖动框选截屏区域"""
    esc_triggered = Signal()
    click_triggered = Signal(int, int, str, bool)
    text_window_open_or_close_triggered = Signal()

    def __init__(self):
        super().__init__()
        self.init_ui()
        self.start_point = QPoint()
        self.end_point = QPoint()
        self.dragging = False
        self.esc_triggered.connect(self.close)

    def get_screen_at_point(self, point):
        """获取包含指定点的屏幕"""
        for screen in QGuiApplication.screens():
            if screen.geometry().contains(point):
                return screen
        return QGuiApplication.primaryScreen()

    def init_ui(self):
        # 设置窗口属性
        self.setWindowFlags(Qt.Tool | Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)

        # 获取鼠标所在屏幕
        mouse_pos = QCursor.pos()
        self.screen = self.get_screen_at_point(mouse_pos)

        # 获取鼠标所在屏幕尺寸并全屏显示
        self.setGeometry(self.screen.geometry())
        self.show()

    def paintEvent(self, event):
        # 绘制半透明蒙层和选择框
        painter = QPainter(self)
        painter.setBrush(QColor(0, 0, 0, 100))  # 半透明黑色背景
        painter.drawRect(self.rect())

        if self.dragging:
            # 绘制选择框，坐标需要相对于当前窗口（屏幕）左上角
            screen_rect = self.screen.geometry()
            local_start = QPoint(
                self.start_point.x() - screen_rect.x(),
                self.start_point.y() - screen_rect.y()
            )
            local_end = QPoint(
                self.end_point.x() - screen_rect.x(),
                self.end_point.y() - screen_rect.y()
            )

            rect = QRect(local_start, local_end).normalized()
            painter.setPen(Qt.GlobalColor.white)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(rect)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.start_point = event.globalPosition().toPoint()
            self.end_point = self.start_point
            self.dragging = True

    def mouseMoveEvent(self, event: QMouseEvent):
        if self.dragging:
            self.end_point = event.globalPosition().toPoint()
            self.update()

    def mouseReleaseEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = False
            self.hide()
            self.capture_selected_area()

    def capture_selected_area(self):
        # 获取选中的矩形区域
        rect = QRect(self.start_point, self.end_point).normalized()
        # 截取屏幕图像
        if rect.width() < 5 or rect.height() < 5:
            self.close()
            return

        # 确保在正确的屏幕上截图
        screen = self.get_screen_at_point(rect.topLeft())
        # 调整截图坐标，相对于屏幕左上角
        screen_rect = screen.geometry()
        adjusted_rect = QRect(
            rect.x() - screen_rect.x(),
            rect.y() - screen_rect.y(),
            rect.width(),
            rect.height()
        )

        screenshot = screen.grabWindow(0, adjusted_rect.x(), adjusted_rect.y(), adjusted_rect.width(), adjusted_rect.height())
        qimage = screenshot.toImage()
        byte_data = qimage.constBits().tobytes()
        pil_image = Image.frombytes(
            "RGB",
            (qimage.width(), qimage.height()),
            byte_data,
            'raw', 'BGRX'  # 处理Qt的32-bit颜色格式
        )
        bg_color = (255, 255, 255)
        try:
            sample = pil_image.resize((64, 64)).convert("RGB")
            pixels = list(sample.getdata())
            if pixels:
                r = sum(p[0] for p in pixels) / len(pixels)
                g = sum(p[1] for p in pixels) / len(pixels)
                b = sum(p[2] for p in pixels) / len(pixels)
                bg_color = (int(r), int(g), int(b))
        except Exception:
            bg_color = (255, 255, 255)
        text = pytesseract.image_to_string(pil_image, lang='eng')
        text_show = "\n\n".join(data_cleaning(text)).strip()
        self.textWindow = TextWindow(text_show, rect, bg_color=bg_color)
        self.textWindow.open_or_close_triggered.connect(self.text_window_open_or_close_triggered.emit)
        if not get_translator().translate(text):
            self.textWindow.close()
            self.textWindow.deleteLater()
            self.close()
            return
        self.textWindow.show()
        
        # 生命周期管理：TextWindow 关闭时销毁当前窗口
        self.textWindow.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.textWindow._holder = self  # 防止当前窗口被 GC
        self.textWindow.destroyed.connect(self.close)

        self.esc_triggered.connect(self.textWindow.close)
        self.click_triggered.connect(self.textWindow.mouseClick)
        
        # 显式清理大对象
        del pil_image
        del byte_data
        del qimage
        del screenshot
