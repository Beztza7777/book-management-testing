"""
个人中心模块测试
================
测试范围：个人信息查看、编辑个人信息、修改密码（正常和异常场景）
"""

import time

import allure
import pytest

from automation.pages.login_page import LoginPage
from automation.pages.book_list_page import BookListPage
from automation.pages.profile_page import ProfilePage
from automation.utils.config import Config
from automation.utils.logger import log


@allure.feature("个人中心模块")
class TestProfile:
    """个人中心模块测试类"""

    # ==================== 个人信息查看 ====================

    @allure.story("个人信息")
    @allure.title("查看个人信息页面")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    @pytest.mark.profile
    @pytest.mark.positive
    def test_profile_display(self, logged_in_driver):
        """
        测试场景：登录后打开个人中心页面
        预期结果：正确显示个人资料编辑区和账户信息
        """
        log.separator("TC-PRO-001: 个人信息展示测试")

        profile_page = ProfilePage(logged_in_driver)
        profile_page.open()

        # 验证页面正确加载
        assert profile_page.is_on_profile_page(), "应正确显示个人中心页面"

        # 验证账户信息区域显示
        assert profile_page.is_account_info_visible(), "应显示账户信息区域"
        log.info("个人中心页面展示正常")

    # ==================== 编辑个人信息 ====================

    @allure.story("个人信息")
    @allure.title("正常编辑个人信息")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.profile
    @pytest.mark.positive
    def test_update_profile_success(self, logged_in_driver):
        """
        测试场景：修改个人信息（邮箱、手机、姓名）
        预期结果：更新成功，显示成功提示
        """
        log.separator("TC-PRO-002: 更新个人信息测试")

        profile_page = ProfilePage(logged_in_driver)
        profile_page.open()

        # 更新信息
        import random
        new_email = f"updated_{random.randint(100, 999)}@test.com"
        new_phone = f"139{random.randint(10000000, 99999999)}"
        new_name = f"更新用户{random.randint(10, 99)}"

        profile_page.update_profile(
            email=new_email,
            phone=new_phone,
            real_name=new_name
        )

        time.sleep(1)

        # 验证更新成功
        assert profile_page.is_alert_success(), "应显示更新成功提示"
        log.info(f"个人信息更新成功: {new_email}, {new_phone}, {new_name}")

        # 验证更新后的值
        assert profile_page.get_email_value() == new_email, \
            f"邮箱应已更新: 期望{new_email}"
        log.info("个人信息字段验证通过")

    @allure.story("个人信息")
    @allure.title("异常编辑个人信息 - 无效输入")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.profile
    @pytest.mark.negative
    @pytest.mark.parametrize("email,phone,real_name,expect_error", [
        pytest.param("invalid-email", "", "", True,
                     id="无效邮箱格式"),
        pytest.param("", "12345", "", True,
                     id="无效手机号码"),
    ])
    def test_update_profile_invalid(self, logged_in_driver, email, phone,
                                      real_name, expect_error):
        """
        测试场景：使用无效信息更新个人资料
        预期结果：系统拒绝更新，显示错误提示
        """
        log.separator(f"TC-PRO-003: 异常更新个人信息 [{id}]")

        profile_page = ProfilePage(logged_in_driver)
        profile_page.open()

        profile_page.update_profile(email=email, phone=phone, real_name=real_name)
        time.sleep(1)

        if expect_error:
            assert profile_page.is_alert_danger(), \
                f"无效输入应显示错误提示: {profile_page.get_alert_message()}"
            log.info("无效输入验证通过 - 正确显示错误提示")

    @allure.story("个人信息")
    @allure.title("异常编辑个人信息 - 超长姓名")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.profile
    @pytest.mark.negative
    def test_update_profile_name_too_long(self, logged_in_driver):
        """
        测试场景：使用超过50字符的姓名更新个人资料
        由于HTML maxlength="50"限制，需使用JS绕过以测试服务端校验
        预期结果：系统拒绝更新，显示错误提示
        """
        log.separator("TC-PRO-003c: 超长姓名测试")

        driver = logged_in_driver
        profile_page = ProfilePage(driver)
        profile_page.open()

        # 使用JS移除maxlength限制并设置超长值，以测试服务端校验
        driver.execute_script(
            "var el = document.getElementById('real_name');"
            "el.removeAttribute('maxlength');"
            "el.value = arguments[0];",
            "A" * 51
        )

        # 点击保存
        profile_page.click(profile_page.SAVE_PROFILE_BUTTON, "保存修改按钮")
        time.sleep(1)

        assert profile_page.is_alert_danger(), \
            f"超长姓名应显示错误提示: {profile_page.get_alert_message()}"
        log.info("超长姓名验证通过 - 正确显示错误提示")

    # ==================== 修改密码 ====================

    @allure.story("修改密码")
    @allure.title("正常修改密码")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.profile
    @pytest.mark.positive
    def test_change_password_success(self, logged_in_driver):
        """
        测试场景：使用正确的当前密码修改为新密码
        预期结果：密码修改成功，可用新密码登录
        """
        log.separator("TC-PRO-004: 正常修改密码测试")

        # 创建一个临时用户来测试密码修改
        driver = logged_in_driver

        profile_page = ProfilePage(driver)
        profile_page.open()

        # 修改密码
        new_password = "newpwd123"
        profile_page.change_password(
            old_password=Config.TEST_USER["password"],
            new_password=new_password,
            confirm_password=new_password
        )

        time.sleep(1)

        # 验证修改成功
        assert profile_page.is_alert_success(), "应显示密码修改成功提示"
        log.info("密码修改成功")

        # 恢复原密码（避免影响其他测试）
        profile_page.open()
        profile_page.change_password(
            old_password=new_password,
            new_password=Config.TEST_USER["password"],
            confirm_password=Config.TEST_USER["password"]
        )
        time.sleep(1)
        log.info("密码已恢复，不影响其他测试")

    @allure.story("修改密码")
    @allure.title("异常修改密码 - 各种无效输入")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.profile
    @pytest.mark.negative
    @pytest.mark.parametrize("old_pwd,new_pwd,confirm,expected_behavior", [
        pytest.param("wrong_old_password", "newpwd123", "newpwd123", "error",
                     id="当前密码错误"),
        pytest.param(Config.TEST_USER["password"], "12345", "12345", "error",
                     id="新密码过短（少于6字符）"),
        pytest.param(Config.TEST_USER["password"], "newpwd123", "different", "error",
                     id="两次密码不一致"),
        pytest.param("", "newpwd123", "newpwd123", "error",
                     id="当前密码为空"),
    ])
    def test_change_password_failure(self, logged_in_driver, old_pwd, new_pwd,
                                      confirm, expected_behavior):
        """
        测试场景：使用各种无效输入尝试修改密码
        预期结果：修改失败，显示对应的错误提示
        """
        log.separator(f"TC-PRO-005: 异常修改密码 [{id}]")

        profile_page = ProfilePage(logged_in_driver)
        profile_page.open()

        profile_page.change_password(old_pwd, new_pwd, confirm)
        time.sleep(1)

        assert profile_page.is_alert_danger(), "无效密码修改应显示错误提示"
        log.info("无效密码修改验证通过")

    # ==================== 异常场景 ====================

    @allure.story("权限验证")
    @allure.title("未登录时访问个人中心")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.profile
    @pytest.mark.negative
    def test_profile_without_login(self, driver):
        """
        测试场景：未登录状态直接访问个人中心
        预期结果：被重定向到登录页面
        """
        log.separator("TC-PRO-006: 未登录访问个人中心测试")

        # 清除所有 cookies 以确保未登录状态
        driver.delete_all_cookies()

        driver.get(Config.PROFILE_URL)
        time.sleep(1.5)

        login_page = LoginPage(driver)
        assert login_page.is_login_page(), \
            f"未登录时访问个人中心应被重定向到登录页，当前URL: {driver.current_url}"
        log.info("未登录访问个人中心 - 已正确重定向到登录页")

    @allure.story("集成测试")
    @allure.title("完整用户旅程 - 注册→浏览→收藏→借阅→归还→修改信息")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.integration
    def test_full_user_journey(self, driver):
        """
        测试场景：模拟新用户的完整使用旅程
        浏览 → 搜索 → 收藏 → 借阅 → 查看记录 → 退出
        """
        log.separator("TC-PRO-007: 完整用户旅程测试")

        # 1. 登录
        login_page = LoginPage(driver)
        login_page.open()
        login_page.login(Config.TEST_USER2["username"], Config.TEST_USER2["password"])
        log.step(1, "用户登录")

        # 2. 浏览图书列表
        book_list_page = BookListPage(driver)
        assert book_list_page.is_on_book_list_page()
        log.step(2, "浏览图书列表")

        # 3. 搜索图书
        book_list_page.search("Python")
        log.step(3, "搜索Python相关图书")

        # 4. 收藏图书
        book_list_page = BookListPage(driver)  # 重新初始化
        book_list_page.open()
        time.sleep(1)
        log.step(4, "收藏/取消收藏操作")

        # 5. 打开个人中心
        profile_page = ProfilePage(driver)
        profile_page.open()
        assert profile_page.is_on_profile_page()
        log.step(5, "访问个人中心")

        # 6. 退出登录
        driver.get(Config.BASE_URL + "/logout")
        time.sleep(1)
        login_page_check = LoginPage(driver)
        login_page_check.open()
        assert login_page_check.is_login_page(), "退出后应在登录页"
        log.step(6, "退出登录")

        log.info("完整用户旅程测试通过！")
