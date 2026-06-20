"""
pytest conftest.py - 全局测试配置
=================================
包含：
- WebDriver fixture：管理浏览器实例的创建和销毁
- 测试前后的日志记录
- 失败自动截图
- Allure 报告集成
"""

import os
import sys
import time

# 确保项目根目录在 Python 路径中
_project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

import allure
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager

from automation.utils.config import Config
from automation.utils.logger import log


# ==================== 命令行参数 ====================
def pytest_addoption(parser):
    """添加自定义命令行参数"""
    parser.addoption(
        "--browser", action="store", default=Config.BROWSER,
        choices=["chrome", "firefox", "edge"],
        help="指定浏览器类型: chrome / firefox / edge"
    )
    parser.addoption(
        "--headless", action="store_true", default=Config.HEADLESS,
        help="无头模式运行（不显示浏览器窗口）"
    )


# ==================== Hooks ====================
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    pytest hook：测试报告生成时触发
    用于在测试失败时自动截图，并附加到 Allure 报告
    """
    outcome = yield
    report = outcome.get_result()

    # 只关注测试执行阶段(非setup/teardown)的失败
    if report.when == "call" and report.failed:
        # 获取 driver fixture
        driver = item.funcargs.get("driver", None)
        if driver:
            # 生成截图文件名（避免特殊字符）
            test_name = item.name.replace("/", "_").replace("\\", "_").replace("[", "_").replace("]", "_")
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            screenshot_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                          "..", Config.ALLURE_RESULTS_DIR, "screenshots")
            screenshot_dir = os.path.normpath(screenshot_dir)
            if not os.path.exists(screenshot_dir):
                os.makedirs(screenshot_dir, exist_ok=True)
            screenshot_path = os.path.join(
                screenshot_dir,
                f"{test_name}_{timestamp}.png"
            )
            try:
                driver.save_screenshot(screenshot_path)

                # 附加到 Allure 报告
                with open(screenshot_path, "rb") as f:
                    allure.attach(
                        f.read(),
                        name=f"Failure Screenshot",
                        attachment_type=allure.attachment_type.PNG
                    )
                log.error(f"测试失败，截图保存: {screenshot_path}")
            except Exception as e:
                log.warning(f"截图保存失败: {e}")


# ==================== Fixtures ====================
@pytest.fixture(scope="session")
def browser_config(request):
    """浏览器配置 fixture（session级别）"""
    return {
        "browser": request.config.getoption("--browser"),
        "headless": request.config.getoption("--headless"),
    }


@pytest.fixture(scope="class")
def driver(browser_config):
    """
    WebDriver fixture（class级别）
    每个测试类共享一个浏览器实例，类执行完毕后自动关闭。

    职责：
    - 根据配置创建对应的WebDriver实例
    - 设置隐式等待和窗口大小
    - 测试结束后自动退出浏览器
    """
    browser = browser_config["browser"]
    headless = browser_config["headless"]

    log.info(f"创建 {browser} WebDriver 实例 (headless={headless})")

    driver = None
    try:
        # ==================== Chrome浏览器 ====================
        if browser == "chrome":
            options = ChromeOptions()
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-blink-features=AutomationControlled")
            if headless:
                options.add_argument("--headless=new")
                options.add_argument("--window-size=1366,768")
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)

        # ==================== Firefox浏览器 ====================
        elif browser == "firefox":
            options = FirefoxOptions()
            if headless:
                options.add_argument("--headless")
            service = Service(GeckoDriverManager().install())
            driver = webdriver.Firefox(service=service, options=options)

        else:
            raise ValueError(f"不支持的浏览器类型: {browser}")

        # 浏览器窗口设置
        driver.maximize_window()
        driver.implicitly_wait(Config.IMPLICIT_WAIT)
        driver.set_page_load_timeout(Config.PAGE_LOAD_TIMEOUT)

        log.info(f"WebDriver 初始化完成: {browser}")

        yield driver

    except Exception as e:
        log.critical(f"WebDriver 初始化失败: {e}")
        raise

    finally:
        # 清理：退出浏览器
        if driver:
            log.info("关闭浏览器...")
            time.sleep(1)
            driver.quit()
            log.info("浏览器已关闭")


@pytest.fixture(scope="function")
def logged_in_driver(driver):
    """
    已登录的 driver fixture（function级别）
    自动执行登录操作，后续用例可直接使用已登录状态。

    用于简化需要登录态的测试用例，避免重复编写登录代码。
    """
    from automation.pages.login_page import LoginPage
    login_page = LoginPage(driver)
    login_page.open()
    login_page.login(Config.TEST_USER["username"], Config.TEST_USER["password"])

    log.info("已自动登录，开始执行测试")
    yield driver
    log.info("测试执行完毕")
