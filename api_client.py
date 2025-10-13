import requests
import json
from typing import Dict, List, Optional

class YandexSmartHomeAPI:
    def __init__(self, token: str):
        self.base_url = "https://api.iot.yandex.net/v1.0"
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        self.token = token

    def get_devices(self) -> Dict:
        """Получить список всех устройств"""
        try:
            response = requests.get(
                f"{self.base_url}/user/info",
                headers=self.headers
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Ошибка получения устройств: {e}")
            return {}

    def send_command(self, device_id: str, actions: List[Dict]) -> bool:
        """Отправить команду устройству"""
        try:
            payload = {
                "devices": [{
                    "id": device_id,
                    "actions": actions
                }]
            }

            response = requests.post(
                f"{self.base_url}/devices/actions",
                headers=self.headers,
                json=payload
            )
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Ошибка отправки команды: {e}")
            return False

    def turn_on(self, device_id: str) -> bool:
        """Включить устройство"""
        return self.send_command(device_id, [{
            "type": "devices.capabilities.on_off",
            "state": {"instance": "on", "value": True}
        }])

    def turn_off(self, device_id: str) -> bool:
        """Выключить устройство"""
        return self.send_command(device_id, [{
            "type": "devices.capabilities.on_off",
            "state": {"instance": "on", "value": False}
        }])

    def set_brightness(self, device_id: str, brightness: int) -> bool:
        """Установить яркость"""
        return self.send_command(device_id, [{
            "type": "devices.capabilities.range",
            "state": {"instance": "brightness", "value": brightness}
        }])

    def set_color_temperature(self, device_id: str, temperature: int) -> bool:
        """Установить цветовую температуру"""
        return self.send_command(device_id, [{
            "type": "devices.capabilities.color_setting",
            "state": {"instance": "temperature_k", "value": temperature}
        }])

    def get_device_info(self, device_id: str) -> Optional[Dict]:
        """Получить информацию о конкретном устройстве"""
        try:
            devices_data = self.get_devices()
            for device in devices_data.get('devices', []):
                if device['id'] == device_id:
                    return device
            return None
        except Exception as e:
            print(f"Ошибка получения информации об устройстве: {e}")
            return None
