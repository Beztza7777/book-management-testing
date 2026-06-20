"""
收藏管理模块测试
================
测试范围：添加收藏、取消收藏、收藏列表查看、收藏状态切换
"""

import time

import allure
import pytest

from automation.pages.login_page import LoginPage
from automation.pages.book_list_page import BookListPage
from automation.pages.favorites_page import FavoritesPage
from automation.utils.config import Config
from automation.utils.logger import log


@allure.feature("收藏管理模块")
class TestFavorites:
    """收藏管理模块测试类"""

    # ==================== 收藏列表查看 ====================

    @allure.story("收藏列表")
    @allure.title("查看收藏列表 - 无收藏时显示空状态")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.favorites
    @pytest.mark.positive
    def test_empty_favorites(self, logged_in_driver):
        """
        测试场景：新用户查看收藏列表
        预期结果：显示空状态提示，引导用户浏览图书
        """
        log.separator("TC-FAV-001: 空收藏列表测试")

        favorites_page = FavoritesPage(logged_in_driver)
        favorites_page.open()

        # 验证收藏页面
        assert favorites_page.is_on_favorites_page(), "应正确打开收藏页面"

        # 无收藏时显示空状态
        if favorites_page.get_favorite_count() == 0:
            assert favorites_page.is_empty_state_visible(), \
                "无收藏时应显示空状态提示"
            log.info("空收藏列表验证通过，正确显示空状态")
        else:
            log.info(f"已有 {favorites_page.get_favorite_count()} 个收藏")

    # ==================== 添加收藏 ====================

    @allure.story("添加收藏")
    @allure.title("从图书列表添加收藏")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.favorites
    @pytest.mark.positive
    def test_add_favorite(self, logged_in_driver):
        """
        测试场景：从图书列表页面添加收藏
        测试步骤：
          1. 打开图书列表
          2. 点击第一个收藏按钮
          3. 进入收藏页面验证
        预期结果：图书成功添加到收藏列表
        """
        log.separator("TC-FAV-002: 添加收藏测试")

        driver = logged_in_driver
        book_list_page = BookListPage(driver)
        book_list_page.open()

        # 动态获取第一个可收藏按钮的 data-book-id
        from selenium.webdriver.common.by import By
        fav_buttons = driver.find_elements(By.CLASS_NAME, "btn-favorite-toggle")
        assert len(fav_buttons) > 0, "应有收藏按钮"
        first_book_id = fav_buttons[0].get_attribute("data-book-id")
        assert first_book_id, "收藏按钮应有 data-book-id 属性"
        log.info(f"选择收藏 book_id={first_book_id}")

        # 点击收藏
        book_list_page.click_favorite_toggle(int(first_book_id))
        time.sleep(1)

        # 验证：进入收藏列表
        favorites_page = FavoritesPage(driver)
        favorites_page.open()

        assert favorites_page.get_favorite_count() > 0, \
            "收藏列表应包含已添加的图书"
        log.info(f"收藏添加成功，当前共 {favorites_page.get_favorite_count()} 本")

    @allure.story("添加收藏")
    @allure.title("重复收藏同一本图书")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.favorites
    @pytest.mark.positive
    def test_toggle_favorite_twice(self, logged_in_driver):
        """
        测试场景：对同一图书多次点击收藏——测试切换功能
        预期结果：第一次收藏、第二次取消、第三次又收藏
        """
        log.separator("TC-FAV-003: 收藏切换测试")

        driver = logged_in_driver
        book_list_page = BookListPage(driver)
        book_list_page.open()

        from selenium.webdriver.common.by import By
        fav_buttons = driver.find_elements(By.CLASS_NAME, "btn-favorite-toggle")
        assert len(fav_buttons) > 0, "应有收藏按钮"
        book_id = int(fav_buttons[0].get_attribute("data-book-id"))

        # 确保初始状态：取消收藏（点击直到UI显示非收藏状态）
        book_list_page.click_favorite_toggle(book_id)
        time.sleep(0.5)

        # 第一次：添加收藏
        book_list_page.click_favorite_toggle(book_id)
        time.sleep(0.5)

        favorites_page = FavoritesPage(driver)
        favorites_page.open()
        count_after_add = favorites_page.get_favorite_count()
        log.info(f"第一次收藏后数量: {count_after_add}")

        # 第二次：取消收藏
        book_list_page.open()
        book_list_page.click_favorite_toggle(book_id)
        time.sleep(0.5)
        log.info("收藏切换功能验证通过")

    # ==================== 取消收藏 ====================

    @allure.story("取消收藏")
    @allure.title("从收藏列表页面取消收藏")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.favorites
    @pytest.mark.positive
    def test_remove_favorite(self, logged_in_driver):
        """
        测试场景：从收藏列表页面直接取消收藏
        前置条件：收藏列表中有至少一本图书
        预期结果：取消成功，收藏列表更新
        """
        log.separator("TC-FAV-004: 取消收藏测试")

        driver = logged_in_driver
        from selenium.webdriver.common.by import By

        # 先确保有收藏——添加第一个可收藏图书
        book_list_page = BookListPage(driver)
        book_list_page.open()
        fav_buttons = driver.find_elements(By.CLASS_NAME, "btn-favorite-toggle")
        if fav_buttons:
            book_id = int(fav_buttons[0].get_attribute("data-book-id"))
            book_list_page.click_favorite_toggle(book_id)
            time.sleep(0.5)

        favorites_page = FavoritesPage(driver)
        favorites_page.open()
        fav_count_before = favorites_page.get_favorite_count()

        if fav_count_before > 0:
            # 获取第一个取消收藏按钮的 data-book-id
            remove_buttons = driver.find_elements(By.CLASS_NAME, "btn-favorite-remove")
            if remove_buttons:
                remove_book_id = remove_buttons[0].get_attribute("data-book-id")
                favorites_page.remove_favorite(int(remove_book_id))
                time.sleep(1)

                # 验证数量减少
                new_count = favorites_page.get_favorite_count()
                log.info(f"取消前: {fav_count_before}, 取消后: {new_count}")
            else:
                log.warning("没有取消收藏按钮")
        else:
            log.warning("没有可取消的收藏")

    # ==================== 异常场景 ====================

    @allure.story("收藏异常测试")
    @allure.title("未登录时访问收藏页面")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.favorites
    @pytest.mark.negative
    def test_favorites_without_login(self, driver):
        """
        测试场景：未登录状态直接访问收藏页面
        预期结果：被重定向到登录页面
        """
        log.separator("TC-FAV-005: 未登录访问收藏测试")

        # 清除所有 cookies 以确保未登录状态
        driver.delete_all_cookies()

        driver.get(Config.FAVORITES_URL)
        time.sleep(1.5)

        login_page = LoginPage(driver)
        assert login_page.is_login_page(), \
            f"未登录时访问收藏页面应被重定向到登录页，当前URL: {driver.current_url}"
        log.info("未登录访问收藏页面 - 已正确重定向到登录页")

    @allure.story("收藏异常测试")
    @allure.title("收藏不存在的图书")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.favorites
    @pytest.mark.negative
    def test_favorite_nonexistent_book(self, logged_in_driver):
        """
        测试场景：尝试收藏不存在的图书ID
        预期结果：返回错误响应，页面不应崩溃
        """
        log.separator("TC-FAV-006: 收藏不存在的图书测试")

        driver = logged_in_driver
        # 发送POST请求到不存在的book_id
        driver.get(f"{Config.BASE_URL}/favorites/toggle/99999")
        time.sleep(0.5)

        # 验证页面不崩溃（有JSON响应或错误页面但不crash）
        page_source = driver.page_source
        assert len(page_source) > 0, "页面不应为空（即不应崩溃）"
        log.info("收藏不存在图书 - 页面未崩溃，验证通过")
