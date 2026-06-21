# base_test.py
import unittest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from config import BASE_URL

class BaseTest(unittest.TestCase):

    def setUp(self):
        options = webdriver.ChromeOptions()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1280,720")
        
        # Jika Anda ingin test berjalan di latar belakang (tanpa jendela Chrome yang terbuka), hilangkan tanda # di bawah ini:
        # options.add_argument("--headless")
        
        self.driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=options
        )
        self.driver.implicitly_wait(5)
        self.wait = WebDriverWait(self.driver, 10)

    def tearDown(self):
        self.driver.quit()

    def login(self, email, password):
        self.driver.get(f"{BASE_URL}/login")
        
        # PERHATIAN: Diubah menjadi By.NAME karena HTML aplikasi Peak Library menggunakan name="email"
        self.driver.find_element(By.NAME, "email").send_keys(email)
        self.driver.find_element(By.NAME, "password").send_keys(password)
        
        # Klik tombol "Login"
        self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Asumsi: setelah login sukses, aplikasi mengarahkan (redirect) ke /dashboard.
        # Jika aplikasi Anda mengarahkan ke URL lain (misal: /home atau /buku), silakan ubah kata '/dashboard' di bawah ini:
        self.wait.until(EC.url_contains("/dashboard"))