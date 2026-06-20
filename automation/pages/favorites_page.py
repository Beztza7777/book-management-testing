"""
FavoritesPage - 收藏列表页面对象
================================
封装收藏列表页面的元素定位和操作，包括查看收藏、取消收藏等。
"""

from selenium.webdriver.common.by import By

from automation.pages.base_page import BasePage
from automation.utils.config import Config


class FavoritesPage(BasePage):
    """收藏列表页面 PO 类"""

    # ==================== URL ====================
    URL = Config.FAVORITES_URL

    # ==================== 元素定位器 ====================
    PAGE_HEADING = (By.TAG_NAME, "h4")

    # 收藏表格
    FAVORITES_TABLE = (By.ID, "favorites-table")
    FAVORITE_ROWS = (By.CLASS_NAME, "favorite-row")

    # 取消收藏按钮
    REMOVE_BUTTONS = (By.CLASS_NAME, "btn-favorite-remove")

    # 空状态
    EMPTY_STATE = (By.ID, "empty-favorites")

    # 提示消息
    ALERT_MESSAGE = (By.CLASS_NAME, "alert")

    # ==================== 页面操作方法 ====================

    def open(self):
        """打开收藏列表页面"""
        self.open_url(self.URL)

    def is_on_favorites_page(self):
        """判断是否在收藏页面"""
        return self.is_element_present(self.FAVORITES_TABLE) or \
               self.is_element_present(self.EMPTY_STATE) or \
               "favorites" in self.get_current_url()

    def get_favorite_count(self):
        """获取收藏数量

        Returns:
            int: 收藏的图书数量
        """
        try:
            rows = self.find_elements(self.FAVORITE_ROWS)
            return len(rows)
        except Exception:
            return 0

    def remove_favorite(self, book_id):
        """取消指定图书的收藏

        Args:
            book_id: 图书ID
        """
        remove_btn = (By.CSS_SELECTOR, f".btn-favorite-remove[data-book-id='{book_id}']")
        self.click(remove_btn, f"取消收藏按钮(book_id={book_id})")

    def is_empty_state_visible(self):
        """检查空状态是否可见"""
        return self.is_element_visible(self.EMPTY_STATE)

    def is_favorite_present(self, book_id):
        """检查指定图书是否在收藏列表中

        Args:
            book_id: 图书ID

        Returns:
            bool
        """
        fav_row = (By.CSS_SELECTOR, f".favorite-row[data-book-id='{book_id}']")
        return self.is_element_present(fav_row)

    def get_alert_message(self):
        """获取提示消息"""
        try:
            return self.get_text(self.ALERT_MESSAGE, "提示消息")
        except Exception:
            return ""
