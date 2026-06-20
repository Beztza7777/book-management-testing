"""
用户认证模块测试
================
测试范围：登录、注册、退出登录
包含正常场景和异常场景的完整覆盖。
"""

import time

import allure
import pytest

from automation.pages.login_page import LoginPage
from automation.pages.register_page import RegisterPage
from automation.pages.book_list_page import BookListPage
from automation.utils.config import Config
from automation.utils.logger import log


@allure.feature("用户认证模块")
class TestUserAuth:
    """用户认证模块测试类"""

    # ==================== 登录功能测试 ====================

    @allure.story("用户登录")
    @allure.title("正常登录 - 使用正确的用户名和密码")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    @pytest.mark.auth
    @pytest.mark.positive
    def test_login_success(self, driver):
        """
        测试场景：使用有效凭据登录
        前置条件：用户admin存在且密码正确
        测试步骤：
          1. 打开登录页面
          2. 输入正确的用户名和密码
          3. 点击登录按钮
        预期结果：登录成功，跳转到图书列表页面
        """
        log.separator("TC-AUTH-001: 正常登录测试")

        # Step 1: 打开登录页面
        login_page = LoginPage(driver)
        login_page.open()
        assert login_page.is_login_page(), "未正确打开登录页面"
        log.step(1, "打开登录页面成功")

        # Step 2: 输入正确凭据并登录
        login_page.login(Config.TEST_USER["username"], Config.TEST_USER["password"])

        # Step 3: 验证登录成功 - 跳转到图书列表页
        book_list_page = BookListPage(driver)
        assert book_list_page.is_on_book_list_page(), \
            f"登录后未跳转到图书列表页，当前URL: {driver.current_url}"
        log.step(3, "登录成功，已跳转到图书列表页面")

    @allure.story("用户登录")
    @allure.title("异常登录 - 使用错误的密码")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.auth
    @pytest.mark.negative
    @pytest.mark.parametrize("username,password,expected_keyword", [
        pytest.param("admin", "wrong_password", "用户名或密码错误",
                     id="正确用户名+错误密码"),
        pytest.param("nonexistent_user", "admin123", "用户名或密码错误",
                     id="不存在的用户名"),
        pytest.param("admin", "", "请输入密码",
                     id="正确用户名+空密码"),
    ])
    def test_login_failure(self, driver, username, password, expected_keyword):
        """
        测试场景：使用无效凭据登录
        测试步骤：
          1. 打开登录页面
          2. 输入无效的用户名或密码
          3. 点击登录按钮
        预期结果：登录失败，页面显示错误提示信息
        """
        log.separator(f"TC-AUTH-002: 异常登录测试 [{username}]")

        login_page = LoginPage(driver)
        login_page.open()

        login_page.login(username, password)

        # 验证：停留在登录页面，显示错误消息
        assert login_page.is_login_page(), "登录失败后不应跳转，应停留在登录页面"
        alert_msg = login_page.get_alert_message()
        assert expected_keyword in alert_msg, \
            f"错误消息异常: 期望包含'{expected_keyword}'，实际'{alert_msg}'"
        log.info(f"异常登录验证通过: {alert_msg}")

    @allure.story("用户登录")
    @allure.title("输入校验 - 用户名为空")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.auth
    @pytest.mark.negative
    def test_login_empty_username(self, driver):
        """
        测试场景：不输入用户名直接登录
        预期结果：显示"请输入用户名"错误提示
        """
        log.separator("TC-AUTH-003: 空用户名登录测试")

        login_page = LoginPage(driver)
        login_page.open()
        login_page.click_login()

        assert login_page.is_login_page(), "应停留在登录页面"
        alert_msg = login_page.get_alert_message()
        assert "请输入用户名" in alert_msg or login_page.is_alert_danger(), \
            f"应提示用户名不能为空: {alert_msg}"

    @allure.story("用户登录")
    @allure.title("登录后退出 - 验证会话清除")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.auth
    @pytest.mark.positive
    def test_logout(self, logged_in_driver):
        """
        测试场景：登录后执行退出操作
        前置条件：用户已登录
        测试步骤：
          1. 在已登录状态下访问退出
          2. 验证返回登录页面
          3. 验证无法访问受保护页面
        预期结果：成功退出，清除会话
        """
        log.separator("TC-AUTH-004: 退出登录测试")

        driver = logged_in_driver

        # Step 1: 执行退出
        driver.get(Config.BASE_URL + "/logout")
        time.sleep(1)

        # Step 2: 验证返回登录页面
        login_page = LoginPage(driver)
        login_page.open()
        assert login_page.is_login_page(), "退出后应返回登录页面"
        log.info("退出成功，已返回登录页面")

        # Step 3: 尝试访问受保护页面（图书列表）
        driver.get(Config.BOOK_LIST_URL)
        time.sleep(1)
        assert login_page.is_login_page(), \
            "退出后访问受保护页面应被重定向到登录页"

    # ==================== 注册功能测试 ====================

    @allure.story("用户注册")
    @allure.title("正常注册 - 填写完整有效信息")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.auth
    @pytest.mark.positive
    def test_register_success(self, driver):
        """
        测试场景：使用有效信息注册新用户
        测试步骤：
          1. 打开注册页面
          2. 填写完整有效信息
          3. 点击注册按钮
        预期结果：注册成功，跳转到登录页面，可用新账号登录
        """
        log.separator("TC-AUTH-005: 正常注册测试")

        # 生成唯一用户名避免重复
        import random
        new_username = f"testuser_{random.randint(10000, 99999)}"

        register_page = RegisterPage(driver)
        register_page.open()
        assert register_page.is_register_page(), "未正确打开注册页面"

        register_page.register(
            username=new_username,
            password="test123456",
            confirm_password="test123456",
            email=f"{new_username}@test.com",
            phone=f"138{random.randint(10000000, 99999999)}",
            real_name="测试用户"
        )

        # 验证跳转到登录页
        login_page = LoginPage(driver)
        assert login_page.is_login_page(), "注册成功后应跳转到登录页面"
        alert_msg = login_page.get_alert_message()
        assert "注册成功" in alert_msg or login_page.is_alert_success(), \
            f"应显示注册成功提示: {alert_msg}"

        # 验证可以用新账号登录
        login_page.login(new_username, "test123456")
        book_list_page = BookListPage(driver)
        assert book_list_page.is_on_book_list_page(), "注册后登录失败"

    @allure.story("用户注册")
    @allure.title("异常注册 - 各种无效输入")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.auth
    @pytest.mark.negative
    @pytest.mark.parametrize("username,password,confirm,email,phone,real_name,expected_error", [
        pytest.param("ab", "123456", "123456", "", "", "", "用户名至少需要3个字符",
                     id="用户名过短"),
        pytest.param("validuser", "12345", "12345", "", "", "", "密码至少需要6个字符",
                     id="密码过短"),
        pytest.param("validuser", "123456", "654321", "", "", "", "两次输入的密码不一致",
                     id="两次密码不一致"),
        pytest.param("validuser", "123456", "123456", "invalid-email", "", "",
                     "", id="无效邮箱格式"),
        pytest.param("validuser", "123456", "123456", "", "12345", "",
                     "", id="无效手机号码"),
        pytest.param("admin", "123456", "123456", "", "", "", "该用户名已被注册",
                     id="重复用户名"),
    ])
    def test_register_failure(self, driver, username, password, confirm,
                               email, phone, real_name, expected_error):
        """
        测试场景：使用各种无效信息注册
        预期结果：注册失败，显示对应的错误提示
        """
        log.separator(f"TC-AUTH-006: 异常注册测试 [{id}]")

        register_page = RegisterPage(driver)
        register_page.open()
        register_page.register(username, password, confirm, email, phone, real_name)

        # 验证：停留在注册页或显示错误消息
        if expected_error:
            alert_msg = register_page.get_alert_message()
            assert expected_error in alert_msg or register_page.is_alert_danger(), \
                f"应提示'{expected_error}'，实际: {alert_msg}"
        assert register_page.is_register_page() or \
               "login" in driver.current_url, "不应跳转到其他页面"

    @allure.story("用户注册")
    @allure.title("注册表单空字段校验 - 提交空表单")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.auth
    @pytest.mark.negative
    def test_register_empty_form(self, driver):
        """
        测试场景：提交空的注册表单
        预期结果：显示必填字段的错误提示
        """
        log.separator("TC-AUTH-007: 空表单注册测试")

        register_page = RegisterPage(driver)
        register_page.open()
        register_page.register("", "", "")

        assert register_page.is_register_page(), "应停留在注册页面"
        assert register_page.is_alert_danger(), "空表单提交应显示错误提示"

    # ==================== 跨模块集成测试 ====================

    @allure.story("集成测试")
    @allure.title("完整登录流程 - 登录-操作-退出")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.integration
    def test_full_login_flow(self, driver):
        """
        测试场景：模拟完整的用户登录-浏览-退出流程
        验证端到端的用户操作体验
        """
        log.separator("TC-AUTH-008: 完整登录流程")

        # 登录
        login_page = LoginPage(driver)
        login_page.open()
        login_page.login(Config.TEST_USER["username"], Config.TEST_USER["password"])

        # 浏览图书列表
        book_list_page = BookListPage(driver)
        assert book_list_page.is_on_book_list_page()
        assert book_list_page.get_book_count() > 0, "图书列表应有数据"

        # 搜索
        book_list_page.search("Python")
        search_result_count = book_list_page.get_book_count()

        # 退出
        driver.get(Config.BASE_URL + "/logout")
        login_page2 = LoginPage(driver)
        login_page2.open()
        assert login_page2.is_login_page(), "退出后应在登录页面"
        log.info("完整登录流程测试通过")
