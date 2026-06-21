# test_login.py
from selenium.webdriver.common.by import By
from base_test import BaseTest
from config import BASE_URL, ADMIN_EMAIL, ADMIN_PASSWORD

class TestLogin(BaseTest):

    def test_01_halaman_login_tampil(self):
        """Verifikasi field email dan password muncul di halaman login Peak Library."""
        self.driver.get(f"{BASE_URL}/login")
        
        self.assertTrue(
            self.driver.find_element(By.NAME, 'email').is_displayed()
        )
        self.assertTrue(
            self.driver.find_element(By.NAME, 'password').is_displayed()
        )

    def test_02_admin_berhasil_login(self):
        """Login dengan kredensial benar harus diarahkan ke dalam aplikasi."""
        self.login(ADMIN_EMAIL, ADMIN_PASSWORD)
        
        # Memastikan URL berubah (redirect) setelah login berhasil.
        self.assertIn('/dashboard', self.driver.current_url)
        
        # Memastikan ada teks tertentu di dalam halaman tersebut untuk mengonfirmasi login berhasil.
        self.assertIn('Peak Library', self.driver.page_source)

    def test_03_login_gagal_password_salah(self):
        """Login dengan password salah harus tetap berada di halaman /login."""
        self.driver.get(f"{BASE_URL}/login")
        self.driver.find_element(By.NAME, 'email').send_keys(ADMIN_EMAIL)
        self.driver.find_element(By.NAME, 'password').send_keys('passwordsalah123')
        self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Memastikan tidak bisa masuk dan URL tetap di /login
        self.assertIn('/login', self.driver.current_url)