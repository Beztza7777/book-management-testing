"""
日志模块
========
基于 Python logging 模块，实现多级别日志输出：
- DEBUG: 调试信息，记录元素定位、操作步骤等
- INFO: 关键流程节点，如测试开始/结束、页面跳转
- WARNING: 可恢复的异常，如元素等待超时后的重试
- ERROR: 测试执行中的错误，如元素定位失败、断言失败

日志同时输出到控制台和文件，便于实时查看和事后分析。
"""

import logging
import os
from datetime import datetime

from automation.utils.config import Config


class Logger:
    """自定义日志器"""

    _instance = None  # 单例模式

    def __new__(cls, name=None):
        """单例模式：确保全局只有一个Logger实例"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, name=None):
        if self._initialized:
            return

        self.logger = logging.getLogger(name or "AutomationTest")
        self.logger.setLevel(logging.DEBUG)

        # 如果已有handler则不重复添加
        if self.logger.handlers:
            self._initialized = True
            return

        # 创建日志目录
        log_dir = Config.LOG_DIR
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)

        # 日志文件名：按日期命名
        log_file = os.path.join(
            log_dir,
            f"{datetime.now().strftime('%Y%m%d')}_{Config.LOG_FILE}"
        )

        # ==================== 日志格式化器 ====================
        # 控制台格式：简洁，带颜色标记
        console_format = logging.Formatter(
            '[%(levelname)s] %(asctime)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        # 文件格式：详细，包含模块和行号
        file_format = logging.Formatter(
            '[%(levelname)-8s] %(asctime)s | %(name)s | %(filename)s:%(lineno)d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        # ==================== 控制台处理器 ====================
        console_handler = logging.StreamHandler()
        console_handler.setLevel(getattr(logging, Config.LOG_LEVEL))
        console_handler.setFormatter(console_format)
        self.logger.addHandler(console_handler)

        # ==================== 文件处理器 ====================
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)  # 文件记录所有级别
        file_handler.setFormatter(file_format)
        self.logger.addHandler(file_handler)

        self._initialized = True

    # ==================== 便捷日志方法 ====================
    def debug(self, msg):
        """调试信息：记录详细的步骤信息"""
        self.logger.debug(msg)

    def info(self, msg):
        """流程信息：记录关键操作节点"""
        self.logger.info(msg)

    def warning(self, msg):
        """警告信息：记录可恢复的异常"""
        self.logger.warning(msg)

    def error(self, msg):
        """错误信息：记录测试执行错误"""
        self.logger.error(msg)

    def critical(self, msg):
        """严重错误：记录阻塞性错误"""
        self.logger.critical(msg)

    def step(self, step_num, description):
        """测试步骤记录：统一格式记录测试步骤"""
        msg = f"Step {step_num}: {description}"
        self.logger.info(f"=== {msg} ===")
        return msg

    def separator(self, title=""):
        """分隔线：用于在日志中分隔不同测试用例"""
        if title:
            msg = f"========== {title} =========="
        else:
            msg = "=" * 60
        self.logger.info(msg)


# 全局日志器实例
log = Logger()
