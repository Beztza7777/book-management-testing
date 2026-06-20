"""
ProfilePage - 个人中心页面对象
==============================
封装个人中心页面的元素定位和操作，包括个人信息编辑和密码修改。
"""

from selenium.webdriver.common.by import By

from automation.pages.base_page import BasePage
from automation.utils.config import Config


class ProfilePage(BasePage):
    """个人中心页面 PO 类"""

    # ==================== URL ====================
    URL = Config.PROFILE_URL

    # ==================== 元素定位器 ====================
    PAGE_HEADING = (By.CSS_SELECTOR, ".card-header.bg-primary h5")

    # 个人信息表单
    REAL_NAME_INPUT = (By.ID, "real_name")
    EMAIL_INPUT = (By.ID, "email")
    PHONE_INPUT = (By.ID, "phone")
    SAVE_PROFILE_BUTTON = (By.ID, "btn-save-profile")

    # 错误提示
    EMAIL_ERROR = (By.ID, "email-error")
    PHONE_ERROR = (By.ID, "phone-error")

    # 修改密码表单
    OLD_PASSWORD_INPUT = (By.ID, "old_password")
    NEW_PASSWORD_INPUT = (By.ID, "new_password")
    CONFIRM_PASSWORD_INPUT = (By.ID, "confirm_password")
    CONFIRM_PASSWORD_ERROR = (By.ID, "confirm-error")
    CHANGE_PASSWORD_BUTTON = (By.ID, "btn-change-password")

    # 账户信息
    ACCOUNT_INFO = (By.ID, "account-info")

    # 提示消息
    ALERT_MESSAGE = (By.CLASS_NAME, "alert")

    # ==================== 页面操作方法 ====================

    def open(self):
        """打开个人中心页面"""
        self.open_url(self.URL)

    def is_on_profile_page(self):
        """判断是否在个人中心页面"""
        return self.is_element_present(self.REAL_NAME_INPUT) and \
               self.is_element_present(self.SAVE_PROFILE_BUTTON)

    # ---- 个人信息 ----

    def update_profile(self, email="", phone="", real_name=""):
        """更新个人信息（非空字段才更新）

        Args:
            email: 邮箱
            phone: 手机号码
            real_name: 真实姓名
        """
        self.logger.info("更新个人信息")
        if real_name is not None:
            self.input_text(self.REAL_NAME_INPUT, real_name, "真实姓名")
        if email is not None:
            self.input_text(self.EMAIL_INPUT, email, "邮箱")
        if phone is not None:
            self.input_text(self.PHONE_INPUT, phone, "手机号码")
        self.click(self.SAVE_PROFILE_BUTTON, "保存修改按钮")

    def get_real_name_value(self):
        """获取真实姓名字段的值"""
        return self.get_attribute(self.REAL_NAME_INPUT, "value", "真实姓名")

    def get_email_value(self):
        """获取邮箱字段的值"""
        return self.get_attribute(self.EMAIL_INPUT, "value", "邮箱")

    def get_phone_value(self):
        """获取手机号码字段的值"""
        return self.get_attribute(self.PHONE_INPUT, "value", "手机号码")

    # ---- 修改密码 ----

    def change_password(self, old_password, new_password, confirm_password=""):
        """修改密码

        Args:
            old_password: 当前密码
            new_password: 新密码
            confirm_password: 确认新密码（默认等于新密码）
        """
        self.logger.info("修改密码")
        self.input_text(self.OLD_PASSWORD_INPUT, old_password, "当前密码")
        self.input_text(self.NEW_PASSWORD_INPUT, new_password, "新密码")
        confirm = confirm_password if confirm_password else new_password
        self.input_text(self.CONFIRM_PASSWORD_INPUT, confirm, "确认新密码")
        self.click(self.CHANGE_PASSWORD_BUTTON, "修改密码按钮")

    # ---- 验证 ----

    def is_email_error_shown(self):
        """检查邮箱错误提示是否显示"""
        return self.is_element_visible(self.EMAIL_ERROR)

    def is_phone_error_shown(self):
        """检查手机号码错误提示是否显示"""
        return self.is_element_visible(self.PHONE_ERROR)

    def is_confirm_password_error_shown(self):
        """检查确认密码错误提示是否显示"""
        return self.is_element_visible(self.CONFIRM_PASSWORD_ERROR)

    def is_account_info_visible(self):
        """检查账户信息区域是否可见"""
        return self.is_element_visible(self.ACCOUNT_INFO)

    def get_alert_message(self):
        """获取提示消息"""
        try:
            return self.get_text(self.ALERT_MESSAGE, "提示消息")
        except Exception:
            return ""

    def is_alert_success(self):
        """检查是否有成功提示"""
        try:
            element = self.find_element(self.ALERT_MESSAGE)
            return "success" in element.get_attribute("class")
        except Exception:
            return False

    def is_alert_danger(self):
        """检查是否有错误提示"""
        try:
            element = self.find_element(self.ALERT_MESSAGE)
            return "danger" in element.get_attribute("class")
        except Exception:
            return False
