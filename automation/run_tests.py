"""
自动化测试运行器
================
支持多种运行模式：
  - 运行全部测试
  - 按模块运行（auth/books/favorites/borrow/profile）
  - 按标记运行（smoke/positive/negative）
  - 生成 Allure 报告

使用方式：
  python run_tests.py              # 运行全部测试
  python run_tests.py --module auth       # 只运行认证模块
  python run_tests.py --smoke             # 只运行冒烟测试
  python run_tests.py --report            # 运行测试并生成Allure报告
  python run_tests.py --headless          # 无头模式运行
"""

import os
import sys
import subprocess
import argparse

# 获取项目根目录
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Allure 相关目录
ALLURE_RESULTS = os.path.join(PROJECT_ROOT, "reports", "allure-results")
ALLURE_REPORT = os.path.join(PROJECT_ROOT, "reports", "allure-report")


def ensure_dirs():
    """确保报告和日志目录存在"""
    os.makedirs(ALLURE_RESULTS, exist_ok=True)
    os.makedirs(os.path.join(PROJECT_ROOT, "logs"), exist_ok=True)


def run_tests(args):
    """执行 pytest 测试"""
    ensure_dirs()

    # 切换到自动化测试目录
    automation_dir = os.path.join(PROJECT_ROOT, "automation")

    # 构建 pytest 命令
    pytest_args = ["pytest", "-v", "--tb=short"]

    # 添加标记过滤
    if args.smoke:
        pytest_args.extend(["-m", "smoke"])
    elif args.module:
        module_markers = {
            "auth": "auth",
            "books": "books",
            "favorites": "favorites",
            "borrow": "borrow",
            "profile": "profile",
        }
        marker = module_markers.get(args.module, args.module)
        pytest_args.extend(["-m", marker])

    # 添加测试文件过滤
    if args.test_file:
        pytest_args.append(f"tests/{args.test_file}")

    # 添加浏览器参数
    if args.browser:
        pytest_args.extend(["--browser", args.browser])
    if args.headless:
        pytest_args.append("--headless")

    # Allure 结果
    if args.report or args.allure:
        pytest_args.extend(["--alluredir", ALLURE_RESULTS])

    # 输出配置
    if args.quiet:
        pytest_args.append("-q")

    print("=" * 60)
    print("  图书管理系统自动化测试")
    print("=" * 60)
    print(f"  命令: {' '.join(pytest_args)}")
    print(f"  工作目录: {automation_dir}")
    print("=" * 60)

    # 执行测试
    result = subprocess.run(
        pytest_args,
        cwd=automation_dir,
        env={**os.environ, "PYTHONPATH": PROJECT_ROOT}
    )

    # 生成 Allure 报告
    if (args.report or args.allure) and result.returncode in (0, 1):
        generate_allure_report()

    return result.returncode


def generate_allure_report():
    """生成 Allure HTML 报告"""
    print("\n" + "=" * 60)
    print("  生成 Allure 报告...")
    print("=" * 60)

    # 清理旧报告
    if os.path.exists(ALLURE_REPORT):
        import shutil
        shutil.rmtree(ALLURE_REPORT)

    try:
        subprocess.run(
            ["allure", "generate", ALLURE_RESULTS, "-o", ALLURE_REPORT, "--clean"],
            check=True
        )
        print(f"  ✓ Allure 报告已生成: {ALLURE_REPORT}")
        print(f"  打开报告: allure open {ALLURE_REPORT}")
    except FileNotFoundError:
        print("  ✗ 未找到 allure 命令，请先安装 Allure")
        print("    下载地址: https://github.com/allure-framework/allure2/releases")
    except subprocess.CalledProcessError as e:
        print(f"  ✗ 报告生成失败: {e}")


def start_flask_app():
    """启动 Flask 应用"""
    import threading
    from app import app, init_db

    init_db()

    def run_app():
        app.run(debug=False, host="127.0.0.1", port=5000, use_reloader=False)

    server_thread = threading.Thread(target=run_app, daemon=True)
    server_thread.start()
    print("  Flask 应用已启动: http://127.0.0.1:5000")
    return server_thread


def main():
    parser = argparse.ArgumentParser(
        description="图书管理系统自动化测试运行器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python run_tests.py                        # 运行全部测试
  python run_tests.py --smoke                # 只运行冒烟测试
  python run_tests.py --module auth          # 只运行认证模块
  python run_tests.py --module books         # 只运行图书管理模块
  python run_tests.py --report               # 运行测试并生成Allure报告
  python run_tests.py --headless --report    # 无头模式 + Allure报告
  python run_tests.py --browser firefox      # 使用Firefox浏览器
  python run_tests.py --test-file test_auth.py  # 只运行指定测试文件
        """
    )

    parser.add_argument("--module", "-m", help="指定测试模块 (auth/books/favorites/borrow/profile)")
    parser.add_argument("--smoke", action="store_true", help="只运行冒烟测试")
    parser.add_argument("--report", "-r", action="store_true", help="生成 Allure HTML 报告")
    parser.add_argument("--allure", "-a", action="store_true", help="生成 Allure 测试结果")
    parser.add_argument("--browser", "-b", choices=["chrome", "firefox", "edge"],
                       help="指定浏览器类型")
    parser.add_argument("--headless", action="store_true", help="无头模式运行")
    parser.add_argument("--test-file", "-f", help="指定测试文件")
    parser.add_argument("--quiet", "-q", action="store_true", help="安静模式")
    parser.add_argument("--start-server", action="store_true",
                       help="自动启动Flask测试服务器")

    args = parser.parse_args()

    if args.start_server:
        start_flask_app()
        import time
        time.sleep(2)  # 等待服务器启动

    sys.exit(run_tests(args))


if __name__ == "__main__":
    main()
