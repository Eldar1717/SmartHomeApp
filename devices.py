from dataclasses import dataclass
from typing import List, Dict, Optional
import enum

class DeviceType(enum.Enum):
    LIGHT = "devices.types.light"
    SOCKET = "devices.types.switch"
    SENSOR = "devices.types.sensor"
    THERMOSTAT = "devices.types.thermostat"
    CURTAIN = "devices.types.openable.curtain"
    HUMIDIFIER = "devices.types.humidifier"
    PURIFIER = "devices.types.purifier"
    CAMERA = "devices.types.camera"
    COOKING = "devices.types.cooking"
    PET_DRINKING_FOUNTAIN = "devices.types.pet_drinking_fountain"
    PET_FEEDER = "devices.types.pet_feeder"
    VACUUM_CLEANER = "devices.types.vacuum_cleaner"
    # Медиа устройства
    SMART_SPEAKER = "devices.types.smart_speaker"
    SMART_DISPLAY = "devices.types.smart_display"
    TV = "devices.types.media_device.tv"
    RECEIVER = "devices.types.media_device.receiver"
    # Специфичные Яндекс устройства
    YANDEX_STATION = "devices.types.smart_speaker.yandex.station"
    YANDEX_STATION_MINI = "devices.types.smart_speaker.yandex.station.mini"
    YANDEX_STATION_MICRO = "devices.types.smart_speaker.yandex.station.micro"
    YANDEX_STATION_LITE = "devices.types.smart_speaker.yandex.station.lite"
    YANDEX_STATION_MIDI = "devices.types.smart_speaker.yandex.station.midi"
    YANDEX_STATION_MAX = "devices.types.smart_speaker.yandex.station.max"
    YANDEX_STATION_DUAL = "devices.types.smart_speaker.yandex.station_2"
    # Другие устройства
    OTHER = "other"

@dataclass
class Device:
    id: str
    name: str
    type: DeviceType
    original_type: str  # Сохраняем оригинальный тип из API
    room: str
    is_online: bool = True
    capabilities: List[Dict] = None
    properties: List[Dict] = None
    quasar_info: Dict = None

    def __post_init__(self):
        if self.capabilities is None:
            self.capabilities = []
        if self.properties is None:
            self.properties = []
        if self.quasar_info is None:
            self.quasar_info = {}

    def has_capability(self, capability_type: str) -> bool:
        """Проверить поддержку capability"""
        return any(cap['type'] == capability_type for cap in self.capabilities)

    def get_state(self, capability_type: str, instance: str = None):
        """Получить текущее состояние"""
        for cap in self.capabilities:
            if cap['type'] == capability_type:
                if not instance or cap.get('state', {}).get('instance') == instance:
                    return cap.get('state', {}).get('value')
        return None

    def is_on(self) -> bool:
        """Проверить включено ли устройство"""
        return self.get_state('devices.capabilities.on_off', 'on') or False

    def get_icon_name(self) -> str:
        """Получить имя иконки для устройства"""
        icon_map = {
            DeviceType.LIGHT: "💡",
            DeviceType.SOCKET: "🔌",
            DeviceType.SMART_SPEAKER: "🎵",
            DeviceType.YANDEX_STATION: "🎵",
            DeviceType.YANDEX_STATION_MINI: "🎵",
            DeviceType.YANDEX_STATION_MICRO: "🎵",
            DeviceType.YANDEX_STATION_LITE: "🎵",
            DeviceType.YANDEX_STATION_MIDI: "🎵",
            DeviceType.YANDEX_STATION_MAX: "🎵",
            DeviceType.YANDEX_STATION_DUAL: "🎵",
            DeviceType.TV: "📺",
            DeviceType.VACUUM_CLEANER: "🤖",
            DeviceType.THERMOSTAT: "🌡️",
            DeviceType.CURTAIN: "🪟",
            DeviceType.CAMERA: "📷",
        }
        return icon_map.get(self.type, "⚙️")

class DeviceManager:
    def __init__(self, api):
        self.api = api
        self.devices: List[Device] = []

    def refresh_devices(self):
        """Обновить список устройств"""
        data = self.api.get_devices()
        self.devices = self._parse_devices(data)
        return self.devices

    def _parse_devices(self, data: Dict) -> List[Device]:
        """Парсинг устройств из ответа API"""
        devices = []

        if 'devices' not in data:
            return devices

        for device_data in data['devices']:
            try:
                # Получаем название комнаты
                room_name = "Неизвестно"
                for room in data.get('rooms', []):
                    if room['id'] == device_data.get('room'):
                        room_name = room['name']
                        break

                # Определяем тип устройства
                original_type = device_data['type']
                device_type = self._map_device_type(original_type)

                device = Device(
                    id=device_data['id'],
                    name=device_data['name'],
                    type=device_type,
                    original_type=original_type,
                    room=room_name,
                    capabilities=device_data.get('capabilities', []),
                    properties=device_data.get('properties', []),
                    quasar_info=device_data.get('quasar_info', {})
                )
                devices.append(device)
            except Exception as e:
                print(f"Ошибка парсинга устройства {device_data.get('name')}: {e}")
                print(f"Тип устройства: {device_data.get('type')}")

        return devices

    def _map_device_type(self, original_type: str) -> DeviceType:
        """Сопоставление оригинального типа с нашим enum"""
        type_mapping = {
            # Основные типы
            "devices.types.light": DeviceType.LIGHT,
            "devices.types.switch": DeviceType.SOCKET,
            "devices.types.sensor": DeviceType.SENSOR,
            "devices.types.thermostat": DeviceType.THERMOSTAT,
            "devices.types.openable.curtain": DeviceType.CURTAIN,
            "devices.types.humidifier": DeviceType.HUMIDIFIER,
            "devices.types.purifier": DeviceType.PURIFIER,
            "devices.types.camera": DeviceType.CAMERA,
            "devices.types.cooking": DeviceType.COOKING,
            "devices.types.pet_drinking_fountain": DeviceType.PET_DRINKING_FOUNTAIN,
            "devices.types.pet_feeder": DeviceType.PET_FEEDER,
            "devices.types.vacuum_cleaner": DeviceType.VACUUM_CLEANER,
            # Медиа устройства
            "devices.types.smart_speaker": DeviceType.SMART_SPEAKER,
            "devices.types.smart_display": DeviceType.SMART_DISPLAY,
            "devices.types.media_device.tv": DeviceType.TV,
            "devices.types.media_device.receiver": DeviceType.RECEIVER,
            # Яндекс станции
            "devices.types.smart_speaker.yandex.station": DeviceType.YANDEX_STATION,
            "devices.types.smart_speaker.yandex.station.mini": DeviceType.YANDEX_STATION_MINI,
            "devices.types.smart_speaker.yandex.station.micro": DeviceType.YANDEX_STATION_MICRO,
            "devices.types.smart_speaker.yandex.station.lite": DeviceType.YANDEX_STATION_LITE,
            "devices.types.smart_speaker.yandex.station.midi": DeviceType.YANDEX_STATION_MIDI,
            "devices.types.smart_speaker.yandex.station.max": DeviceType.YANDEX_STATION_MAX,
            "devices.types.smart_speaker.yandex.station_2": DeviceType.YANDEX_STATION_DUAL,
        }

        return type_mapping.get(original_type, DeviceType.OTHER)
