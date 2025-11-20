import undetected_chromedriver as uc
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import time
import random
import string
import logging
from typing import Tuple, Dict, Optional, Any
from datetime import datetime

class VKRegistrator:
    """
    Регистратор аккаунтов ВКонтакте
    Отвечает за взаимодействие с UI ВК
    """
    
    def __init__(self, sms_service, proxy_manager):
        self.sms_service = sms_service
        self.proxy_manager = proxy_manager
        self.logger = logging.getLogger('vk_registrator')
    
    def _setup_browser(self, proxy: Optional[str] = None) -> webdriver.Chrome:
        """Настроить и запустить браузер"""
        options = uc.ChromeOptions()
        
        # Настройки для обхода обнаружения
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--no-sandbox")
        
        # Случайный User-Agent
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        ]
        options.add_argument(f"--user-agent={random.choice(user_agents)}")
        
        # Прокси
        if proxy:
            options.add_argument(f"--proxy-server={proxy}")
        
        # Запуск браузера
        driver = uc.Chrome(options=options)
        
        # Скрытие автоматизации
        driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
            "source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        })
        
        # Случайный размер окна
        driver.set_window_size(
            random.randint(1200, 1920),
            random.randint(800, 1080)
        )
        
        return driver
    
    def _human_delay(self, min_seconds: float = 1, max_seconds: float = 3):
        """Случайная задержка между действиями"""
        time.sleep(random.uniform(min_seconds, max_seconds))
    
    def _human_type(self, element, text: str):
        """Эмуляция человеческого ввода текста"""
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(0.05, 0.2))
    
    def _generate_name(self) -> Tuple[str, str]:
        """Сгенерировать случайное имя и фамилию"""
        first_names = ['Иван', 'Алексей', 'Дмитрий', 'Сергей', 'Андрей', 'Михаил', 'Александр']
        last_names = ['Иванов', 'Петров', 'Сидоров', 'Смирнов', 'Кузнецов', 'Попов', 'Васильев']
        return random.choice(first_names), random.choice(last_names)
    
    def _generate_password(self, length: int = 12) -> str:
        """Сгенерировать надежный пароль"""
        chars = string.ascii_letters + string.digits + "!@#$%"
        return ''.join(random.choice(chars) for _ in range(length))
    
    def register_account(self, account_number: int) -> Dict[str, Any]:
        """
        Зарегистрировать один аккаунт ВКонтакте
        
        Args:
            account_number: номер аккаунта для логирования
        
        Returns:
            Словарь с результатом регистрации
        """
        driver = None
        activation_id = None
        
        try:
            # Получаем номер телефона
            activation_id, phone_number = self.sms_service.get_number()
            self.logger.info(f"[{account_number}] Начало регистрации для {phone_number}")
            
            # Получаем прокси
            proxy = self.proxy_manager.get_random_proxy()
            
            # Запускаем браузер
            driver = self._setup_browser(proxy)
            
            # Генерируем данные пользователя
            first_name, last_name = self._generate_name()
            password = self._generate_password()
            
            # Заполняем форму регистрации
            self._fill_registration_form(driver, phone_number, first_name, last_name)
            
            # Ждем SMS код
            sms_code = self.sms_service.wait_for_sms_code(activation_id)
            
            if sms_code:
                # Вводим код и завершаем регистрацию
                success = self._complete_registration(driver, sms_code, password)
                
                if success:
                    self.sms_service.set_status(activation_id, 6)  # Подтверждаем успех
                    self.logger.info(f"[{account_number}] ✅ Аккаунт успешно зарегистрирован")
                    
                    return {
                        'success': True,
                        'phone': phone_number,
                        'password': password,
                        'first_name': first_name,
                        'last_name': last_name
                    }
                else:
                    self.sms_service.set_status(activation_id, 8)  # Отменяем
                    return {'success': False, 'error': 'Ошибка завершения регистрации'}
            else:
                self.sms_service.set_status(activation_id, 8)  # Отменяем
                return {'success': False, 'error': 'Не получен SMS код'}
                
        except Exception as e:
            self.logger.error(f"[{account_number}] ❌ Ошибка регистрации: {e}")
            if activation_id:
                try:
                    self.sms_service.set_status(activation_id, 8)
                except:
                    pass
            return {'success': False, 'error': str(e)}
        finally:
            if driver:
                try:
                    driver.quit()
                except:
                    pass
    
    def _fill_registration_form(self, driver, phone: str, first_name: str, last_name: str):
        """Заполнить форму регистрации ВК"""
        # Переходим на страницу регистрации
        driver.get("https://vk.com/join")
        self._human_delay(2, 4)
        
        # Ожидаем загрузки формы
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.NAME, "first_name"))
        )
        
        # Заполняем имя
        first_name_field = driver.find_element(By.NAME, "first_name")
        first_name_field.clear()
        self._human_type(first_name_field, first_name)
        self._human_delay()
        
        # Заполняем фамилию
        last_name_field = driver.find_element(By.NAME, "last_name")
        last_name_field.clear()
        self._human_type(last_name_field, last_name)
        self._human_delay(1, 2)
        
        # Нажимаем "Продолжить"
        continue_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Продолжить')]")
        driver.execute_script("arguments[0].click();", continue_btn)
        self._human_delay(2, 3)
        
        # Пропускаем выбор даты рождения (если есть)
        try:
            continue_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Продолжить')]"))
            )
            driver.execute_script("arguments[0].click();", continue_btn)
            self._human_delay(1, 2)
        except TimeoutException:
            pass
        
        # Вводим номер телефона
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.NAME, "phone"))
        )
        
        phone_field = driver.find_element(By.NAME, "phone")
        phone_field.clear()
        self._human_type(phone_field, phone)
        self._human_delay(1, 2)
        
        # Нажимаем "Получить код"
        get_code_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Получить код')]")
        driver.execute_script("arguments[0].click();", get_code_btn)
        
        self.logger.info("Форма регистрации заполнена, ожидаем SMS...")
    
    def _complete_registration(self, driver, sms_code: str, password: str) -> bool:
        """Завершить регистрацию с полученным кодом"""
        try:
            # Ожидаем поле для кода
            WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.NAME, "code"))
            )
            
            # Вводим код
            code_field = driver.find_element(By.NAME, "code")
            code_field.clear()
            self._human_type(code_field, sms_code)
            self._human_delay(1, 2)
            
            # Вводим пароль
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.NAME, "password"))
            )
            
            password_field = driver.find_element(By.NAME, "password")
            password_field.clear()
            self._human_type(password_field, password)
            self._human_delay(1, 2)
            
            # Завершаем регистрацию
            continue_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Продолжить')]")
            driver.execute_script("arguments[0].click();", continue_btn)
            
            # Даем время на завершение
            time.sleep(5)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Ошибка завершения регистрации: {e}")
            return False