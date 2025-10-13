from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                           QLabel, QScrollArea, QGridLayout, QDialog,
                           QListWidget, QListWidgetItem, QDialogButtonBox)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from devices import Device
from card_widget import DeviceCard

class RoomDevicesDialog(QDialog):
    def __init__(self, room, devices, api, parent=None):
        super().__init__(parent)
        self.room = room
        self.devices = devices
        self.api = api
        self.setWindowTitle(f"Устройства в комнате: {room.name}")
        self.setGeometry(100, 100, 800, 600)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()

        # Заголовок
        header = QLabel(f"Комната: {self.room.name}")
        header.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(header)

        # Область с устройствами
        scroll_area = QScrollArea()
        scroll_widget = QWidget()
        self.cards_layout = QGridLayout()
        scroll_widget.setLayout(self.cards_layout)
        scroll_area.setWidget(scroll_widget)
        scroll_area.setWidgetResizable(True)

        layout.addWidget(scroll_area)

        # Кнопки
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self.setLayout(layout)
        self.load_devices()

    def load_devices(self):
        # Очищаем старые карточки
        for i in reversed(range(self.cards_layout.count())):
            self.cards_layout.itemAt(i).widget().setParent(None)

        # Добавляем устройства
        room_devices = [d for d in self.devices if d.room == self.room.name]

        for i, device in enumerate(room_devices):
            card = DeviceCard(device, self.api)

            # Расположение в сетке (2 колонки)
            row = i // 2
            col = i % 2
            self.cards_layout.addWidget(card, row, col)
