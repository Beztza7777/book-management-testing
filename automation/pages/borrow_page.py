"""
BorrowPage - 借阅记录页面对象
=============================
封装借阅记录页面的元素定位和操作，包括查看借阅、归还图书、状态验证等。
"""

from selenium.webdriver.common.by import By

from automation.pages.base_page import BasePage
from automation.utils.config import Config


class BorrowPage(BasePage):
    """借阅记录页面 PO 类"""

    # ==================== URL ====================
    URL = Config.BORROWS_URL

    # ==================== 元素定位器 ====================
    PAGE_HEADING = (By.TAG_NAME, "h4")

    # 借阅表格
    BORROW_TABLE = (By.ID, "borrow-table")
    BORROW_ROWS = (By.CLASS_NAME, "borrow-row")

    # 归还按钮
    RETURN_BUTTONS = (By.CLASS_NAME, "btn-return")

    # 状态徽章
    STATUS_BADGE_BORROWED = (By.CLASS_NAME, "status-badge-borrowed")
    STATUS_BADGE_RETURNED = (By.CLASS_NAME, "status-badge-returned")
    STATUS_BADGE_OVERDUE = (By.CLASS_NAME, "status-badge-overdue")

    # 空状态
    EMPTY_STATE = (By.ID, "empty-borrows")

    # 提示消息
    ALERT_MESSAGE = (By.CLASS_NAME, "alert")

    # ==================== 页面操作方法 ====================

    def open(self):
        """打开借阅记录页面"""
        self.open_url(self.URL)

    def is_on_borrow_page(self):
        """判断是否在借阅页面"""
        return self.is_element_present(self.BORROW_TABLE) or \
               self.is_element_present(self.EMPTY_STATE) or \
               "borrows" in self.get_current_url()

    def get_borrow_count(self):
        """获取借阅记录数量

        Returns:
            int
        """
        try:
            rows = self.find_elements(self.BORROW_ROWS)
            return len(rows)
        except Exception:
            return 0

    def return_book(self, borrow_id):
        """归还指定借阅的图书

        Args:
            borrow_id: 借阅记录ID
        """
        return_btn = (By.CSS_SELECTOR, f".btn-return[data-borrow-id='{borrow_id}']")
        self.click(return_btn, f"归还按钮(borrow_id={borrow_id})")

    def is_borrow_row_present(self, borrow_id):
        """检查指定借阅记录是否存在

        Args:
            borrow_id: 借阅记录ID

        Returns:
            bool
        """
        borrow_row = (By.ID, f"borrow-row-{borrow_id}")
        return self.is_element_present(borrow_row)

    def is_empty_state_visible(self):
        """检查空状态是否可见"""
        return self.is_element_visible(self.EMPTY_STATE)

    def get_status_badge_text(self):
        """获取第一个状态徽章文本

        Returns:
            str: 状态文本，如"借阅中"、"已归还"、"已逾期"
        """
        try:
            badge = self.find_element(self.STATUS_BADGE_BORROWED)
            return badge.text.strip()
        except Exception:
            try:
                badge = self.find_element(self.STATUS_BADGE_RETURNED)
                return badge.text.strip()
            except Exception:
                try:
                    badge = self.find_element(self.STATUS_BADGE_OVERDUE)
                    return badge.text.strip()
                except Exception:
                    return ""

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

    def is_alert_warning(self):
        """检查是否有警告提示"""
        try:
            element = self.find_element(self.ALERT_MESSAGE)
            return "warning" in element.get_attribute("class")
        except Exception:
            return False

    def is_alert_danger(self):
        """检查是否有错误提示"""
        try:
            element = self.find_element(self.ALERT_MESSAGE)
            return "danger" in element.get_attribute("class")
        except Exception:
            return False
