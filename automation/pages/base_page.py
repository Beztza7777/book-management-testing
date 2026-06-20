"""
BasePage - 页面基类
===================
所有页面对象的父类，封装了通用的 Selenium 操作方法和异常处理。
遵循 Page Object 设计模式，将底层的 WebDriver API 封装为高层次的业务操作。
"""

from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    StaleElementReferenceException,
    ElementClickInterceptedException
)
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains

from automation.utils.config import Config
from automation.utils.logger import log


class BasePage:
    """
    页面基类，所有页面对象继承自此类。

    职责：
    - 封装通用的元素定位和等待方法
    - 封装用户操作（点击、输入、获取文本等）
    - 统一异常处理和日志记录
    - 提供页面验证方法
    """

    def __init__(self, driver):
        """初始化页面对象

        Args:
            driver: Selenium WebDriver 实例
        """
        self.driver = driver
        self.wait = WebDriverWait(
            driver,
            Config.EXPLICIT_WAIT,
            poll_frequency=Config.POLL_FREQUENCY
        )
        self.logger = log

    # ==================== 元素定位方法 ====================

    def find_element(self, locator, timeout=None):
        """查找单个元素（带显式等待）

        Args:
            locator: 元素定位元组 (By.XXX, "value")
            timeout: 自定义超时时间，默认使用配置值

        Returns:
            WebElement 对象

        Raises:
            NoSuchElementException: 元素未找到
        """
        wait = WebDriverWait(
            self.driver,
            timeout or Config.EXPLICIT_WAIT,
            poll_frequency=Config.POLL_FREQUENCY
        )
        by_type, value = locator
        self.logger.debug(f"定位元素: {by_type} = '{value}'")
        return wait.until(EC.presence_of_element_located(locator))

    def find_elements(self, locator, timeout=None):
        """查找多个元素

        Args:
            locator: 元素定位元组
            timeout: 自定义超时时间

        Returns:
            WebElement 列表
        """
        by_type, value = locator
        self.logger.debug(f"定位多个元素: {by_type} = '{value}'")
        try:
            wait = WebDriverWait(
                self.driver,
                timeout or Config.EXPLICIT_WAIT,
                poll_frequency=Config.POLL_FREQUENCY
            )
            return wait.until(EC.presence_of_all_elements_located(locator))
        except TimeoutException:
            self.logger.warning(f"未找到匹配元素: {locator}")
            return []

    def is_element_present(self, locator, timeout=3):
        """检查元素是否存在于DOM中（不关心可见性）

        Args:
            locator: 元素定位元组
            timeout: 等待时间

        Returns:
            bool: 元素是否存在
        """
        try:
            self.find_element(locator, timeout=timeout)
            return True
        except (TimeoutException, NoSuchElementException):
            return False

    def is_element_visible(self, locator, timeout=5):
        """检查元素是否可见

        Args:
            locator: 元素定位元组
            timeout: 等待时间

        Returns:
            bool: 元素是否可见
        """
        try:
            wait = WebDriverWait(self.driver, timeout)
            wait.until(EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    # ==================== 页面操作封装 ====================

    def click(self, locator, description="按钮"):
        """点击元素（带异常处理和重试机制）

        Args:
            locator: 元素定位元组
            description: 元素描述（用于日志和错误信息）
        """
        self.logger.info(f"点击: {description}")
        element = self.wait_for_clickable(locator, description)
        try:
            element.click()
        except ElementClickInterceptedException:
            self.logger.warning(f"{description} 被遮挡，尝试JS点击")
            self.driver.execute_script("arguments[0].click();", element)

    def input_text(self, locator, text, description="输入框", clear_first=True):
        """向输入框输入文本

        Args:
            locator: 元素定位元组
            text: 要输入的文本
            description: 元素描述
            clear_first: 是否先清空输入框
        """
        self.logger.info(f"向 {description} 输入: '{text}'")
        element = self.wait_for_clickable(locator, description)
        if clear_first:
            element.clear()
        element.send_keys(text)

    def get_text(self, locator, description="文本"):
        """获取元素文本内容

        Args:
            locator: 元素定位元组
            description: 元素描述

        Returns:
            str: 元素文本内容
        """
        self.logger.debug(f"获取 {description} 文本")
        element = self.find_element(locator)
        return element.text.strip()

    def get_attribute(self, locator, attribute, description="元素"):
        """获取元素属性值

        Args:
            locator: 元素定位元组
            attribute: 属性名
            description: 元素描述

        Returns:
            str: 属性值
        """
        self.logger.debug(f"获取 {description} 的 {attribute} 属性")
        element = self.find_element(locator)
        return element.get_attribute(attribute)

    # ==================== 等待方法 ====================

    def wait_for_clickable(self, locator, description="元素"):
        """等待元素可点击

        Args:
            locator: 元素定位元组
            description: 元素描述

        Returns:
            WebElement 对象
        """
        try:
            element = self.wait.until(EC.element_to_be_clickable(locator))
            return element
        except TimeoutException:
            self.logger.error(f"等待 {description} 可点击超时")
            raise

    def wait_for_element_disappear(self, locator, description="元素", timeout=10):
        """等待元素从DOM中消失

        Args:
            locator: 元素定位元组
            description: 元素描述
            timeout: 等待超时时间

        Returns:
            bool: 元素是否消失
        """
        try:
            wait = WebDriverWait(self.driver, timeout)
            wait.until_not(EC.presence_of_element_located(locator))
            self.logger.debug(f"{description} 已消失")
            return True
        except TimeoutException:
            self.logger.warning(f"等待 {description} 消失超时")
            return False

    # ==================== 页面导航 ====================

    def open_url(self, url):
        """打开指定URL

        Args:
            url: 目标页面URL
        """
        self.logger.info(f"导航到: {url}")
        self.driver.get(url)

    def get_current_url(self):
        """获取当前页面URL

        Returns:
            str: 当前URL
        """
        return self.driver.current_url

    def get_page_title(self):
        """获取当前页面标题

        Returns:
            str: 页面标题
        """
        return self.driver.title

    def refresh_page(self):
        """刷新当前页面"""
        self.logger.info("刷新页面")
        self.driver.refresh()

    # ==================== 断言辅助方法 ====================

    def assert_url_contains(self, expected_part, message=None):
        """断言当前URL包含指定字符串

        Args:
            expected_part: 预期的URL片段
            message: 自定义错误信息
        """
        current_url = self.get_current_url()
        assert expected_part in current_url, \
            message or f"URL断言失败: 期望包含 '{expected_part}'，但实际URL为 '{current_url}'"
        self.logger.info(f"URL断言通过: 包含 '{expected_part}'")

    def assert_text_present(self, text, message=None):
        """断言当前页面包含指定文本

        Args:
            text: 期望出现的文本
            message: 自定义错误信息
        """
        page_source = self.driver.page_source
        assert text in page_source, \
            message or f"文本断言失败: 页面中未找到 '{text}'"
        self.logger.info(f"文本断言通过: 找到 '{text}'")

    def assert_element_text(self, locator, expected_text, message=None):
        """断言元素文本等于期望值

        Args:
            locator: 元素定位元组
            expected_text: 期望的文本内容
            message: 自定义错误信息
        """
        actual_text = self.get_text(locator)
        assert actual_text == expected_text, \
            message or f"元素文本断言失败: 期望 '{expected_text}'，实际 '{actual_text}'"
        self.logger.info(f"文本断言通过: '{expected_text}'")

    def assert_element_contains_text(self, locator, expected_part, message=None):
        """断言元素文本包含指定字符串

        Args:
            locator: 元素定位元组
            expected_part: 期望包含的文本
            message: 自定义错误信息
        """
        actual_text = self.get_text(locator)
        assert expected_part in actual_text, \
            message or f"文本断言失败: 期望包含 '{expected_part}'，实际 '{actual_text}'"
        self.logger.info(f"文本断言通过: 包含 '{expected_part}'")

    # ==================== JavaScript操作 ====================

    def scroll_to_element(self, locator):
        """将元素滚动到可视区域

        Args:
            locator: 元素定位元组
        """
        element = self.find_element(locator)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        self.logger.debug("滚动到元素")

    def execute_js(self, script, *args):
        """执行JavaScript代码

        Args:
            script: JavaScript代码字符串
            *args: 传递给JS的参数

        Returns:
            JS执行返回值
        """
        return self.driver.execute_script(script, *args)

    # ==================== 截图 ====================

    def take_screenshot(self, filename):
        """截取当前页面截图

        Args:
            filename: 截图文件名
        """
        self.driver.save_screenshot(filename)
        self.logger.info(f"截图已保存: {filename}")
