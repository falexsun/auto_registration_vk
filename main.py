import logging
import time
import random
import csv
import os
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Any

from config import Config, APP_CONFIG
from sms_service import SMSFastService
from proxy_manager import ProxyManager
from vk_registrator import VKRegistrator

def setup_logging():
    """Настройка логирования"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('registration.log', encoding='utf-8')
        ]
    )

def save_account_result(account_data: Dict[str, Any]):
    """Сохранить результат регистрации в CSV"""
    file_exists = os.path.isfile('accounts.csv')
    
    with open('accounts.csv', 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(['Timestamp', 'Phone', 'Password', 'First Name', 'Last Name', 'Status'])
        
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        status = 'success' if account_data['success'] else 'failed'
        
        if account_data['success']:
            writer.writerow([
                timestamp,
                account_data['phone'],
                account_data['password'],
                account_data['first_name'],
                account_data['last_name'],
                status
            ])
        else:
            writer.writerow([
                timestamp,
                'N/A',
                'N/A',
                'N/A',
                'N/A',
                f"failed: {account_data.get('error', 'unknown error')}"
            ])

def worker(registrator: VKRegistrator, account_number: int, stats: Dict[str, int]) -> Dict[str, Any]:
    """Рабочая функция для регистрации одного аккаунта"""
    logger = logging.getLogger('worker')
    
    try:
        # Случайная задержка перед началом
        time.sleep(random.uniform(1, 10))
        
        logger.info(f"🚀 Запуск регистрации аккаунта #{account_number}")
        
        result = registrator.register_account(account_number)
        
        if result['success']:
            stats['successful'] += 1
            logger.info(f"✅ Успех #{account_number}: {result['phone']}")
        else:
            stats['failed'] += 1
            logger.error(f"❌ Ошибка #{account_number}: {result.get('error', 'Unknown error')}")
        
        # Сохраняем результат
        save_account_result(result)
        
        return result
        
    except Exception as e:
        stats['failed'] += 1
        logger.error(f"💥 Критическая ошибка #{account_number}: {e}")
        return {'success': False, 'error': str(e)}

def print_statistics(stats: Dict[str, int], start_time: float):
    """Вывести статистику регистрации"""
    elapsed_time = time.time() - start_time
    total_attempts = stats['successful'] + stats['failed']
    
    if total_attempts > 0:
        success_rate = (stats['successful'] / total_attempts) * 100
        speed = total_attempts / (elapsed_time / 60)  # аккаунтов в минуту
    else:
        success_rate = 0
        speed = 0
    
    print(f"\n{'='*50}")
    print("📊 СТАТИСТИКА РЕГИСТРАЦИИ")
    print(f"{'='*50}")
    print(f"✅ Успешно:      {stats['successful']}")
    print(f"❌ Неудачно:     {stats['failed']}")
    print(f"📈 Успешность:   {success_rate:.1f}%")
    print(f"⏱️  Время работы: {elapsed_time/60:.1f} мин")
    print(f"🚀 Скорость:     {speed:.2f} акк/мин")
    print(f"{'='*50}")

def main():
    """Основная функция запуска"""
    print("🚀 Запуск системы массовой регистрации ВКонтакте")
    print("=" * 50)
    
    # Настройка логирования
    setup_logging()
    logger = logging.getLogger('main')
    
    # Инициализация сервисов
    try:
        api_key = Config.SMSFAST_API_KEY
        if not api_key:
            logger.error("❌ API ключ SMS сервиса не настроен!")
            return
        
        sms_service = SMSFastService(api_key)
        proxy_manager = ProxyManager()
        registrator = VKRegistrator(sms_service, proxy_manager)
    except Exception as e:
        logger.error(f"Ошибка инициализации сервисов: {e}")
        return
    
    # Проверка баланса
    try:
        balance = sms_service.get_balance()
        estimated_cost = APP_CONFIG['total_accounts'] * 15  # Примерная стоимость
        
        print(f"💰 Баланс SMS сервиса: {balance} руб.")
        
        if balance < estimated_cost:
            print(f"⚠️  Внимание: баланса может не хватить на {APP_CONFIG['total_accounts']} аккаунтов")
            print(f"💡 Рекомендуемый баланс: {estimated_cost} руб.")
    except Exception as e:
        logger.error(f"Ошибка проверки баланса: {e}")
        return
    
    # Информация о прокси
    proxy_count = proxy_manager.get_proxy_count()
    if proxy_count > 0:
        print(f"🔗 Используется прокси: {proxy_count} шт")
    else:
        print("⚠️  Прокси не настроены, работа без прокси")
    
    print(f"🎯 Цель: {APP_CONFIG['total_accounts']} аккаунтов")
    print(f"⚙️  Параллельных процессов: {APP_CONFIG['max_workers']}")
    print("=" * 50)
    
    # Статистика
    stats = {
        'successful': 0,
        'failed': 0
    }
    
    start_time = time.time()
    
    # Запуск массовой регистрации
    try:
        with ThreadPoolExecutor(max_workers=APP_CONFIG['max_workers']) as executor:
            # Создаем задачи для всех аккаунтов
            futures = {
                executor.submit(worker, registrator, i, stats): i 
                for i in range(1, APP_CONFIG['total_accounts'] + 1)
            }
            
            # Обрабатываем завершенные задачи
            completed = 0
            for future in as_completed(futures):
                account_num = futures[future]
                try:
                    future.result()
                    completed += 1
                    
                    # Вывод прогресса каждые 10 аккаунтов
                    if completed % 10 == 0:
                        print_statistics(stats, start_time)
                        
                    # Пауза между аккаунтами (для равномерной нагрузки)
                    if completed < APP_CONFIG['total_accounts']:
                        delay = random.randint(
                            APP_CONFIG['delays']['min_delay'],
                            APP_CONFIG['delays']['max_delay']
                        )
                        logger.info(f"⏸️  Пауза {delay} сек перед следующим аккаунтом...")
                        time.sleep(delay)
                        
                except Exception as e:
                    logger.error(f"Ошибка в задаче #{account_num}: {e}")
                    completed += 1
        
        # Финальная статистика
        print_statistics(stats, start_time)
        logger.info("🎉 Массовая регистрация завершена!")
        
    except KeyboardInterrupt:
        print("\n⏹️  Программа остановлена пользователем")
        print_statistics(stats, start_time)
    except Exception as e:
        logger.error(f"💥 Критическая ошибка: {e}")
        print_statistics(stats, start_time)

if __name__ == "__main__":
    main()