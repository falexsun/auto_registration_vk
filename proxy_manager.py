import os
import random
import logging
from typing import List, Optional

class ProxyManager:
    """
    Менеджер прокси-серверов
    Обеспечивает ротацию и управление прокси
    """
    
    def __init__(self, proxy_file: str = "proxies.txt"):
        self.proxy_file = proxy_file
        self.logger = logging.getLogger('proxy_manager')
        self.proxies = self._load_proxies()
    
    def _load_proxies(self) -> List[str]:
        """Загрузить прокси из файла"""
        if not os.path.exists(self.proxy_file):
            self._create_example_file()
            return []
        
        with open(self.proxy_file, 'r', encoding='utf-8') as f:
            proxies = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        
        self.logger.info(f"Загружено прокси: {len(proxies)}")
        return proxies
    
    def _create_example_file(self):
        """Создать пример файла с прокси"""
        example_content = """# Файл прокси-серверов
# Формат: протокол://логин:пароль@хост:порт
# Или: протокол://хост:порт (если без авторизации)

http://username:password@proxy1.example.com:8080
http://username:password@proxy2.example.com:3128
https://user:pass@proxy3.example.com:8080

# Удалите эти примеры и добавьте свои реальные прокси
"""
        with open(self.proxy_file, 'w', encoding='utf-8') as f:
            f.write(example_content)
        
        self.logger.info(f"Создан пример файла: {self.proxy_file}")
    
    def get_random_proxy(self) -> Optional[str]:
        """Получить случайный прокси из списка"""
        if not self.proxies:
            self.logger.warning("Список прокси пуст. Работа без прокси.")
            return None
        
        proxy = random.choice(self.proxies)
        self.logger.debug(f"Используется прокси: {proxy}")
        return proxy
    
    def get_proxy_count(self) -> int:
        """Получить количество доступных прокси"""
        return len(self.proxies)