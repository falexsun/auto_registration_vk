import requests
import time
import logging
from typing import Optional, Tuple

class SMSFastService:
    """
    Сервис для работы с SMSFast API
    Отвечает за получение номеров и SMS кодов
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://smsfastapi.com/stubs/handler_api.php"
        self.logger = logging.getLogger('sms_service')
    
    def _make_request(self, params: dict) -> str:
        """Выполнить запрос к API"""
        try:
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            self.logger.error(f"Ошибка запроса к SMS API: {e}")
            raise
    
    def get_balance(self) -> float:
        """Получить баланс аккаунта"""
        params = {'api_key': self.api_key, 'action': 'getBalance'}
        response = self._make_request(params)
        
        if response.startswith('ACCESS_BALANCE:'):
            balance = float(response.split(':')[1])
            self.logger.info(f"Баланс SMS сервиса: {balance} руб.")
            return balance
        else:
            raise Exception(f"Ошибка получения баланса: {response}")
    
    def get_number(self, service: str = 'vk', country: int = 0) -> Tuple[int, str]:
        """Заказать номер для активации"""
        params = {
            'api_key': self.api_key,
            'action': 'getNumber',
            'service': service,
            'country': country
        }
        
        response = self._make_request(params)
        
        if response.startswith('ACCESS_NUMBER:'):
            parts = response.split(':')
            activation_id = int(parts[1])
            phone_number = parts[2]
            self.logger.info(f"Получен номер: {phone_number} (ID: {activation_id})")
            return activation_id, phone_number
        else:
            raise Exception(f"Ошибка получения номера: {response}")
    
    def set_status(self, activation_id: int, status: int):
        """Изменить статус активации"""
        params = {
            'api_key': self.api_key,
            'action': 'setStatus',
            'id': activation_id,
            'status': status
        }
        self._make_request(params)
        
        status_names = {8: 'отменена', 3: 'запрошена SMS', 6: 'подтверждена'}
        self.logger.debug(f"Статус активации {activation_id}: {status_names.get(status, status)}")
    
    def get_status(self, activation_id: int) -> str:
        """Получить статус активации"""
        params = {
            'api_key': self.api_key,
            'action': 'getStatus',
            'id': activation_id
        }
        return self._make_request(params)
    
    def wait_for_sms_code(self, activation_id: int, timeout: int = 180) -> Optional[str]:
        """
        Ожидать получение SMS кода
        
        Args:
            activation_id: ID активации
            timeout: время ожидания в секундах
        
        Returns:
            Код из SMS или None при таймауте
        """
        self.logger.info(f"Ожидание SMS для активации {activation_id}...")
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            status = self.get_status(activation_id)
            
            if status.startswith('STATUS_OK:'):
                code = status.split(':')[1]
                self.logger.info(f"Получен SMS код: {code}")
                return code
            elif status == 'STATUS_CANCEL':
                raise Exception("Активация отменена")
            elif status == 'STATUS_WAIT_CODE':
                # Ожидаем код
                time.sleep(5)
            else:
                self.logger.warning(f"Неизвестный статус: {status}")
                time.sleep(5)
        
        self.logger.error(f"Таймаут ожидания SMS для активации {activation_id}")
        return None