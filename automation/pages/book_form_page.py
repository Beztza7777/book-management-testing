"""
BookFormPage - 图书表单页面对象
===============================
封装添加/编辑图书页面的元素定位和操作，复用同一页面类处理两种操作。
"""

from selenium.webdriver.common.by import By

from automation.pages.base_page import BasePage
from automation.utils.config import Config


class BookFormPage(BasePage):
    """图书表单页面 PO 类（通过 action 参数区分添加/编辑）"""

    # ==================== URL ====================
    ADD_URL = Config.BOOK_ADD_URL

    # ==================== 元素定位器 ====================
    PAGE_HEADING = (By.TAG_NAME, "h4")

    # 表单字段
    TITLE_INPUT = (By.ID, "title")
    AUTHOR_INPUT = (By.ID, "author")
    ISBN_INPUT = (By.ID, "isbn")
    CATEGORY_SELECT = (By.ID, "category")
    DESCRIPTION_INPUT = (By.ID, "description")
    STOCK_INPUT = (By.ID, "stock")

    # 按钮
    SAVE_BUTTON = (By.ID, "btn-save-book")
    CANCEL_BUTTON = (By.ID, "btn-cancel")

    # 提示消息
    ALERT_MESSAGE = (By.CLASS_NAME, "alert")

    # ==================== 页面操作方法 ====================

    def open_add(self):
        """打开添加图书页面"""
        self.open_url(self.ADD_URL)

    def open_edit(self, book_id):
        """打开编辑图书页面

        Args:
            book_id: 图书ID
        """
        self.open_url(f"{Config.BOOK_LIST_URL}/{book_id}/edit")

    def get_page_heading(self):
        """获取页面标题文本"""
        return self.get_text(self.PAGE_HEADING, "页面标题")

    def fill_book_form(self, title=None, author=None, isbn=None, category=None,
                       description=None, stock=None):
        """填写图书表单（各字段可选，None 表示跳过该字段）

        Args:
            title: 书名（None=跳过）
            author: 作者（None=跳过）
            isbn: ISBN（None=跳过）
            category: 分类（None=跳过）
            description: 简介（None=跳过）
            stock: 库存数量（None=跳过）
        """
        self.logger.info(f"填写图书表单: 书名='{title}'")
        if title is not None:
            self.input_text(self.TITLE_INPUT, title, "书名输入框")
        if author is not None:
            self.input_text(self.AUTHOR_INPUT, author, "作者输入框")
        if isbn is not None:
            self.input_text(self.ISBN_INPUT, isbn, "ISBN输入框")
        if category is not None:
            from selenium.webdriver.support.ui import Select
            Select(self.find_element(self.CATEGORY_SELECT)).select_by_visible_text(category)
        if description is not None:
            self.input_text(self.DESCRIPTION_INPUT, description, "简介输入框")
        if stock is not None:
            self.input_text(self.STOCK_INPUT, stock, "库存数量输入框")

    def click_save(self):
        """点击保存按钮"""
        self.click(self.SAVE_BUTTON, "保存按钮")

    def click_cancel(self):
        """点击取消按钮"""
        self.click(self.CANCEL_BUTTON, "取消按钮")

    def add_book(self, title, author, isbn="", category="未分类",
                 description="", stock="1"):
        """完整添加图书操作

        Args:
            title: 书名
            author: 作者
            isbn: ISBN
            category: 分类
            description: 简介
            stock: 库存数量
        """
        self.fill_book_form(title, author, isbn, category, description, stock)
        self.click_save()

    def edit_book(self, title=None, author=None, isbn=None, category=None,
                  description=None, stock=None):
        """编辑图书操作（None 表示保留原值，不修改该字段）"""
        self.fill_book_form(title, author, isbn, category, description, stock)
        self.click_save()

    # ==================== 验证方法 ====================

    def is_book_form_page(self):
        """判断当前是否为图书表单页面"""
        return self.is_element_present(self.TITLE_INPUT) and \
               self.is_element_present(self.SAVE_BUTTON)

    def get_alert_message(self):
        """获取提示消息"""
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
