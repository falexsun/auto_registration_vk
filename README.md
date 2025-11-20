# VK Mass Registration System

Система массовой регистрации аккаунтов ВКонтакте с использованием SMS API и прокси-серверов.

## 📁 Структура проекта

```
vk_mass_registration/
├── 📁 configs/                 # Конфигурационные файлы
│   ├── config.json            # Основные настройки программы
│   └── proxies.json           # Список прокси-серверов
├── 📁 src/                    # Исходный код
│   ├── 📁 core/               # Основные модули
│   │   ├── __init__.py
│   │   ├── sms_api.py         # Работа с SMS API
│   │   ├── proxy_manager.py   # Управление прокси
│   │   └── vk_registrator.py  # Логика регистрации ВК
│   ├── 📁 utils/              # Вспомогательные модули
│   │   ├── __init__.py
│   │   ├── logger.py          # Логирование
│   │   └── helpers.py         # Вспомогательные функции
│   └── mass_registration.py   # Основная система регистрации
├── 📁 data/                   # Данные и результаты
│   ├── registered_accounts.csv # Зарегистрированные аккаунты
│   ├── registration_stats.json # Статистика регистрации
│   └── backup/                # Резервные копии
├── 📁 logs/                   # Логи работы
│   ├── app.log               # Основной лог
│   └── errors.log            # Лог ошибок
├── 📁 screenshots/            # Скриншоты для отладки
├── 📁 temp/                   # Временные файлы
├── requirements.txt           # Зависимости Python
├── main.py                   # Точка входа
└── README.md                 # Документация
```

## 🚀 Установка

1. Клонируйте репозиторий:
```bash
git clone <repository-url>
cd vk_mass_registration
```

2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Настройте конфигурационные файлы:
   - `configs/config.json` - основные настройки
   - `configs/proxies.json` - список прокси-серверов

## 💻 Использование

Запустите программу:
```bash
python main.py
```

## 📝 Конфигурация

### config.json
```json
{
    "registration_count": 10,
    "delay_between_registrations": 30,
    "sms_api_key": "your_api_key_here"
}
```

### proxies.json
```json
{
    "proxies": [
        {
            "protocol": "http",
            "host": "proxy.example.com",
            "port": "8080",
            "username": "user",
            "password": "pass"
        }
    ]
}
```

## ⚠️ Предупреждение

Данный проект предназначен только для образовательных целей. Массовая регистрация аккаунтов может нарушать условия использования ВКонтакте.

## 📄 Лицензия

MIT License
