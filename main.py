import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                           QHBoxLayout, QPushButton, QLabel, QScrollArea,
                           QGridLayout, QMessageBox, QLineEdit, QDialog,
                           QDialogButtonBox, QTabWidget)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

from api_client import YandexSmartHomeAPI
from devices import DeviceManager
from card_widget import DeviceCard
from house_editor import HouseEditor

# Попытка загрузить конфиг
try:
    from config import OAUTH_TOKEN, CLIENT_ID
    HAS_CONFIG = True
except ImportError:
    HAS_CONFIG = False
    OAUTH_TOKEN = ""
    CLIENT_ID = ""

class TokenDialog(QDialog):
    def __init__(self, parent=None, initial_token="", initial_client_id=""):
        super().__init__(parent)
        self.setWindowTitle("Настройка приложения")
        self.setup_ui(initial_token, initial_client_id)

    def setup_ui(self, initial_token, initial_client_id):
        layout = QVBoxLayout()

        # Информация
        info_label = QLabel(
            "Для работы приложения необходим OAuth токен Яндекс.\n\n"
            "Как получить токен:\n"
            "1. Зарегистрируйте приложение на https://oauth.yandex.ru/\n"
            "2. Получите Client ID\n"
            "3. Используйте Client ID для получения OAuth токена\n"
            "4. Вставьте данные ниже"
        )
        info_label.setWordWrap(True)
        layout.addWidget(info_label)

        # Поле для Client ID
        layout.addWidget(QLabel("Client ID:"))
        self.client_id_input = QLineEdit()
        self.client_id_input.setPlaceholderText("Введите ваш Client ID...")
        if initial_client_id and initial_client_id != "YOUR_CLIENT_ID_HERE":
            self.client_id_input.setText(initial_client_id)
        layout.addWidget(self.client_id_input)

        # Поле для токена
        layout.addWidget(QLabel("OAuth Token:"))
        self.token_input = QLineEdit()
        self.token_input.setPlaceholderText("Введите ваш OAuth токен...")
        if initial_token and initial_token != "YOUR_OAUTH_TOKEN_HERE":
            self.token_input.setText(initial_token)
        layout.addWidget(self.token_input)

        # Кнопка помощи
        help_btn = QPushButton("❓ Как получить токен?")
        help_btn.clicked.connect(self.show_help)
        layout.addWidget(help_btn)

        # Кнопки
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self.setLayout(layout)

    def show_help(self):
        help_text = """
        📋 Инструкция по получению токена:

        1. Регистрация приложения:
           • Перейдите на https://oauth.yandex.ru/
           • Нажмите "Зарегистрировать новое приложение"
           • Заполните необходимые поля
           • В правах доступа выберите "Умный дом"
           • Сохраните и получите Client ID

        2. Получение OAuth токена:
           • Используйте Client ID для формирования URL авторизации
           • Авторизуйтесь под своим Яндекс аккаунтом
           • Разрешите доступ к Умному дому
           • Скопируйте токен из адресной строки

        3. Настройка приложения:
           • Введите Client ID и OAuth токен в поля выше
           • Или сохраните их в config.py
        """

        QMessageBox.information(self, "Помощь", help_text)

    def get_token(self):
        return self.token_input.text()

    def get_client_id(self):
        return self.client_id_input.text()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.api = None
        self.device_manager = None
        self.cards = []
        self.setup_ui()

        # Если есть конфиг, используем его, иначе показываем диалог
        if HAS_CONFIG and OAUTH_TOKEN and OAUTH_TOKEN != "YOUR_OAUTH_TOKEN_HERE":
            self.initialize_api(OAUTH_TOKEN, CLIENT_ID)
        else:
            self.show_token_dialog()

    def setup_ui(self):
        """Настройка главного окна"""
        self.setWindowTitle("Умный дом - Панель управления")
        self.setGeometry(100, 100, 1200, 800)

        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Главный layout
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # Панель заголовка
        header_layout = QHBoxLayout()

        title = QLabel("Умный дом")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        header_layout.addWidget(title)

        header_layout.addStretch()

        self.refresh_btn = QPushButton("Обновить")
        self.refresh_btn.clicked.connect(self.refresh_devices)
        header_layout.addWidget(self.refresh_btn)

        self.status_label = QLabel("Не подключено")
        header_layout.addWidget(self.status_label)

        main_layout.addLayout(header_layout)

        # Область с карточками устройств
        self.scroll_area = QScrollArea()
        self.scroll_widget = QWidget()
        self.cards_layout = QGridLayout()
        self.scroll_widget.setLayout(self.cards_layout)
        self.scroll_area.setWidget(self.scroll_widget)
        self.scroll_area.setWidgetResizable(True)

        # Создаем вкладки
        self.tabs = QTabWidget()

        # Вкладка с устройствами
        self.tabs.addTab(self.scroll_area, "📱 Устройства")

        # Вкладка с редактором дома
        self.house_editor = HouseEditor()
        self.tabs.addTab(self.house_editor, "🏠 Редактор плана")

        main_layout.addWidget(self.tabs)

        # Таймер для автообновления
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.refresh_devices)
        self.update_timer.start(30000)  # Обновление каждые 30 секунд

    def show_token_dialog(self):
        """Показать диалог ввода токена"""
        initial_token = OAUTH_TOKEN if HAS_CONFIG else ""
        initial_client_id = CLIENT_ID if HAS_CONFIG else ""

        dialog = TokenDialog(self, initial_token, initial_client_id)
        if dialog.exec():
            token = dialog.get_token()
            client_id = dialog.get_client_id()

            if token and client_id:
                self.initialize_api(token, client_id)
            else:
                QMessageBox.warning(self, "Ошибка", "Заполните все поля")
                self.show_token_dialog()
        else:
            sys.exit()

    def initialize_api(self, token, client_id=""):
        """Инициализация API"""
        try:
            self.api = YandexSmartHomeAPI(token)
            self.device_manager = DeviceManager(self.api)

            # Передаем устройства в редактор дома
            self.house_editor.set_devices(self.device_manager.devices)
            self.house_editor.api = self.api  # Передаем API для управления

            self.status_label.setText("Подключено")
            self.status_label.setStyleSheet("color: green;")
            self.refresh_devices()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось подключиться: {e}")
            self.show_token_dialog()

    def refresh_devices(self):
        """Обновить список устройств"""
        if not self.device_manager:
            return

        try:
            devices = self.device_manager.refresh_devices()
            self.update_cards(devices)

            # Обновляем устройства в редакторе дома
            if hasattr(self, 'house_editor'):
                self.house_editor.set_devices(devices)

            self.status_label.setText(f"Подключено | Устройств: {len(devices)}")
        except Exception as e:
            self.status_label.setText("Ошибка обновления")
            self.status_label.setStyleSheet("color: red;")
            print(f"Ошибка обновления: {e}")

    def update_cards(self, devices):
        """Обновить карточки устройств"""
        # Удалить старые карточки
        for card in self.cards:
            card.setParent(None)
        self.cards.clear()

        # Создать новые карточки
        for i, device in enumerate(devices):
            card = DeviceCard(device, self.api)
            card.device_updated.connect(self.on_device_updated)
            self.cards.append(card)

            # Расположение в сетке (3 колонки)
            row = i // 3
            col = i % 3
            self.cards_layout.addWidget(card, row, col)

    def on_device_updated(self):
        """Обработка обновления устройства"""
        # Можно добавить дополнительную логику при изменении состояния
        pass

def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Современный стиль

    window = MainWindow()
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
