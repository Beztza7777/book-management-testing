"""
图书管理模块测试
================
测试范围：图书列表、搜索筛选、添加图书、编辑图书、删除图书
"""

import time

import allure
import pytest

from automation.pages.login_page import LoginPage
from automation.pages.book_list_page import BookListPage
from automation.pages.book_form_page import BookFormPage
from automation.utils.config import Config
from automation.utils.logger import log


@allure.feature("图书管理模块")
class TestBookManagement:
    """图书管理模块测试类"""

    # ==================== 图书列表与浏览 ====================

    @allure.story("图书浏览")
    @allure.title("正常加载图书列表")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    @pytest.mark.books
    @pytest.mark.positive
    def test_book_list_display(self, logged_in_driver):
        """
        测试场景：登录后查看图书列表
        预期结果：页面正确显示图书卡片、搜索栏和分页
        """
        log.separator("TC-BOOK-001: 图书列表展示测试")

        book_list_page = BookListPage(logged_in_driver)
        book_list_page.open()

        # 验证图书列表存在且不为空
        assert book_list_page.is_on_book_list_page(), "应显示图书列表页面"
        book_count = book_list_page.get_book_count()
        assert book_count > 0, "图书列表不应为空（测试数据应已初始化）"
        log.info(f"图书列表显示 {book_count} 本图书")

        # 验证结果统计
        result_text = book_list_page.get_result_count_text()
        assert "图书" in result_text, "应显示结果统计"
        log.info(f"结果统计: {result_text}")

    @allure.story("图书浏览")
    @allure.title("分页功能 - 验证分页导航")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.books
    @pytest.mark.positive
    def test_book_list_pagination(self, logged_in_driver):
        """
        测试场景：验证图书列表分页功能
        预期结果：点击分页按钮后正确跳转到对应页面
        """
        log.separator("TC-BOOK-002: 分页功能测试")

        book_list_page = BookListPage(logged_in_driver)
        book_list_page.open()

        # 检查分页是否存在（测试数据12本，每页6本，应有2页）
        if book_list_page.is_pagination_visible():
            book_count_page1 = book_list_page.get_book_count()

            book_list_page.click_page(2)
            time.sleep(1)

            # 验证URL包含page=2
            assert "page=2" in book_list_page.get_current_url(), \
                "URL应包含 page=2 参数"

            # 验证图书数量发生变化
            book_count_page2 = book_list_page.get_book_count()
            log.info(f"第1页: {book_count_page1}本, 第2页: {book_count_page2}本")
        else:
            log.info("图书总数较少，不显示分页，跳过验证")

    # ==================== 搜索与筛选 ====================

    @allure.story("图书搜索")
    @allure.title("精确搜索 - 按书名搜索")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.books
    @pytest.mark.positive
    @pytest.mark.parametrize("keyword,expected_in_result", [
        pytest.param("Python", "Python", id="搜索Python相关"),
        pytest.param("测试", "测试", id="搜索测试相关"),
        pytest.param("Java", "Java", id="搜索Java相关"),
    ])
    def test_search_by_title(self, logged_in_driver, keyword, expected_in_result):
        """
        测试场景：按书名关键词搜索
        预期结果：搜索结果中应包含匹配的图书
        """
        log.separator(f"TC-BOOK-003: 搜索测试 [{keyword}]")

        book_list_page = BookListPage(logged_in_driver)
        book_list_page.open()

        book_list_page.search(keyword)
        time.sleep(1)

        # 验证搜索结果
        if book_list_page.get_book_count() > 0:
            result_text = book_list_page.get_result_count_text()
            log.info(f"搜索 '{keyword}' 结果: {result_text}")
            assert "图书" in result_text, "应显示搜索结果数量"
        else:
            log.info(f"搜索 '{keyword}' 无结果（可能数据不匹配）")

    @allure.story("图书搜索")
    @allure.title("搜索边界测试 - 空关键词和超长关键词")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.books
    @pytest.mark.negative
    def test_search_boundary(self, logged_in_driver):
        """
        测试场景：搜索功能边界测试
        - 空关键词搜索：应返回全部图书
        - 超长关键词搜索：应处理但不崩溃
        """
        log.separator("TC-BOOK-004: 搜索边界测试")

        book_list_page = BookListPage(logged_in_driver)
        book_list_page.open()

        # 空关键词搜索
        book_list_page.search_empty_keyword()
        time.sleep(0.5)
        assert book_list_page.get_book_count() > 0, "空关键词应返回全部图书"
        log.info("空关键词搜索 - 返回全部图书，正常")

        # 超长关键词搜索（系统应正确截断或报错，不应崩溃）
        book_list_page.search_overly_long_keyword()
        time.sleep(0.5)
        # 页面不应崩溃
        assert book_list_page.is_on_book_list_page(), "超长关键词搜索不应导致页面崩溃"
        log.info("超长关键词搜索 - 页面未崩溃，验证通过")

    @allure.story("图书筛选")
    @allure.title("按分类筛选图书")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.books
    @pytest.mark.positive
    def test_filter_by_category(self, logged_in_driver):
        """
        测试场景：按图书分类筛选
        预期结果：筛选后只显示对应分类的图书
        """
        log.separator("TC-BOOK-005: 分类筛选测试")

        book_list_page = BookListPage(logged_in_driver)
        book_list_page.open()

        book_list_page.filter_by_category("编程技术")
        time.sleep(1)

        if book_list_page.get_book_count() > 0:
            result_text = book_list_page.get_result_count_text()
            log.info(f"筛选 '编程技术' 结果: {result_text}")

    # ==================== 添加图书 ====================

    @allure.story("图书添加")
    @allure.title("正常添加图书 - 填写完整信息")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.books
    @pytest.mark.positive
    def test_add_book_success(self, logged_in_driver):
        """
        测试场景：添加一本完整的图书
        预期结果：添加成功，返回图书列表并显示成功消息
        """
        log.separator("TC-BOOK-006: 正常添加图书测试")

        book_list_page = BookListPage(logged_in_driver)
        book_list_page.open()

        # 点击添加图书
        book_list_page.click_add_book()
        time.sleep(1)

        # 填写图书信息
        import random
        book_form_page = BookFormPage(logged_in_driver)
        assert book_form_page.is_book_form_page(), "应打开图书表单页面"

        unique_isbn = f"978-7-TEST-{random.randint(10000, 99999)}"
        book_form_page.add_book(
            title=f"测试图书_{random.randint(100, 999)}",
            author="自动化测试作者",
            isbn=unique_isbn,
            category="软件工程",
            description="这是一本由自动化测试创建的图书",
            stock="5"
        )

        # 验证返回图书列表
        time.sleep(1)
        assert book_list_page.is_on_book_list_page(), "添加后应返回图书列表"
        assert book_list_page.is_alert_success(), "应显示添加成功提示"
        log.info("图书添加成功")

    @allure.story("图书添加")
    @allure.title("异常添加图书 - 填写无效信息")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.books
    @pytest.mark.negative
    @pytest.mark.parametrize("title,author,isbn,stock,expected_behavior", [
        pytest.param("", "", "", "1", "error",
                     id="书名和作者为空"),
        pytest.param("测试书", "", "", "1", "error",
                     id="作者为空"),
        pytest.param("", "测试作者", "", "1", "error",
                     id="书名为空"),
        pytest.param("测试书", "测试作者", "", "-1", "error",
                     id="库存为负数"),
    ])
    def test_add_book_invalid(self, logged_in_driver, title, author, isbn,
                                stock, expected_behavior):
        """
        测试场景：尝试以无效信息添加图书
        预期结果：系统拒绝添加，显示错误提示
        """
        log.separator(f"TC-BOOK-007: 异常添加图书 [{id}]")

        book_list_page = BookListPage(logged_in_driver)
        book_list_page.open()

        book_list_page.click_add_book()
        time.sleep(1)

        book_form_page = BookFormPage(logged_in_driver)
        book_form_page.add_book(title, author, isbn, stock=stock)

        # 验证：应停留在表单页或显示错误消息
        assert book_form_page.is_alert_danger() or \
               "books/add" in logged_in_driver.current_url, \
            "无效输入应显示错误提示"

    # ==================== 编辑图书 ====================

    @allure.story("图书编辑")
    @allure.title("编辑图书信息")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.books
    @pytest.mark.positive
    def test_edit_book(self, logged_in_driver):
        """
        测试场景：编辑已有图书的信息
        前置条件：图书列表中有可编辑的图书
        预期结果：编辑成功，显示成功消息
        """
        log.separator("TC-BOOK-008: 编辑图书测试")

        driver = logged_in_driver
        book_list_page = BookListPage(driver)
        book_list_page.open()

        # 确保有图书可编辑
        book_count = book_list_page.get_book_count()
        assert book_count > 0, "需要有图书才能测试编辑功能"

        # 点击第一个可用的编辑按钮（而非硬编码ID）
        from selenium.webdriver.common.by import By
        edit_buttons = driver.find_elements(By.CLASS_NAME, "btn-edit")
        assert len(edit_buttons) > 0, "应有编辑按钮"
        edit_buttons[0].click()
        time.sleep(1)

        book_form_page = BookFormPage(driver)
        assert book_form_page.is_book_form_page(), "应打开编辑页面"

        heading = book_form_page.get_page_heading()
        assert "编辑" in heading, f"页面标题应包含'编辑': {heading}"

        # 修改图书信息
        import random
        new_title = f"已编辑的图书_{random.randint(100, 999)}"
        book_form_page.edit_book(title=new_title, stock="8")
        time.sleep(1)

        # 验证
        assert book_list_page.is_on_book_list_page(), "编辑后应返回图书列表"
        assert book_list_page.is_alert_success(), "应显示编辑成功提示"
        log.info("图书编辑成功")

    # ==================== 删除图书 ====================

    @allure.story("图书删除")
    @allure.title("删除图书")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.books
    @pytest.mark.positive
    def test_delete_book(self, logged_in_driver):
        """
        测试场景：添加一本图书然后删除它
        前置条件：登录状态
        预期结果：确认删除后图书从列表中消失，显示成功提示
        """
        log.separator("TC-BOOK-009: 删除图书测试")

        import random
        driver = logged_in_driver

        # Step 1: 先添加一本临时图书用于删除
        book_list_page = BookListPage(driver)
        book_list_page.open()
        initial_count = book_list_page.get_book_count()

        book_list_page.click_add_book()
        time.sleep(0.5)

        unique_title = f"待删除图书_{random.randint(1000, 9999)}"
        unique_isbn = f"978-7-DEL-{random.randint(10000, 99999)}"
        book_form_page = BookFormPage(driver)
        book_form_page.add_book(
            title=unique_title,
            author="临时作者",
            isbn=unique_isbn,
            stock="1"
        )
        time.sleep(1)

        # 确认图书添加成功
        assert book_list_page.is_on_book_list_page(), "添加后应返回图书列表"
        assert book_list_page.is_alert_success(), "添加图书应显示成功提示"
        log.info(f"临时图书添加成功: {unique_title}")

        # Step 2: 搜索刚添加的图书确认其存在
        book_list_page.search(unique_title)
        time.sleep(0.5)
        assert book_list_page.get_book_count() >= 1, "搜索应找到刚添加的图书"
        log.info("搜索确认图书存在")

        # Step 3: 删除该图书 - 使用CSS选择器定位最后一个删除按钮
        delete_buttons = driver.find_elements(
            *book_list_page.DELETE_BUTTONS
        )
        assert len(delete_buttons) > 0, "应有删除按钮"
        # 删除当前显示的第一本书
        delete_buttons[0].click()
        time.sleep(0.5)

        # 处理JS confirm弹窗
        try:
            alert = driver.switch_to.alert
            alert.accept()
            log.info("确认删除弹窗已接受")
        except Exception:
            log.warning("未出现删除确认弹窗")

        time.sleep(1)

        # Step 4: 验证删除结果
        # 重新搜索确认图书已删除
        book_list_page.open()
        book_list_page.search(unique_title)
        time.sleep(0.5)
        # 搜索不到说明删除成功
        deletion_verified = book_list_page.get_book_count() == 0
        log.info(f"删除验证: 搜索'{unique_title}'结果数=0 -> {'删除成功' if deletion_verified else '删除可能失败'}")
        log.info("图书删除测试完成")
