from datetime import datetime, timedelta
import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from base_test import BaseTest
from config import (
    BASE_URL,
    ADMIN_EMAIL,
    ADMIN_PASSWORD,
    ANGGOTA_EMAIL,
    ANGGOTA_PASSWORD
)


class TestStateTransition(BaseTest):

    TEST_BOOK_TITLE = "Buku Robot Selenium " + str(int(time.time()))

    def test_01_state_awal_ke_tersedia(self):
        """State Awal -> Tersedia: Admin menambah buku."""

        self.login(ADMIN_EMAIL, ADMIN_PASSWORD)
        self.driver.get(f"{BASE_URL}/admin/buku/create")

        self.driver.find_element(
            By.NAME,
            "judul"
        ).send_keys(self.TEST_BOOK_TITLE)

        self.driver.find_element(
            By.NAME,
            "author"
        ).send_keys("Penulis Automation")

        kategori_dropdown = Select(
            self.driver.find_element(
                By.NAME,
                "id_kategoris"
            )
        )
        kategori_dropdown.select_by_index(1)

        self.driver.find_element(
            By.NAME,
            "description"
        ).send_keys(
            "Buku ini dibuat otomatis oleh script Selenium."
        )

        self.driver.find_element(
            By.CSS_SELECTOR,
            "button[type='submit']"
        ).click()

        self.wait.until(
            EC.url_contains("/admin/buku")
        )

        self.driver.get(f"{BASE_URL}/dashboard")

        self.assertIn(
            self.TEST_BOOK_TITLE,
            self.driver.page_source
        )

        self.assertIn(
            "Tersedia",
            self.driver.page_source
        )

    def test_02_tersedia_ke_dipinjam(self):
        """State Tersedia -> Dipinjam: User meminjam buku."""

        self.login(ANGGOTA_EMAIL, ANGGOTA_PASSWORD)
        self.driver.get(f"{BASE_URL}/dashboard")

        self.assertIn(
            self.TEST_BOOK_TITLE,
            self.driver.page_source
        )

        xpath_buku = (
            f"//h4[contains(text(), '{self.TEST_BOOK_TITLE}')]/preceding-sibling::a"
        )

        buku_url = self.wait.until(
            EC.presence_of_element_located(
                (By.XPATH, xpath_buku)
            )
        ).get_attribute("href")

        self.driver.get(buku_url)

        btn_ajukan = self.wait.until(
            EC.presence_of_element_located(
                (By.PARTIAL_LINK_TEXT, "Ajukan Peminjaman")
            )
        )

        peminjaman_url = btn_ajukan.get_attribute("href")

        self.driver.get(peminjaman_url)

        tgl_kembali = (
            datetime.now() + timedelta(days=7)
        ).strftime("%Y-%m-%d")

        date_input = self.wait.until(
            EC.presence_of_element_located(
                (By.NAME, "tanggal_kembali")
            )
        )

        self.driver.execute_script(
            "arguments[0].type='text'; arguments[0].value='';",
            date_input
        )

        date_input.send_keys(tgl_kembali)

        nim_input = self.driver.find_element(
            By.NAME,
            "nim"
        )

        if not nim_input.get_attribute("value"):
            nim_input.send_keys("12345678")

        nama_input = self.driver.find_element(
            By.NAME,
            "nama"
        )

        if not nama_input.get_attribute("value"):
            nama_input.send_keys("Test User")

        form = self.driver.find_element(
            By.XPATH,
            "//form[contains(@action, '/peminjaman')]"
        )

        self.driver.execute_script(
            "arguments[0].setAttribute('novalidate', 'true');",
            form
        )

        self.driver.find_element(
            By.CSS_SELECTOR,
            "button[type='submit']"
        ).click()

        self.wait.until(
            EC.url_contains("/riwayat")
        )

        self.driver.get(f"{BASE_URL}/riwayat")

        self.assertIn(
            self.TEST_BOOK_TITLE,
            self.driver.page_source
        )

    def test_03_dipinjam_ke_dikembalikan(self):
        """State Dipinjam -> Dikembalikan: Admin mengubah status."""

        self.login(ADMIN_EMAIL, ADMIN_PASSWORD)
        self.driver.get(f"{BASE_URL}/admin/peminjaman")

        self.assertIn(
            self.TEST_BOOK_TITLE,
            self.driver.page_source
        )

        xpath_dropdown = (
            f"//tr[td[contains(text(), '{self.TEST_BOOK_TITLE}')]]"
            "//select[@name='status']"
        )

        dropdown_element = self.wait.until(
            EC.presence_of_element_located(
                (By.XPATH, xpath_dropdown)
            )
        )

        status_dropdown = Select(dropdown_element)

        status_dropdown.select_by_visible_text(
            "Dikembalikan"
        )

        self.wait.until(
            lambda driver:
            Select(
                driver.find_element(
                    By.XPATH,
                    xpath_dropdown
                )
            ).first_selected_option.text == "Dikembalikan"
        )

        status_dropdown = Select(
            self.driver.find_element(
                By.XPATH,
                xpath_dropdown
            )
        )

        self.assertEqual(
            status_dropdown.first_selected_option.text,
            "Dikembalikan"
        )

    def test_04_dikembalikan_ke_tersedia(self):
        """State Dikembalikan -> Tersedia: Sistem mereset otomatis."""

        self.login(ANGGOTA_EMAIL, ANGGOTA_PASSWORD)
        self.driver.get(f"{BASE_URL}/dashboard")

        self.assertIn(
            self.TEST_BOOK_TITLE,
            self.driver.page_source
        )

        xpath_status = (
            f"//h4[contains(text(), '{self.TEST_BOOK_TITLE}')]"
            "/parent::div//span"
        )

        status_element = self.wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, xpath_status)
            )
        )

        self.assertEqual(
            status_element.text.strip(),
            "Tersedia"
        )

    def test_05_tersedia_ke_dihapus(self):
        """State Tersedia -> Final State: Admin menghapus buku."""

        self.login(ADMIN_EMAIL, ADMIN_PASSWORD)
        self.driver.get(f"{BASE_URL}/admin/buku")

        xpath_delete = (
            f"//tr[td[contains(text(), '{self.TEST_BOOK_TITLE}')]]"
            "//form[contains(@action, '/admin/buku/')]//button"
        )

        delete_button = self.wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, xpath_delete)
            )
        )

        delete_button.click()

        try:
            alert = self.wait.until(
                EC.alert_is_present()
            )
            alert.accept()
        except:
            pass

        self.wait.until_not(
            EC.text_to_be_present_in_element(
                (By.TAG_NAME, "body"),
                self.TEST_BOOK_TITLE
            )
        )

        self.assertNotIn(
            self.TEST_BOOK_TITLE,
            self.driver.page_source
        )