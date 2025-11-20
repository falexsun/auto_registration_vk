"""
Комплексная система тестирования всех компонентов проекта.
Проверяет подключения к API, работу функций, конфигурацию и зависимости.
"""

import sys
import os
import logging
from datetime import datetime
from typing import Dict, Tuple, Any
import time

# Цвета для вывода в консоль
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_header(text: str):
    """Красивый заголовок"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text.center(60)}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}\n")

def print_success(text: str):
    """Успешное сообщение"""
    print(f"{Colors.GREEN}✅ {text}{Colors.RESET}")

def print_error(text: str):
    """Сообщение об ошибке"""
    print(f"{Colors.RED}❌ {text}{Colors.RESET}")

def print_warning(text: str):
    """Предупреждение"""
    print(f"{Colors.YELLOW}⚠️  {text}{Colors.RESET}")

def print_info(text: str):
    """Информационное сообщение"""
    print(f"{Colors.BLUE}ℹ️  {text}{Colors.RESET}")


class SystemTester:
    """Класс для комплексного тестирования системы"""
    
    def __init__(self):
        self.results = {
            'passed': 0,
            'failed': 0,
            'warnings': 0
        }
        self.start_time = time.time()
    
    def test_imports(self) -> bool:
        """Тест 1: Проверка импортов всех необходимых библиотек"""
        print_header("ТЕСТ 1: Проверка зависимостей")
        
        required_packages = {
            'selenium': 'selenium',
            'undetected_chromedriver': 'undetected-chromedriver',
            'requests': 'requests',
            'dotenv': 'python-dotenv'
        }
        
        all_ok = True
        for module_name, package_name in required_packages.items():
            try:
                __import__(module_name)
                print_success(f"Пакет {package_name} установлен")
            except ImportError:
                print_error(f"Пакет {package_name} не установлен!")
                print_info(f"Установите: pip install {package_name}")
                all_ok = False
                self.results['failed'] += 1
        
        if all_ok:
            self.results['passed'] += 1
        
        return all_ok
    
    def test_config_files(self) -> bool:
        """Тест 2: Проверка конфигурационных файлов"""
        print_header("ТЕСТ 2: Проверка конфигурационных файлов")
        
        required_files = {
            '.env': 'Файл с API ключами',
            'configs/config.json': 'Основная конфигурация',
            'configs/proxies.json': 'Конфигурация прокси'
        }
        
        all_ok = True
        for file_path, description in required_files.items():
            if os.path.exists(file_path):
                print_success(f"{description}: {file_path}")
            else:
                print_error(f"{description} не найден: {file_path}")
                all_ok = False
                self.results['failed'] += 1
        
        if all_ok:
            self.results['passed'] += 1
        
        return all_ok
    
    def test_directories(self) -> bool:
        """Тест 3: Проверка структуры директорий"""
        print_header("ТЕСТ 3: Проверка структуры директорий")
        
        required_dirs = [
            'configs',
            'data',
            'data/backup',
            'logs',
            'screenshots',
            'temp'
        ]
        
        all_ok = True
        for dir_path in required_dirs:
            if os.path.exists(dir_path):
                print_success(f"Директория существует: {dir_path}")
            else:
                print_warning(f"Директория не найдена: {dir_path}")
                try:
                    os.makedirs(dir_path, exist_ok=True)
                    print_info(f"Создана директория: {dir_path}")
                except Exception as e:
                    print_error(f"Не удалось создать {dir_path}: {e}")
                    all_ok = False
                    self.results['failed'] += 1
        
        if all_ok:
            self.results['passed'] += 1
        else:
            self.results['warnings'] += 1
        
        return all_ok
    
    def test_config_loading(self) -> Tuple[bool, Any]:
        """Тест 4: Проверка загрузки конфигурации"""
        print_header("ТЕСТ 4: Загрузка конфигурации")
        
        try:
            from config import Config, APP_CONFIG
            
            print_success("Модуль config импортирован")
            print_info(f"Всего аккаунтов: {APP_CONFIG.get('total_accounts', 'N/A')}")
            print_info(f"Параллельных потоков: {APP_CONFIG.get('max_workers', 'N/A')}")
            print_info(f"Минимальная задержка: {APP_CONFIG.get('delays', {}).get('min_delay', 'N/A')} сек")
            print_info(f"Максимальная задержка: {APP_CONFIG.get('delays', {}).get('max_delay', 'N/A')} сек")
            
            # Проверка API ключа
            if Config.SMSFAST_API_KEY and Config.SMSFAST_API_KEY != 'ваш_ключ_от_smsfast_здесь':
                print_success(f"API ключ установлен (длина: {len(Config.SMSFAST_API_KEY)} символов)")
            else:
                print_warning("API ключ не установлен или используется пример!")
                print_info("Установите реальный ключ в файле .env")
                self.results['warnings'] += 1
            
            self.results['passed'] += 1
            return True, APP_CONFIG
            
        except Exception as e:
            print_error(f"Ошибка загрузки конфигурации: {e}")
            self.results['failed'] += 1
            return False, None
    
    def test_sms_service(self) -> bool:
        """Тест 5: Проверка подключения к SMS API"""
        print_header("ТЕСТ 5: Проверка SMS сервиса")
        
        try:
            from sms_service import SMSFastService
            from config import Config
            
            print_success("Модуль sms_service импортирован")
            
            if not Config.SMSFAST_API_KEY or Config.SMSFAST_API_KEY == 'ваш_ключ_от_smsfast_здесь':
                print_warning("API ключ не установлен - пропускаем проверку баланса")
                self.results['warnings'] += 1
                return True
            
            # Создаем сервис
            sms_service = SMSFastService(Config.SMSFAST_API_KEY)
            print_success("SMS сервис инициализирован")
            
            # Проверяем баланс
            print_info("Проверка баланса...")
            try:
                balance = sms_service.get_balance()
                print_success(f"Подключение к SMS API успешно! Баланс: {balance} руб.")
                
                if balance < 20:
                    print_warning(f"Низкий баланс: {balance} руб. Рекомендуется пополнить.")
                    self.results['warnings'] += 1
                
                self.results['passed'] += 1
                return True
                
            except Exception as e:
                print_error(f"Ошибка проверки баланса: {e}")
                print_info("Проверьте правильность API ключа")
                self.results['failed'] += 1
                return False
                
        except Exception as e:
            print_error(f"Ошибка при работе с SMS сервисом: {e}")
            self.results['failed'] += 1
            return False
    
    def test_proxy_manager(self) -> bool:
        """Тест 6: Проверка менеджера прокси"""
        print_header("ТЕСТ 6: Проверка менеджера прокси")
        
        try:
            from proxy_manager import ProxyManager
            
            print_success("Модуль proxy_manager импортирован")
            
            # Создаем менеджер
            proxy_manager = ProxyManager()
            print_success("Менеджер прокси инициализирован")
            
            # Проверяем количество прокси
            proxy_count = proxy_manager.get_proxy_count()
            print_info(f"Загружено прокси: {proxy_count}")
            
            if proxy_count == 0:
                print_warning("Прокси не настроены - работа будет без прокси")
                print_info("Для добавления прокси отредактируйте файл proxies.txt")
                self.results['warnings'] += 1
            else:
                # Проверяем получение случайного прокси
                random_proxy = proxy_manager.get_random_proxy()
                if random_proxy:
                    print_success(f"Получен случайный прокси: {random_proxy[:50]}...")
                else:
                    print_warning("Не удалось получить прокси")
            
            self.results['passed'] += 1
            return True
            
        except Exception as e:
            print_error(f"Ошибка при работе с менеджером прокси: {e}")
            self.results['failed'] += 1
            return False
    
    def test_vk_registrator(self) -> bool:
        """Тест 7: Проверка модуля регистрации ВК"""
        print_header("ТЕСТ 7: Проверка модуля VK регистратора")
        
        try:
            from vk_registrator import VKRegistrator
            
            print_success("Модуль vk_registrator импортирован")
            
            # Проверяем вспомогательные функции
            from sms_service import SMSFastService
            from proxy_manager import ProxyManager
            from config import Config
            
            api_key = Config.SMSFAST_API_KEY or "test_key"
            sms_service = SMSFastService(api_key)
            proxy_manager = ProxyManager()
            
            registrator = VKRegistrator(sms_service, proxy_manager)
            print_success("VK регистратор инициализирован")
            
            # Тестируем генерацию данных
            first_name, last_name = registrator._generate_name()
            print_info(f"Тест генерации имени: {first_name} {last_name}")
            
            password = registrator._generate_password()
            print_info(f"Тест генерации пароля: {'*' * len(password)} (длина: {len(password)})")
            
            if len(password) >= 12:
                print_success("Генерация надежного пароля работает")
            else:
                print_warning("Пароль слишком короткий")
                self.results['warnings'] += 1
            
            self.results['passed'] += 1
            return True
            
        except Exception as e:
            print_error(f"Ошибка при проверке VK регистратора: {e}")
            self.results['failed'] += 1
            return False
    
    def test_selenium_driver(self) -> bool:
        """Тест 8: Проверка Selenium и ChromeDriver"""
        print_header("ТЕСТ 8: Проверка Selenium и ChromeDriver")
        
        try:
            import undetected_chromedriver as uc
            from selenium import webdriver
            
            print_success("Selenium и undetected-chromedriver импортированы")
            
            print_warning("Быстрая проверка ChromeDriver (может занять несколько секунд)...")
            
            try:
                # Пытаемся создать минимальный драйвер
                options = uc.ChromeOptions()
                options.add_argument("--headless")
                options.add_argument("--no-sandbox")
                options.add_argument("--disable-dev-shm-usage")
                
                driver = uc.Chrome(options=options)
                print_success("ChromeDriver запущен успешно!")
                
                # Тестируем базовую навигацию
                driver.get("https://www.google.com")
                print_success("Тест навигации прошел успешно")
                
                driver.quit()
                print_success("ChromeDriver корректно закрыт")
                
                self.results['passed'] += 1
                return True
                
            except Exception as e:
                print_error(f"Ошибка при запуске ChromeDriver: {e}")
                print_info("Убедитесь, что Chrome установлен на вашем компьютере")
                print_info("undetected-chromedriver должен автоматически скачать нужную версию")
                self.results['failed'] += 1
                return False
                
        except Exception as e:
            print_error(f"Ошибка импорта Selenium: {e}")
            self.results['failed'] += 1
            return False
    
    def test_logging_system(self) -> bool:
        """Тест 9: Проверка системы логирования"""
        print_header("ТЕСТ 9: Проверка системы логирования")
        
        try:
            # Проверяем возможность записи в логи
            log_file = "logs/test.log"
            
            # Создаем тестовый логгер
            test_logger = logging.getLogger('test_logger')
            test_logger.setLevel(logging.DEBUG)
            
            if not os.path.exists('logs'):
                os.makedirs('logs')
            
            handler = logging.FileHandler(log_file, encoding='utf-8')
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            test_logger.addHandler(handler)
            
            # Записываем тестовое сообщение
            test_message = f"Тестовое сообщение - {datetime.now()}"
            test_logger.info(test_message)
            
            print_success("Логгер создан и настроен")
            
            # Проверяем, что файл создан
            if os.path.exists(log_file):
                print_success(f"Лог файл создан: {log_file}")
                
                # Проверяем содержимое
                with open(log_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if test_message in content:
                        print_success("Запись в лог файл работает корректно")
                    else:
                        print_warning("Проблема с записью в лог файл")
                        self.results['warnings'] += 1
            else:
                print_error("Лог файл не был создан")
                self.results['failed'] += 1
                return False
            
            # Очищаем тестовый файл
            handler.close()
            if os.path.exists(log_file):
                os.remove(log_file)
                print_info("Тестовый лог файл удален")
            
            self.results['passed'] += 1
            return True
            
        except Exception as e:
            print_error(f"Ошибка при проверке системы логирования: {e}")
            self.results['failed'] += 1
            return False
    
    def test_file_permissions(self) -> bool:
        """Тест 10: Проверка прав на запись файлов"""
        print_header("ТЕСТ 10: Проверка прав доступа")
        
        test_files = {
            'data/test_accounts.csv': 'CSV файл аккаунтов',
            'data/test_stats.json': 'JSON файл статистики',
            'screenshots/test.txt': 'Скриншоты',
            'temp/test.tmp': 'Временные файлы'
        }
        
        all_ok = True
        for file_path, description in test_files.items():
            try:
                # Создаем директорию если нужно
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                
                # Пробуем записать файл
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(f"Test - {datetime.now()}")
                
                print_success(f"Запись разрешена: {description} ({file_path})")
                
                # Удаляем тестовый файл
                os.remove(file_path)
                
            except Exception as e:
                print_error(f"Нет прав на запись: {description} ({file_path})")
                print_info(f"Ошибка: {e}")
                all_ok = False
                self.results['failed'] += 1
        
        if all_ok:
            self.results['passed'] += 1
        
        return all_ok
    
    def print_summary(self):
        """Вывод итоговой статистики"""
        elapsed_time = time.time() - self.start_time
        
        print_header("ИТОГОВАЯ СТАТИСТИКА")
        
        total_tests = self.results['passed'] + self.results['failed']
        
        print(f"{Colors.BOLD}Всего тестов:{Colors.RESET} {total_tests}")
        print(f"{Colors.GREEN}✅ Пройдено:{Colors.RESET} {self.results['passed']}")
        print(f"{Colors.RED}❌ Провалено:{Colors.RESET} {self.results['failed']}")
        print(f"{Colors.YELLOW}⚠️  Предупреждений:{Colors.RESET} {self.results['warnings']}")
        print(f"{Colors.BLUE}⏱️  Время выполнения:{Colors.RESET} {elapsed_time:.2f} сек\n")
        
        # Общий результат
        if self.results['failed'] == 0:
            if self.results['warnings'] == 0:
                print(f"{Colors.GREEN}{Colors.BOLD}{'='*60}")
                print(f"🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО! СИСТЕМА ГОТОВА К РАБОТЕ!")
                print(f"{'='*60}{Colors.RESET}\n")
            else:
                print(f"{Colors.YELLOW}{Colors.BOLD}{'='*60}")
                print(f"⚠️  ТЕСТЫ ПРОЙДЕНЫ С ПРЕДУПРЕЖДЕНИЯМИ")
                print(f"Проверьте предупреждения выше перед запуском")
                print(f"{'='*60}{Colors.RESET}\n")
        else:
            print(f"{Colors.RED}{Colors.BOLD}{'='*60}")
            print(f"❌ ОБНАРУЖЕНЫ КРИТИЧЕСКИЕ ОШИБКИ!")
            print(f"Исправьте ошибки перед запуском системы")
            print(f"{'='*60}{Colors.RESET}\n")
    
    def run_all_tests(self):
        """Запуск всех тестов"""
        print(f"\n{Colors.BOLD}{Colors.BLUE}")
        print("╔═══════════════════════════════════════════════════════════╗")
        print("║   КОМПЛЕКСНОЕ ТЕСТИРОВАНИЕ СИСТЕМЫ РЕГИСТРАЦИИ ВК         ║")
        print("║   Версия: 1.0                                             ║")
        print(f"║   Дата: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}                                   ║")
        print("╚═══════════════════════════════════════════════════════════╝")
        print(f"{Colors.RESET}\n")
        
        # Запускаем тесты по порядку
        self.test_imports()
        self.test_config_files()
        self.test_directories()
        self.test_config_loading()
        self.test_sms_service()
        self.test_proxy_manager()
        self.test_vk_registrator()
        self.test_selenium_driver()
        self.test_logging_system()
        self.test_file_permissions()
        
        # Выводим итоги
        self.print_summary()


def main():
    """Главная функция запуска тестов"""
    tester = SystemTester()
    
    try:
        tester.run_all_tests()
        
        # Возвращаем код выхода
        if tester.results['failed'] > 0:
            sys.exit(1)
        else:
            sys.exit(0)
            
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Тестирование прервано пользователем{Colors.RESET}")
        sys.exit(130)
    except Exception as e:
        print(f"\n\n{Colors.RED}Критическая ошибка при тестировании: {e}{Colors.RESET}")
        sys.exit(1)


if __name__ == "__main__":
    main()
