"""
BookListPage - 图书列表页面对象
===============================
封装图书列表页面的元素定位和操作，包括搜索、筛选、分页、收藏切换、借阅等。
"""

from selenium.webdriver.common.by import By

from automation.pages.base_page import BasePage
from automation.utils.config import Config


class BookListPage(BasePage):
    """图书列表页面 PO 类"""

    # ==================== URL ====================
    URL = Config.BOOK_LIST_URL

    # ==================== 元素定位器 ====================
    # 页面标题
    PAGE_HEADING = (By.TAG_NAME, "h4")

    # 添加图书按钮
    ADD_BOOK_BUTTON = (By.ID, "btn-add-book")

    # 搜索和筛选
    SEARCH_INPUT = (By.ID, "search-input")
    CATEGORY_SELECT = (By.ID, "category-select")
    SEARCH_BUTTON = (By.ID, "btn-search")
    SEARCH_ERROR = (By.CSS_SELECTOR, "form .text-danger")

    # 图书列表
    BOOK_LIST = (By.ID, "book-list")
    BOOK_CARD_ITEMS = (By.CLASS_NAME, "book-card-item")

    # 结果统计
    RESULT_COUNT = (By.ID, "result-count")

    # 空状态提示
    EMPTY_STATE = (By.ID, "empty-state")

    # 分页
    PAGINATION = (By.ID, "pagination")
    PAGE_NUMBERS = (By.CLASS_NAME, "page-num")

    # 操作按钮（需要配合索引或数据属性使用）
    BORROW_BUTTONS = (By.CLASS_NAME, "btn-borrow")
    FAVORITE_TOGGLE_BUTTONS = (By.CLASS_NAME, "btn-favorite-toggle")
    EDIT_BUTTONS = (By.CLASS_NAME, "btn-edit")
    DELETE_BUTTONS = (By.CLASS_NAME, "btn-delete-book")

    # 提示消息
    ALERT_MESSAGE = (By.CLASS_NAME, "alert")

    # ==================== 页面操作方法 ====================

    def open(self):
        """打开图书列表页面"""
        self.open_url(self.URL)

    def is_on_book_list_page(self):
        """判断当前是否为图书列表页面

        Returns:
            bool
        """
        return self.is_element_present(self.BOOK_LIST) or \
               self.is_element_present(self.EMPTY_STATE) or \
               "books" in self.get_current_url()

    def click_add_book(self):
        """点击添加图书按钮"""
        self.click(self.ADD_BOOK_BUTTON, "添加图书按钮")

    # ---- 搜索与筛选 ----

    def search(self, keyword):
        """按关键词搜索图书

        Args:
            keyword: 搜索关键词
        """
        self.logger.info(f"搜索图书: 关键词='{keyword}'")
        self.input_text(self.SEARCH_INPUT, keyword, "搜索输入框")
        self.click(self.SEARCH_BUTTON, "搜索按钮")

    def search_empty_keyword(self):
        """搜索空关键词（测试边界情况）"""
        self.input_text(self.SEARCH_INPUT, "", "搜索输入框")
        self.click(self.SEARCH_BUTTON, "搜索按钮")

    def search_overly_long_keyword(self):
        """搜索超长关键词（测试边界情况）"""
        long_keyword = "A" * 101
        self.input_text(self.SEARCH_INPUT, long_keyword, "搜索输入框")
        self.click(self.SEARCH_BUTTON, "搜索按钮")

    def filter_by_category(self, category):
        """按分类筛选图书

        Args:
            category: 分类名称
        """
        self.logger.info(f"筛选分类: '{category}'")
        from selenium.webdriver.support.ui import Select
        select = Select(self.find_element(self.CATEGORY_SELECT))
        select.select_by_visible_text(category)
        self.click(self.SEARCH_BUTTON, "搜索按钮")

    # ---- 图书操作 ----

    def get_book_count(self):
        """获取当前显示的图书数量

        Returns:
            int: 图书卡片数量
        """
        try:
            cards = self.find_elements(self.BOOK_CARD_ITEMS)
            return len(cards)
        except Exception:
            return 0

    def get_result_count_text(self):
        """获取结果统计文本

        Returns:
            str
        """
        return self.get_text(self.RESULT_COUNT, "结果统计")

    def get_book_title(self, book_id):
        """获取指定图书的标题

        Args:
            book_id: 图书ID

        Returns:
            str: 图书标题
        """
        locator = (By.ID, f"book-title-{book_id}")
        return self.get_text(locator, f"图书{book_id}标题")

    def click_borrow(self, book_id):
        """点击借阅按钮

        Args:
            book_id: 图书ID
        """
        borrow_btn = (By.CSS_SELECTOR, f".btn-borrow[data-book-id='{book_id}']")
        self.scroll_to_element(borrow_btn)
        self.click(borrow_btn, f"图书{book_id}借阅按钮")

    def click_favorite_toggle(self, book_id):
        """点击收藏/取消收藏按钮

        Args:
            book_id: 图书ID
        """
        fav_btn = (By.CSS_SELECTOR, f".btn-favorite-toggle[data-book-id='{book_id}']")
        self.scroll_to_element(fav_btn)
        self.click(fav_btn, f"图书{book_id}收藏按钮")

    def click_edit(self, book_id):
        """点击编辑按钮

        Args:
            book_id: 图书ID
        """
        edit_btn = (By.CSS_SELECTOR, f".btn-edit[data-book-id='{book_id}']")
        self.scroll_to_element(edit_btn)
        self.click(edit_btn, f"图书{book_id}编辑按钮")

    def click_delete(self, book_id):
        """点击删除按钮（不处理确认弹窗）

        Args:
            book_id: 图书ID
        """
        del_btn = (By.CSS_SELECTOR, f".btn-delete-book[data-book-id='{book_id}']")
        self.scroll_to_element(del_btn)
        self.click(del_btn, f"图书{book_id}删除按钮")

    def click_page(self, page_number):
        """点击指定页码

        Args:
            page_number: 页码
        """
        page_link = (By.CSS_SELECTOR, f".page-num[data-page='{page_number}']")
        self.click(page_link, f"第{page_number}页")

    def get_stock_badge_text(self, book_id):
        """获取库存徽章文本

        Args:
            book_id: 图书ID

        Returns:
            str
        """
        locator = (By.ID, f"stock-badge-{book_id}")
        return self.get_text(locator, f"图书{book_id}库存")

    # ---- 验证 ----

    def is_empty_state_visible(self):
        """检查空状态提示是否可见"""
        return self.is_element_visible(self.EMPTY_STATE)

    def is_pagination_visible(self):
        """检查分页是否可见"""
        return self.is_element_visible(self.PAGINATION)

    def get_alert_message(self):
        """获取提示消息文本"""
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

    def is_alert_warning(self):
        """检查是否有警告提示"""
        try:
            element = self.find_element(self.ALERT_MESSAGE)
            return "warning" in element.get_attribute("class")
        except Exception:
            return False

    def get_search_error_text(self):
        """获取搜索错误提示文本"""
        try:
            return self.get_text(self.SEARCH_ERROR, "搜索错误提示")
        except Exception:
            return ""
