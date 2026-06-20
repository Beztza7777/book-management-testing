"""
RegisterPage - 注册页面对象
===========================
封装注册页面的元素定位和操作，提供注册、字段验证等方法。
"""

from selenium.webdriver.common.by import By

from automation.pages.base_page import BasePage
from automation.utils.config import Config


class RegisterPage(BasePage):
    """注册页面 PO 类"""

    # ==================== URL ====================
    URL = Config.REGISTER_URL

    # ==================== 元素定位器 ====================
    PAGE_TITLE = (By.TAG_NAME, "h3")

    # 注册表单输入框
    USERNAME_INPUT = (By.ID, "username")
    REAL_NAME_INPUT = (By.ID, "real_name")
    EMAIL_INPUT = (By.ID, "email")
    PHONE_INPUT = (By.ID, "phone")
    PASSWORD_INPUT = (By.ID, "password")
    CONFIRM_PASSWORD_INPUT = (By.ID, "confirm_password")

    # 表单提示文本
    USERNAME_HINT = (By.ID, "username-hint")

    # 错误反馈
    EMAIL_ERROR = (By.ID, "email-error")
    PHONE_ERROR = (By.ID, "phone-error")
    CONFIRM_PASSWORD_ERROR = (By.ID, "confirm-error")

    # 按钮
    REGISTER_BUTTON = (By.ID, "register-btn")

    # 导航链接
    LOGIN_LINK = (By.XPATH, "//a[contains(@href, 'login')]")

    # 提示消息
    ALERT_MESSAGE = (By.CLASS_NAME, "alert")

    # ==================== 页面操作方法 ====================

    def open(self):
        """打开注册页面"""
        self.open_url(self.URL)
        self.wait_for_visible(self.USERNAME_INPUT, "用户名输入框")

    def fill_registration_form(self, username, password, confirm_password="",
                                email="", phone="", real_name=""):
        """填写完整注册表单（组合方法）

        Args:
            username: 用户名
            password: 密码
            confirm_password: 确认密码（默认等于密码）
            email: 邮箱
            phone: 手机号码
            real_name: 真实姓名
        """
        self.logger.info(f"填写注册表单: 用户名={username}")
        self.input_text(self.USERNAME_INPUT, username, "用户名输入框")

        if real_name:
            self.input_text(self.REAL_NAME_INPUT, real_name, "真实姓名输入框")

        if email:
            self.input_text(self.EMAIL_INPUT, email, "邮箱输入框")

        if phone:
            self.input_text(self.PHONE_INPUT, phone, "手机号码输入框")

        self.input_text(self.PASSWORD_INPUT, password, "密码输入框")

        confirm = confirm_password if confirm_password else password
        self.input_text(self.CONFIRM_PASSWORD_INPUT, confirm, "确认密码输入框")

    def click_register(self):
        """点击注册按钮"""
        self.click(self.REGISTER_BUTTON, "注册按钮")

    def register(self, username, password, confirm_password="",
                 email="", phone="", real_name=""):
        """执行完整注册操作

        Args:
            username: 用户名
            password: 密码
            confirm_password: 确认密码
            email: 邮箱
            phone: 手机号码
            real_name: 真实姓名
        """
        self.fill_registration_form(username, password, confirm_password,
                                    email, phone, real_name)
        self.click_register()

    def click_login_link(self):
        """点击已有账号登录链接"""
        self.click(self.LOGIN_LINK, "登录链接")

    # ==================== 验证方法 ====================

    def wait_for_visible(self, locator, description="元素"):
        """等待元素可见"""
        self.find_element(locator)

    def is_register_page(self):
        """判断当前是否为注册页面"""
        return self.is_element_present(self.USERNAME_INPUT) and \
               self.is_element_present(self.REGISTER_BUTTON)

    def get_alert_message(self):
        """获取页面提示消息"""
        try:
            return self.get_text(self.ALERT_MESSAGE, "提示消息")
        except Exception:
            return ""

    def is_alert_danger(self):
        """检查是否有错误提示"""
        try:
            element = self.find_element(self.ALERT_MESSAGE)
            return "danger" in element.get_attribute("class")
        except Exception:
            return False

    def is_alert_success(self):
        """检查是否有成功提示"""
        try:
            element = self.find_element(self.ALERT_MESSAGE)
            return "success" in element.get_attribute("class")
        except Exception:
            return False

    def get_username_hint(self):
        """获取用户名输入框的提示文本"""
        return self.get_text(self.USERNAME_HINT, "用户名提示")

    def is_confirm_password_error_shown(self):
        """检查确认密码错误提示是否显示"""
        return self.is_element_visible(self.CONFIRM_PASSWORD_ERROR)
