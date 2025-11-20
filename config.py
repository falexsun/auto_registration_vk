import os
import json
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

class Config:
    """Конфигурация приложения"""
    
    # API ключи из .env
    SMSFAST_API_KEY = os.getenv('SMSFAST_API_KEY')
    
    # Проверка обязательных переменных
    @classmethod
    def validate(cls):
        if not cls.SMSFAST_API_KEY or cls.SMSFAST_API_KEY == 'ваш_ключ_от_smsfast_здесь':
            raise ValueError("❌ Не установлен SMSFAST_API_KEY в файле .env")
    
    @classmethod
    def load_json_config(cls, config_file: str = "configs/config.json"):
        """Загрузить конфигурацию из JSON файла"""
        if not os.path.exists(config_file):
            cls.create_default_config(config_file)
        
        with open(config_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    @classmethod
    def create_default_config(cls, config_file: str = "configs/config.json"):
        """Создать конфигурационный файл по умолчанию"""
        default_config = {
            "total_accounts": 1000,
            "max_workers": 2,
            "delays": {
                "min_delay": 60,
                "max_delay": 180
            },
            "timeouts": {
                "sms_timeout": 180,
                "page_timeout": 30
            },
            "browser": {
                "headless": False,
                "window_width": 1920,
                "window_height": 1080
            }
        }
        
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Создан конфиг файл: {config_file}")

# Автоматическая загрузка конфигурации
try:
    APP_CONFIG = Config.load_json_config()
    Config.validate()
except Exception as e:
    print(f"❌ Ошибка загрузки конфигурации: {e}")
    exit(1)