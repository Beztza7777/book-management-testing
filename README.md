# 图书管理系统自动化测试

> 基于 Selenium + pytest + Page Object 模式的 Web 自动化测试项目

## 项目简介

本项目以 Flask 图书管理系统为测试目标，综合运用 Selenium WebDriver、Page Object 设计模式和 pytest 框架，对五大核心功能模块进行全面自动化测试。

### 技术栈

| 层级 | 技术 |
|------|------|
| 被测系统 | Flask + SQLite + Bootstrap 5 |
| 自动化工具 | Selenium WebDriver |
| 测试框架 | pytest |
| 设计模式 | Page Object Model |
| 日志 | logging 模块 |
| 报告 | Allure |
| 驱动管理 | webdriver-manager |

### 核心功能模块

1. **用户认证模块** — 登录/注册/退出（10 条用例）
2. **图书管理模块** — CRUD + 搜索分页（9 条用例）
3. **收藏管理模块** — 添加/移除/查看（7 条用例）
4. **借阅管理模块** — 借阅/归还/状态流转（9 条用例）
5. **个人中心模块** — 信息修改/密码修改（7 条用例）

总计 **42 条**自动化测试用例

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动被测应用

```bash
python app.py
```

Flask 应用将在 `http://127.0.0.1:5000` 启动。

### 3. 运行测试

```bash
# 进入自动化测试目录
cd automation

# 运行全部测试
python run_tests.py

# 按模块运行
python run_tests.py --module auth       # 用户认证模块
python run_tests.py --module books      # 图书管理模块
python run_tests.py --module favorites  # 收藏管理模块
python run_tests.py --module borrow     # 借阅管理模块
python run_tests.py --module profile    # 个人中心模块

# 运行冒烟测试
python run_tests.py --smoke

# 无头模式 + Allure 报告
python run_tests.py --headless --report

# 使用 pytest 直接运行
pytest -v -m smoke
pytest -v tests/test_auth.py
```

### 4. 查看 Allure 报告

```bash
# 生成报告
allure generate reports/allure-results -o reports/allure-report --clean

# 打开报告
allure open reports/allure-report
```

> **注意**：需要安装 Allure 命令行工具。下载地址：
> https://github.com/allure-framework/allure2/releases

## 项目结构

```
├── app.py                    # Flask Web 应用
├── library.db                # SQLite 数据库
├── requirements.txt          # Python 依赖
├── templates/                # HTML 模板
├── automation/               # 自动化测试工程
│   ├── conftest.py           # pytest 全局配置
│   ├── pytest.ini            # pytest 配置文件
│   ├── run_tests.py          # 测试运行器
│   ├── pages/                # Page Object 页面类
│   ├── tests/                # pytest 测试用例
│   └── utils/                # 工具类
├── logs/                     # 日志输出
├── reports/                  # Allure 报告
└── 测试报告_图书管理系统自动化测试.md
```

## 测试账号

| 用户名 | 密码 |
|--------|------|
| admin | admin123 |
| zhangsan | zs123456 |
| lisi | ls123456 |

## 命令行参数

| 参数 | 说明 |
|------|------|
| `--module, -m` | 指定测试模块 (auth/books/favorites/borrow/profile) |
| `--smoke` | 只运行冒烟测试 |
| `--report, -r` | 生成 Allure HTML 报告 |
| `--headless` | 无头模式运行 |
| `--browser, -b` | 浏览器类型 (chrome/firefox/edge) |
| `--test-file, -f` | 指定测试文件 |
| `--start-server` | 自动启动 Flask 服务器 |

## 许可

本项目仅用于教学和学术目的。
