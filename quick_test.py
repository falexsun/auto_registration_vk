"""
Быстрые тесты для проверки основных функций без длительных операций.
Используйте этот файл для быстрой проверки после внесения изменений.
"""

import sys
from config import Config, APP_CONFIG
from sms_service import SMSFastService
from proxy_manager import ProxyManager
from vk_registrator import VKRegistrator


def test_config():
    """Быстрая проверка конфигурации"""
    print("🔧 Тест конфигурации...")
    assert APP_CONFIG is not None, "Конфигурация не загружена"
    assert 'total_accounts' in APP_CONFIG, "Отсутствует total_accounts"
    assert 'max_workers' in APP_CONFIG, "Отсутствует max_workers"
    print(f"   ✅ Конфигурация OK (аккаунтов: {APP_CONFIG['total_accounts']}, потоков: {APP_CONFIG['max_workers']})")


def test_sms_service():
    """Быстрая проверка SMS сервиса"""
    print("📱 Тест SMS сервиса...")
    
    if not Config.SMSFAST_API_KEY or Config.SMSFAST_API_KEY == 'ваш_ключ_от_smsfast_здесь':
        print("   ⚠️  API ключ не установлен - тест пропущен")
        return
    
    sms_service = SMSFastService(Config.SMSFAST_API_KEY)
    
    try:
        balance = sms_service.get_balance()
        print(f"   ✅ SMS API подключен (баланс: {balance} руб.)")
        
        if balance < 20:
            print(f"   ⚠️  Низкий баланс: {balance} руб.")
    except Exception as e:
        print(f"   ❌ Ошибка подключения к SMS API: {e}")
        raise


def test_proxy_manager():
    """Быстрая проверка менеджера прокси"""
    print("🔗 Тест менеджера прокси...")
    proxy_manager = ProxyManager()
    count = proxy_manager.get_proxy_count()
    
    if count > 0:
        proxy = proxy_manager.get_random_proxy()
        print(f"   ✅ Прокси загружены ({count} шт.)")
    else:
        print(f"   ⚠️  Прокси не настроены (работа без прокси)")


def test_vk_registrator():
    """Быстрая проверка регистратора"""
    print("🎭 Тест VK регистратора...")
    
    api_key = Config.SMSFAST_API_KEY or "test_key"
    sms_service = SMSFastService(api_key)
    proxy_manager = ProxyManager()
    
    registrator = VKRegistrator(sms_service, proxy_manager)
    
    # Тест генерации данных
    first_name, last_name = registrator._generate_name()
    password = registrator._generate_password()
    
    assert len(first_name) > 0, "Имя не сгенерировано"
    assert len(last_name) > 0, "Фамилия не сгенерирована"
    assert len(password) >= 12, "Пароль слишком короткий"
    
    print(f"   ✅ Генерация данных работает ({first_name} {last_name})")


def main():
    """Запуск быстрых тестов"""
    print("\n" + "="*60)
    print("🚀 БЫСТРАЯ ПРОВЕРКА СИСТЕМЫ")
    print("="*60 + "\n")
    
    tests = [
        ("Конфигурация", test_config),
        ("SMS Сервис", test_sms_service),
        ("Менеджер прокси", test_proxy_manager),
        ("VK Регистратор", test_vk_registrator)
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            test_func()
            passed += 1
        except Exception as e:
            print(f"   ❌ Ошибка в тесте '{test_name}': {e}")
            failed += 1
    
    print("\n" + "="*60)
    print(f"📊 Результаты: ✅ {passed} пройдено, ❌ {failed} провалено")
    print("="*60 + "\n")
    
    if failed == 0:
        print("✅ Все быстрые тесты пройдены! Система готова к работе.\n")
        return 0
    else:
        print("❌ Обнаружены ошибки. Проверьте настройки.\n")
        return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n⚠️  Тестирование прервано\n")
        sys.exit(130)
