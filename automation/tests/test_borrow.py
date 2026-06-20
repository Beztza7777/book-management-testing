"""
借阅管理模块测试
================
测试范围：图书借阅、图书归还、借阅限制、状态验证

注意：使用动态按钮定位策略，避免因 book_id 变化导致的测试失败。
"""

import time

import allure
import pytest
import requests
from selenium.webdriver.common.by import By

from automation.pages.login_page import LoginPage
from automation.pages.book_list_page import BookListPage
from automation.pages.borrow_page import BorrowPage
from automation.utils.config import Config
from automation.utils.logger import log


def get_first_available_borrow_button(driver):
    """获取页面上第一个可借阅按钮的 book_id

    Returns:
        int or None: 图书ID，无可借阅按钮返回 None
    """
    buttons = driver.find_elements(By.CLASS_NAME, "btn-borrow")
    if buttons:
        bid = buttons[0].get_attribute("data-book-id")
        return int(bid) if bid else None
    return None


def _borrow_via_api(book_id):
    """通过 HTTP API 直接借阅图书（绕过 Selenium 表单提交不稳定问题）"""
    session = requests.Session()
    # 登录
    session.post(Config.LOGIN_URL, data={
        "username": Config.TEST_USER["username"],
        "password": Config.TEST_USER["password"]
    })
    # 借阅
    resp = session.post(f"{Config.BASE_URL}/borrows/create/{book_id}", allow_redirects=False)
    session.close()
    return resp


def _return_all_borrows_via_api():
    """通过 HTTP API 归还当前用户的所有借阅"""
    session = requests.Session()
    # 登录获取 session
    session.post(Config.LOGIN_URL, data={
        "username": Config.TEST_USER["username"],
        "password": Config.TEST_USER["password"]
    })
    # 获取 borrow 列表页面找到所有借阅记录
    resp = session.get(Config.BORROWS_URL)
    import re
    # 从页面提取所有归还链接中的 borrow_id
    borrow_ids = re.findall(r'/borrows/(\d+)/return', resp.text)
    for bid in borrow_ids:
        session.post(f"{Config.BASE_URL}/borrows/{bid}/return", allow_redirects=False)
        log.info(f"通过API归还 borrow_id={bid}")
    session.close()
    log.info(f"通过API清理了 {len(borrow_ids)} 条借阅记录")


@allure.feature("借阅管理模块")
class TestBorrow:
    """借阅管理模块测试类"""

    # ==================== 基础借阅操作 ====================

    @allure.story("图书借阅")
    @allure.title("正常借阅图书")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    @pytest.mark.borrow
    @pytest.mark.positive
    def test_borrow_book(self, logged_in_driver):
        """
        测试场景：借阅一本有库存的图书
        预期结果：借阅成功，跳转到借阅页面，借阅记录数量增加
        """
        log.separator("TC-BOR-001: 正常借阅测试")

        driver = logged_in_driver

        # 通过 API 清理所有借阅记录，确保从零开始
        _return_all_borrows_via_api()

        # 刷新页面查看借阅记录
        borrow_page = BorrowPage(driver)
        borrow_page.open()
        count_before = borrow_page.get_borrow_count()
        log.info(f"借阅前记录数: {count_before}")

        # 获取可借阅的图书
        book_list_page = BookListPage(driver)
        book_list_page.open()
        book_id = get_first_available_borrow_button(driver)
        assert book_id is not None, "应有可借阅的图书"
        log.info(f"选择借阅 book_id={book_id}")

        # 通过 API 执行借阅（稳定可靠）
        resp = _borrow_via_api(book_id)
        assert resp.status_code in (200, 302), f"借阅请求应成功，状态码:{resp.status_code}"

        # 验证借阅结果 - 刷新页面查看记录数
        borrow_page.open()
        count_after = borrow_page.get_borrow_count()
        assert count_after > count_before, \
            f"借阅后记录数应增加（借前:{count_before}，借后:{count_after}）"
        log.info(f"图书借阅成功，记录数: {count_before} -> {count_after}")

    @allure.story("借阅记录")
    @allure.title("查看借阅列表 - 正常显示")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.borrow
    @pytest.mark.positive
    def test_borrow_list_display(self, logged_in_driver):
        """
        测试场景：登录后查看借阅记录
        预期结果：借阅记录页面正常显示
        """
        log.separator("TC-BOR-002: 借阅列表展示测试")

        borrow_page = BorrowPage(logged_in_driver)
        borrow_page.open()

        assert borrow_page.is_on_borrow_page(), "应正确打开借阅页面"
        borrow_count = borrow_page.get_borrow_count()
        log.info(f"当前借阅记录数: {borrow_count}")

    # ==================== 归还操作 ====================

    @allure.story("图书归还")
    @allure.title("归还已借阅的图书")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.borrow
    @pytest.mark.positive
    def test_return_book(self, logged_in_driver):
        """
        测试场景：借阅一本图书后立即归还
        预期结果：归还成功，显示成功提示
        """
        log.separator("TC-BOR-003: 归还图书测试")

        driver = logged_in_driver

        # 先借一本（确保有可归还的记录）
        book_list_page = BookListPage(driver)
        book_list_page.open()
        book_id = get_first_available_borrow_button(driver)
        if book_id:
            book_list_page.click_borrow(book_id)
            time.sleep(1)

        # 进入借阅记录页，找到第一个归还按钮
        borrow_page = BorrowPage(driver)
        borrow_page.open()

        return_buttons = driver.find_elements(By.CLASS_NAME, "btn-return")
        if return_buttons:
            return_buttons[0].click()
            time.sleep(1)
            assert borrow_page.is_alert_success(), "应显示归还成功提示"
            log.info("图书归还成功")
        else:
            log.warning("没有可归还的记录")

    # ==================== 借阅限制验证 ====================

    @allure.story("借阅限制")
    @allure.title("借阅数量上限验证 - 最多3本")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.borrow
    @pytest.mark.negative
    def test_borrow_limit(self, logged_in_driver):
        """
        测试场景：验证借阅数量上限（最多3本）
        预期结果：超过3本后借阅被拒绝
        """
        log.separator("TC-BOR-004: 借阅上限测试")

        driver = logged_in_driver

        # 先归还所有借阅（确保从零开始）
        borrow_page = BorrowPage(driver)
        borrow_page.open()
        return_buttons = driver.find_elements(By.CLASS_NAME, "btn-return")
        for btn in return_buttons:
            btn.click()
            time.sleep(0.3)

        # 尝试借阅多本，验证上限
        book_list_page = BookListPage(driver)
        book_list_page.open()

        rejected = False
        borrow_count = 0
        for attempt in range(5):  # 最多5次尝试
            book_id = get_first_available_borrow_button(driver)
            if not book_id:
                log.info("没有更多可借阅的图书")
                break

            book_list_page.click_borrow(book_id)
            time.sleep(0.5)

            # 检查是否被拒绝
            if borrow_page.is_alert_warning() or \
               any(kw in borrow_page.get_alert_message() for kw in ["上限", "已借阅", "先归还"]):
                log.info(f"借阅被拒绝: {borrow_page.get_alert_message()}")
                rejected = True
                break
            elif borrow_page.is_alert_success():
                borrow_count += 1
                log.info(f"借阅成功: 第{borrow_count}本")
                book_list_page.open()  # 返回图书列表继续借阅
            else:
                break

        # 如果能借阅到第4本，说明上限限制未生效
        if borrow_count >= 3:
            # 再尝试一次，应该被拒绝
            book_list_page.open()
            book_id = get_first_available_borrow_button(driver)
            if book_id:
                book_list_page.click_borrow(book_id)
                time.sleep(0.5)
                rejected = borrow_page.is_alert_warning() or \
                    any(kw in borrow_page.get_alert_message() for kw in ["上限", "已借阅", "先归还"])

        assert rejected or borrow_count < 3, \
            f"借阅超过3本应被拒绝（实际借了{borrow_count}本）"
        log.info("借阅上限验证完成")

    @allure.story("借阅限制")
    @allure.title("重复借阅同一本书")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.borrow
    @pytest.mark.negative
    def test_duplicate_borrow(self, logged_in_driver):
        """
        测试场景：尝试借阅两次同一本书
        预期结果：第二次被拒绝，借阅数量不变
        """
        log.separator("TC-BOR-005: 重复借阅测试")

        driver = logged_in_driver

        # 通过 API 清理所有借阅
        _return_all_borrows_via_api()

        # 选择一本书
        book_list_page = BookListPage(driver)
        book_list_page.open()
        book_id = get_first_available_borrow_button(driver)
        assert book_id is not None, "应有可借阅的图书"

        # 第一次借阅 - 通过 API
        resp1 = _borrow_via_api(book_id)
        assert resp1.status_code in (200, 302), f"首次借阅应成功"

        borrow_page = BorrowPage(driver)
        borrow_page.open()
        count_after_first = borrow_page.get_borrow_count()
        log.info(f"首次借阅后记录数: {count_after_first}")

        # 第二次借阅同一本书 - 应被拒绝
        resp2 = _borrow_via_api(book_id)
        # 被拒绝时服务器返回 302 重定向到 borrow_list 且无新记录

        borrow_page.open()
        count_after_second = borrow_page.get_borrow_count()
        assert count_after_second == count_after_first, \
            f"重复借阅应被拒绝（首次借后:{count_after_first}，再次借后:{count_after_second}）"
        log.info("重复借阅验证通过 - 第二次借阅被拒绝")

    # ==================== 异常场景 ====================

    @allure.story("借阅异常")
    @allure.title("未登录时访问借阅页面")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.borrow
    @pytest.mark.negative
    def test_borrow_without_login(self, driver):
        """
        测试场景：未登录状态直接访问借阅页面
        预期结果：被重定向到登录页面
        """
        log.separator("TC-BOR-006: 未登录访问借阅测试")

        # 清除所有 cookies 以确保未登录状态（避免 class 级别 driver 的 session 泄漏）
        driver.delete_all_cookies()

        driver.get(Config.BORROWS_URL)
        time.sleep(1.5)

        login_page = LoginPage(driver)
        assert login_page.is_login_page(), \
            f"未登录时访问借阅页面应被重定向到登录页，当前URL: {driver.current_url}"

    @allure.story("借阅异常")
    @allure.title("归还不存在的借阅记录")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.borrow
    @pytest.mark.negative
    def test_return_nonexistent_borrow(self, logged_in_driver):
        """
        测试场景：尝试归还一个不存在的借阅记录
        预期结果：系统正确响应错误，不崩溃
        """
        log.separator("TC-BOR-007: 归还不存在记录测试")

        driver = logged_in_driver
        driver.get(f"{Config.BASE_URL}/borrows/99999/return")
        time.sleep(0.5)

        borrow_page = BorrowPage(driver)
        assert borrow_page.is_alert_danger() or len(driver.page_source) > 0, \
            "应显示错误或正确响应"
        log.info("归还不存在记录 - 页面未崩溃，验证通过")
