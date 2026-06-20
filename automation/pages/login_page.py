"""
LoginPage - 登录页面对象
========================
封装登录页面的元素定位和操作，提供登录、字段验证等方法。
"""

from selenium.webdriver.common.by import By

from automation.pages.base_page import BasePage
from automation.utils.config import Config


class LoginPage(BasePage):
    """登录页面 PO 类"""

    # ==================== URL ====================
    URL = Config.LOGIN_URL

    # ==================== 元素定位器 ====================
    # 页面标题
    PAGE_TITLE = (By.TAG_NAME, "h3")

    # 登录表单
    USERNAME_INPUT = (By.ID, "username")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-btn")

    # 导航链接
    REGISTER_LINK = (By.XPATH, "//a[contains(@href, 'register')]")

    # 错误提示
    ALERT_MESSAGE = (By.CLASS_NAME, "alert")
    USERNAME_ERROR = (By.ID, "username-error")
    PASSWORD_ERROR = (By.ID, "password-error")

    # 测试账号提示区域
    TEST_ACCOUNT_HINT = (By.CLASS_NAME, "bg-light")

    # ==================== 页面操作方法 ====================

    def open(self):
        """打开登录页面"""
        self.open_url(self.URL)
        self.wait_for_visible(self.USERNAME_INPUT, "用户名输入框")

    def enter_username(self, username):
        """输入用户名

        Args:
            username: 用户名
        """
        self.input_text(self.USERNAME_INPUT, username, "用户名输入框")

    def enter_password(self, password):
        """输入密码

        Args:
            password: 密码
        """
        self.input_text(self.PASSWORD_INPUT, password, "密码输入框")

    def click_login(self):
        """点击登录按钮"""
        self.click(self.LOGIN_BUTTON, "登录按钮")

    def login(self, username, password):
        """执行完整登录操作（组合方法）

        Args:
            username: 用户名
            password: 密码
        """
        self.logger.info(f"执行登录: 用户名={username}")
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()

    def click_register_link(self):
        """点击注册链接，跳转到注册页面"""
        self.click(self.REGISTER_LINK, "注册链接")

    # ==================== 验证方法 ====================

    def wait_for_visible(self, locator, description="元素"):
        """等待元素可见"""
        self.logger.debug(f"等待元素可见: {description}")
        self.find_element(locator)

    def is_login_page(self):
        """判断当前是否为登录页面

        Returns:
            bool
        """
        return self.is_element_present(self.USERNAME_INPUT) and \
               self.is_element_present(self.LOGIN_BUTTON)

    def get_alert_message(self):
        """获取页面提示消息

        Returns:
            str: 提示消息文本，若无消息则返回空字符串
        """
        try:
            return self.get_text(self.ALERT_MESSAGE, "提示消息")
        except Exception:
            return ""

    def is_alert_danger(self):
        """检查是否有错误(danger)提示

        Returns:
            bool
        """
        try:
            element = self.find_element(self.ALERT_MESSAGE)
            return "danger" in element.get_attribute("class")
        except Exception:
            return False

    def is_alert_success(self):
        """检查是否有成功(success)提示

        Returns:
            bool
        """
        try:
            element = self.find_element(self.ALERT_MESSAGE)
            return "success" in element.get_attribute("class")
        except Exception:
            return False

    def is_test_account_hint_visible(self):
        """检查测试账号提示是否可见

        Returns:
            bool
        """
        return self.is_element_visible(self.TEST_ACCOUNT_HINT)
