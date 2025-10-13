import json
import os
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                           QLabel, QListWidget, QListWidgetItem, QDialog,
                           QLineEdit, QDialogButtonBox, QSpinBox, QColorDialog,
                           QMessageBox, QSplitter, QToolBar, QStatusBar)
from PyQt6.QtCore import Qt, pyqtSignal, QPoint, QRect, QSize
from PyQt6.QtGui import QPainter, QPen, QBrush, QColor, QFont, QMouseEvent, QAction

class Room:
    def __init__(self, name="", x=0, y=0, width=100, height=100, color="#87CEEB"):
        self.name = name
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color
        self.devices = []  # Список устройств в комнате

    def to_dict(self):
        return {
            'name': self.name,
            'x': self.x,
            'y': self.y,
            'width': self.width,
            'height': self.height,
            'color': self.color,
            'devices': self.devices
        }

    @classmethod
    def from_dict(cls, data):
        room = cls(
            name=data['name'],
            x=data['x'],
            y=data['y'],
            width=data['width'],
            height=data['height'],
            color=data['color']
        )
        room.devices = data.get('devices', [])
        return room

    def contains_point(self, point: QPoint) -> bool:
        """Проверить, содержит ли комната точку"""
        return (self.x <= point.x() <= self.x + self.width and
                self.y <= point.y() <= self.y + self.height)

class RoomDialog(QDialog):
    def __init__(self, room=None, parent=None):
        super().__init__(parent)
        self.room = room
        self.setWindowTitle("Редактирование комнаты" if room else "Новая комната")
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()

        # Название комнаты
        layout.addWidget(QLabel("Название комнаты:"))
        self.name_input = QLineEdit()
        if self.room:
            self.name_input.setText(self.room.name)
        layout.addWidget(self.name_input)

        # Размеры
        size_layout = QHBoxLayout()
        size_layout.addWidget(QLabel("X:"))
        self.x_input = QSpinBox()
        self.x_input.setRange(0, 1000)
        self.x_input.setValue(self.room.x if self.room else 0)
        size_layout.addWidget(self.x_input)

        size_layout.addWidget(QLabel("Y:"))
        self.y_input = QSpinBox()
        self.y_input.setRange(0, 1000)
        self.y_input.setValue(self.room.y if self.room else 0)
        size_layout.addWidget(self.y_input)

        size_layout.addWidget(QLabel("Ширина:"))
        self.width_input = QSpinBox()
        self.width_input.setRange(50, 500)
        self.width_input.setValue(self.room.width if self.room else 100)
        size_layout.addWidget(self.width_input)

        size_layout.addWidget(QLabel("Высота:"))
        self.height_input = QSpinBox()
        self.height_input.setRange(50, 500)
        self.height_input.setValue(self.room.height if self.room else 100)
        size_layout.addWidget(self.height_input)

        layout.addLayout(size_layout)

        # Цвет
        color_layout = QHBoxLayout()
        color_layout.addWidget(QLabel("Цвет:"))
        self.color_btn = QPushButton()
        self.color_btn.setFixedSize(50, 25)
        if self.room:
            self.color_btn.setStyleSheet(f"background-color: {self.room.color};")
        else:
            self.color_btn.setStyleSheet("background-color: #87CEEB;")
        self.color_btn.clicked.connect(self.choose_color)
        color_layout.addWidget(self.color_btn)
        color_layout.addStretch()

        layout.addLayout(color_layout)

        # Кнопки
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self.setLayout(layout)

    def choose_color(self):
        color = QColorDialog.getColor()
        if color.isValid():
            self.color_btn.setStyleSheet(f"background-color: {color.name()};")
            self.selected_color = color.name()

    def get_room_data(self):
        return {
            'name': self.name_input.text(),
            'x': self.x_input.value(),
            'y': self.y_input.value(),
            'width': self.width_input.value(),
            'height': self.height_input.value(),
            'color': getattr(self, 'selected_color',
                           self.room.color if self.room else "#87CEEB")
        }

class HouseEditor(QWidget):
    room_selected = pyqtSignal(Room)
    room_double_clicked = pyqtSignal(Room)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.rooms = []
        self.selected_room = None
        self.dragging = False
        self.drag_start_pos = None
        self.current_room_offset = None
        self.setup_ui()
        self.load_rooms()

    def setup_ui(self):
        main_layout = QVBoxLayout()

        # Панель инструментов
        toolbar = QToolBar()

        add_room_action = QAction("➕ Добавить комнату", self)
        add_room_action.triggered.connect(self.add_room)
        toolbar.addAction(add_room_action)

        edit_room_action = QAction("✏️ Редактировать", self)
        edit_room_action.triggered.connect(self.edit_room)
        toolbar.addAction(edit_room_action)

        delete_room_action = QAction("🗑️ Удалить", self)
        delete_room_action.triggered.connect(self.delete_room)
        toolbar.addAction(delete_room_action)

        toolbar.addSeparator()

        save_action = QAction("💾 Сохранить план", self)
        save_action.triggered.connect(self.save_rooms)
        toolbar.addAction(save_action)

        main_layout.addWidget(toolbar)

        # Основная область
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Список комнат
        self.rooms_list = QListWidget()
        self.rooms_list.itemSelectionChanged.connect(self.on_room_selected)
        self.rooms_list.itemDoubleClicked.connect(self.on_room_double_clicked)
        splitter.addWidget(self.rooms_list)

        # Область рисования
        self.canvas = HouseCanvas(self)
        splitter.addWidget(self.canvas)

        splitter.setSizes([200, 600])
        main_layout.addWidget(splitter)

        # Статус бар
        self.status_bar = QStatusBar()
        self.status_bar.showMessage("Готов к работе")
        main_layout.addWidget(self.status_bar)

        self.setLayout(main_layout)

    def add_room(self):
        dialog = RoomDialog()
        if dialog.exec():
            room_data = dialog.get_room_data()
            room = Room(**room_data)
            self.rooms.append(room)
            self.update_rooms_list()
            self.canvas.update()
            self.status_bar.showMessage(f"Добавлена комната: {room.name}")

    def edit_room(self):
        if not self.selected_room:
            QMessageBox.warning(self, "Внимание", "Выберите комнату для редактирования")
            return

        dialog = RoomDialog(self.selected_room)
        if dialog.exec():
            room_data = dialog.get_room_data()
            self.selected_room.name = room_data['name']
            self.selected_room.x = room_data['x']
            self.selected_room.y = room_data['y']
            self.selected_room.width = room_data['width']
            self.selected_room.height = room_data['height']
            self.selected_room.color = room_data['color']

            self.update_rooms_list()
            self.canvas.update()
            self.status_bar.showMessage(f"Обновлена комната: {self.selected_room.name}")

    def delete_room(self):
        if not self.selected_room:
            QMessageBox.warning(self, "Внимание", "Выберите комнату для удаления")
            return

        reply = QMessageBox.question(
            self, "Подтверждение",
            f"Удалить комнату '{self.selected_room.name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.rooms.remove(self.selected_room)
            self.selected_room = None
            self.update_rooms_list()
            self.canvas.update()
            self.status_bar.showMessage("Комната удалена")

    def update_rooms_list(self):
        self.rooms_list.clear()
        for room in self.rooms:
            item = QListWidgetItem(room.name)
            item.setData(Qt.ItemDataRole.UserRole, room)
            self.rooms_list.addItem(item)

    def on_room_selected(self):
        items = self.rooms_list.selectedItems()
        if items:
            self.selected_room = items[0].data(Qt.ItemDataRole.UserRole)
            self.room_selected.emit(self.selected_room)
            self.status_bar.showMessage(f"Выбрана комната: {self.selected_room.name}")
        else:
            self.selected_room = None

    def on_room_double_clicked(self, item):
        room = item.data(Qt.ItemDataRole.UserRole)
        self.room_double_clicked.emit(room)

    def save_rooms(self):
        try:
            data = {
                'rooms': [room.to_dict() for room in self.rooms]
            }
            with open('house_plan.json', 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            self.status_bar.showMessage("План дома сохранен")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить план: {e}")

    def load_rooms(self):
        try:
            if os.path.exists('house_plan.json'):
                with open('house_plan.json', 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.rooms = [Room.from_dict(room_data) for room_data in data.get('rooms', [])]
                self.update_rooms_list()
                self.status_bar.showMessage("План дома загружен")
        except Exception as e:
            print(f"Ошибка загрузки плана: {e}")

    def set_devices(self, devices):
        self.all_devices = devices
        self.update_room_devices()

    def update_room_devices(self):
        """Обновить привязку устройств к комнатам"""
        if not hasattr(self, 'all_devices'):
            return

        # Сбрасываем устройства во всех комнатах
        for room in self.rooms:
            room.devices = []

        # Привязываем устройства к комнатам по названию
        for device in self.all_devices:
            for room in self.rooms:
                if device.room == room.name:
                    room.devices.append(device.id)
                    break

    def show_room_devices(self, room):
        """Показать диалог с устройствами комнаты"""
        if hasattr(self, 'all_devices') and self.all_devices:
            from room_devices_view import RoomDevicesDialog
            dialog = RoomDevicesDialog(room, self.all_devices, self.api)
            dialog.exec()

class HouseCanvas(QWidget):
    def __init__(self, editor, parent=None):
        super().__init__(parent)
        self.editor = editor
        self.setMinimumSize(600, 400)
        self.setMouseTracking(True)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Фон
        painter.fillRect(self.rect(), QColor(240, 240, 240))

        # Сетка
        self.draw_grid(painter)

        # Комнаты
        for room in self.editor.rooms:
            self.draw_room(painter, room)

    def draw_grid(self, painter):
        painter.setPen(QPen(QColor(200, 200, 200), 1))

        grid_size = 20
        for x in range(0, self.width(), grid_size):
            painter.drawLine(x, 0, x, self.height())
        for y in range(0, self.height(), grid_size):
            painter.drawLine(0, y, self.width(), y)

    def draw_room(self, painter, room):
        # Тело комнаты
        color = QColor(room.color)
        painter.setBrush(QBrush(color.lighter(130)))
        painter.setPen(QPen(Qt.GlobalColor.black, 2))
        painter.drawRect(room.x, room.y, room.width, room.height)

        # Выделение выбранной комнаты
        if room == self.editor.selected_room:
            painter.setPen(QPen(Qt.GlobalColor.red, 3))
            painter.drawRect(room.x, room.y, room.width, room.height)

        # Название комнаты
        painter.setPen(QPen(Qt.GlobalColor.black, 1))
        painter.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        painter.drawText(room.x + 5, room.y + 20, room.name)

        # Количество устройств
        if room.devices:
            devices_text = f"Устройств: {len(room.devices)}"
            painter.setFont(QFont("Arial", 8))
            painter.drawText(room.x + 5, room.y + 35, devices_text)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.pos()

            # Поиск комнаты под курсором
            for room in self.editor.rooms:
                if room.contains_point(pos):
                    self.editor.selected_room = room
                    self.editor.room_selected.emit(room)
                    self.editor.update_rooms_list()

                    # Начало перетаскивания
                    self.editor.dragging = True
                    self.editor.drag_start_pos = pos
                    self.editor.current_room_offset = QPoint(
                        pos.x() - room.x,
                        pos.y() - room.y
                    )
                    break

            self.update()

    def mouseMoveEvent(self, event: QMouseEvent):
        if self.editor.dragging and self.editor.selected_room:
            pos = event.pos()
            room = self.editor.selected_room

            # Привязка к сетке
            grid_size = 20
            new_x = pos.x() - self.editor.current_room_offset.x()
            new_y = pos.y() - self.editor.current_room_offset.y()

            room.x = (new_x // grid_size) * grid_size
            room.y = (new_y // grid_size) * grid_size

            self.update()

    def mouseReleaseEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.editor.dragging = False
            self.editor.drag_start_pos = None
            self.editor.current_room_offset = None
