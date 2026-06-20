"""
测试配置模块
============
集中管理测试过程中的所有配置参数，包括URL、账号、超时时间等。
"""


class Config:
    """测试配置类"""

    # ==================== 基础URL配置 ====================
    BASE_URL = "http://127.0.0.1:5000"
    LOGIN_URL = f"{BASE_URL}/login"
    REGISTER_URL = f"{BASE_URL}/register"
    BOOK_LIST_URL = f"{BASE_URL}/books"
    BOOK_ADD_URL = f"{BASE_URL}/books/add"
    FAVORITES_URL = f"{BASE_URL}/favorites"
    BORROWS_URL = f"{BASE_URL}/borrows"
    PROFILE_URL = f"{BASE_URL}/profile"

    # ==================== 测试账号配置 ====================
    TEST_USER = {
        "username": "admin",
        "password": "admin123",
        "real_name": "管理员"
    }
    TEST_USER2 = {
        "username": "zhangsan",
        "password": "zs123456",
        "real_name": "张三"
    }
    TEST_USER_INVALID = {
        "username": "nonexistent_user",
        "password": "wrong_password"
    }

    # ==================== 测试图书数据 ====================
    TEST_BOOK = {
        "title": "自动化测试实战",
        "author": "测试大师",
        "isbn": "978-7-001-00001-5",
        "category": "软件工程",
        "description": "一本关于自动化测试的实用教程",
        "stock": "3"
    }
    TEST_BOOK_INVALID = {
        "title": "",
        "author": "",
        "isbn": "invalid-isbn-over-20-chars-long",
        "stock": "-1"
    }

    # ==================== 超时与等待配置 ====================
    IMPLICIT_WAIT = 10           # 隐式等待（秒）
    EXPLICIT_WAIT = 15           # 显式等待超时（秒）
    PAGE_LOAD_TIMEOUT = 30       # 页面加载超时（秒）
    POLL_FREQUENCY = 0.5         # 轮询间隔（秒）

    # ==================== 浏览器配置 ====================
    BROWSER = "chrome"           # 浏览器类型：chrome / firefox / edge
    HEADLESS = False             # 是否无头模式运行
    WINDOW_SIZE = (1366, 768)    # 浏览器窗口尺寸

    # ==================== 日志配置 ====================
    LOG_LEVEL = "DEBUG"
    LOG_DIR = "logs"
    LOG_FILE = "automation_test.log"

    # ==================== Allure报告配置 ====================
    ALLURE_RESULTS_DIR = "reports/allure-results"
    ALLURE_REPORT_DIR = "reports/allure-report"
