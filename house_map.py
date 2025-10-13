from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtGui import QPainter, QPen, QBrush
from PyQt6.QtCore import Qt, QPoint

class HouseMapWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.rooms = []
        self.devices = []
        self.setMinimumSize(600, 400)

    def set_rooms(self, rooms):
        self.rooms = rooms

    def set_devices(self, devices):
        self.devices = devices

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Рисуем план дома
        self.draw_house_plan(painter)

        # Рисуем устройства
        self.draw_devices(painter)

    def draw_house_plan(self, painter):
        # Простой план дома - можно заменить на реальный
        painter.setPen(QPen(Qt.GlobalColor.black, 2))
        painter.setBrush(QBrush(Qt.GlobalColor.lightGray))

        # Пример комнат
        painter.drawRect(50, 50, 200, 150)  # Спальня
        painter.drawRect(300, 50, 200, 150)  # Комната

        painter.drawText(60, 70, "Спальня")
        painter.drawText(310, 70, "Комната")

    def draw_devices(self, painter):
        # Рисуем устройства на карте
        for device in self.devices:
            self.draw_device(painter, device)

    def draw_device(self, painter, device):
        # Размещаем устройства по комнатам
        positions = {
            "Спальня": [QPoint(100, 100), QPoint(150, 100), QPoint(200, 100)],
            "Комната": [QPoint(350, 100), QPoint(400, 100)]
        }

        # Здесь будет логика размещения устройств
        pass
