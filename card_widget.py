from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                           QLabel, QSlider, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from devices import Device, DeviceType

class DeviceCard(QFrame):
    """Виджет карточки устройства"""
    device_updated = pyqtSignal()

    def __init__(self, device: Device, api, parent=None):
        super().__init__(parent)
        self.device = device
        self.api = api
        self.setup_ui()
        self.update_display()

    def setup_ui(self):
        """Настройка интерфейса карточки"""
        self.setFrameStyle(QFrame.Shape.StyledPanel)
        self.setLineWidth(2)
        self.setMinimumWidth(250)
        self.setMaximumWidth(350)

        layout = QVBoxLayout()

        # Заголовок
        title_layout = QHBoxLayout()

        # Иконка устройства
        icon_label = QLabel(self.device.get_icon_name())
        icon_label.setFont(QFont("Arial", 16))
        title_layout.addWidget(icon_label)

        self.name_label = QLabel(self.device.name)
        self.name_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        title_layout.addWidget(self.name_label)

        self.status_indicator = QLabel("●")
        self.status_indicator.setFont(QFont("Arial", 16))
        title_layout.addWidget(self.status_indicator)
        title_layout.addStretch()

        layout.addLayout(title_layout)

        # Информация о комнате
        room_label = QLabel(f"Комната: {self.device.room}")
        room_label.setStyleSheet("color: gray;")
        layout.addWidget(room_label)

        # Тип устройства
        type_label = QLabel(f"Тип: {self.device.type.name}")
        type_label.setStyleSheet("color: gray;")
        layout.addWidget(type_label)

        # Управление для разных типов устройств
        if self.device.type in [DeviceType.LIGHT, DeviceType.SOCKET]:
            self.setup_switch_controls(layout)
        elif self.device.type in [DeviceType.SMART_SPEAKER, DeviceType.YANDEX_STATION_MICRO]:
            self.setup_media_controls(layout)
        else:
            self.setup_other_controls(layout)

        layout.addStretch()
        self.setLayout(layout)

    def setup_switch_controls(self, layout):
        """Элементы управления для переключаемых устройств"""
        self.toggle_btn = QPushButton("Включить")
        self.toggle_btn.clicked.connect(self.toggle_device)
        layout.addWidget(self.toggle_btn)

        # Дополнительные контролы для лампочек
        if self.device.type == DeviceType.LIGHT and self.device.has_capability('devices.capabilities.range'):
            self.setup_light_controls(layout)

    def setup_light_controls(self, layout):
        """Элементы управления для лампочки"""
        brightness_layout = QHBoxLayout()
        brightness_layout.addWidget(QLabel("Яркость:"))

        self.brightness_slider = QSlider(Qt.Orientation.Horizontal)
        self.brightness_slider.setRange(1, 100)

        # Устанавливаем текущее значение яркости
        current_brightness = self.device.get_state('devices.capabilities.range', 'brightness')
        if current_brightness:
            self.brightness_slider.setValue(current_brightness)
        else:
            self.brightness_slider.setValue(50)

        self.brightness_slider.valueChanged.connect(self.on_brightness_changed)
        brightness_layout.addWidget(self.brightness_slider)

        self.brightness_label = QLabel(f"{self.brightness_slider.value()}%")
        brightness_layout.addWidget(self.brightness_label)

        layout.addLayout(brightness_layout)

    def setup_media_controls(self, layout):
        """Элементы управления для медиа-устройств"""
        info_label = QLabel("Управление голосом")
        info_label.setStyleSheet("color: blue; font-style: italic;")
        layout.addWidget(info_label)

    def setup_other_controls(self, layout):
        """Элементы управления для других устройств"""
        info_label = QLabel("Просмотр только")
        info_label.setStyleSheet("color: orange;")
        layout.addWidget(info_label)

    def toggle_device(self):
        """Переключить устройство"""
        if self.device.is_on():
            success = self.api.turn_off(self.device.id)
        else:
            success = self.api.turn_on(self.device.id)

        if success:
            self.device_updated.emit()

    def on_brightness_changed(self, value):
        """Изменение яркости"""
        self.brightness_label.setText(f"{value}%")
        # Отправляем команду после задержки (чтобы не спамить API)
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(500, lambda: self.send_brightness_command(value))

    def send_brightness_command(self, value):
        """Отправить команду изменения яркости"""
        success = self.api.set_brightness(self.device.id, value)
        if success:
            self.device_updated.emit()

    def update_display(self):
        """Обновить отображение состояния"""
        is_on = self.device.is_on()

        # Обновить индикатор статуса
        if is_on:
            self.status_indicator.setStyleSheet("color: green;")
            self.status_indicator.setToolTip("Включено")
        else:
            self.status_indicator.setStyleSheet("color: red;")
            self.status_indicator.setToolTip("Выключено")

        # Обновить кнопки
        if hasattr(self, 'toggle_btn'):
            self.toggle_btn.setText("Выключить" if is_on else "Включить")
