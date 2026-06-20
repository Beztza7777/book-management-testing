"""
图书管理系统 - Flask Web 应用
==============================
技术栈: Flask + SQLite + Bootstrap 5
功能模块:
  1. 用户认证 (登录/注册/退出)
  2. 图书管理 (CRUD + 搜索分页)
  3. 收藏管理 (添加/移除/查看)
  4. 借阅管理 (借阅/归还/状态流转)
  5. 个人中心 (信息修改/密码修改)
==============================
"""

import os
from datetime import datetime, timedelta
from functools import wraps

from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, jsonify
)
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

# ==================== 应用初始化 ====================
app = Flask(__name__)
app.secret_key = 'library-management-secret-key-2024'
DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'library.db')


# ==================== 数据库操作 ====================
def get_db():
    """获取数据库连接"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """初始化数据库表结构和测试数据"""
    conn = get_db()
    cursor = conn.cursor()

    # 用户表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            email VARCHAR(100) DEFAULT '',
            phone VARCHAR(20) DEFAULT '',
            real_name VARCHAR(50) DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 图书表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title VARCHAR(200) NOT NULL,
            author VARCHAR(100) NOT NULL,
            isbn VARCHAR(20) UNIQUE DEFAULT '',
            category VARCHAR(50) DEFAULT '未分类',
            description TEXT DEFAULT '',
            stock INTEGER DEFAULT 1,
            total INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 收藏表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            book_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (book_id) REFERENCES books(id),
            UNIQUE(user_id, book_id)
        )
    ''')

    # 借阅表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS borrows (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            book_id INTEGER NOT NULL,
            borrow_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            due_date TIMESTAMP NOT NULL,
            return_date TIMESTAMP,
            status VARCHAR(20) DEFAULT 'borrowed',
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (book_id) REFERENCES books(id)
        )
    ''')

    # 插入测试用户 (如果不存在)
    cursor.execute('SELECT COUNT(*) FROM users')
    if cursor.fetchone()[0] == 0:
        test_users = [
            ('admin', generate_password_hash('admin123'), 'admin@library.com',
             '13800001111', '管理员'),
            ('zhangsan', generate_password_hash('zs123456'), 'zhangsan@test.com',
             '13800002222', '张三'),
            ('lisi', generate_password_hash('ls123456'), 'lisi@test.com',
             '13800003333', '李四'),
        ]
        cursor.executemany(
            'INSERT INTO users (username, password, email, phone, real_name) '
            'VALUES (?, ?, ?, ?, ?)',
            test_users
        )

    # 插入测试图书 (如果不存在)
    cursor.execute('SELECT COUNT(*) FROM books')
    if cursor.fetchone()[0] == 0:
        test_books = [
            ('Python编程从入门到实践', 'Eric Matthes', '978-7-115-54608-1',
             '编程技术', '全面介绍Python编程的入门经典书籍', 5, 5),
            ('软件测试的艺术', 'Glenford J. Myers', '978-7-111-37660-6',
             '软件工程', '软件测试领域的经典著作，第三版', 3, 3),
            ('Selenium自动化测试实战', '虫师', '978-7-121-34567-8',
             '软件工程', '基于Python的Selenium自动化测试实战指南', 2, 2),
            ('数据结构与算法分析', 'Mark Allen Weiss', '978-7-111-53876-5',
             '计算机科学', '数据结构与算法的经典教材', 4, 4),
            ('计算机网络：自顶向下方法', 'James Kurose', '978-7-111-59958-6',
             '计算机网络', '计算机网络领域的权威教材，第七版', 3, 3),
            ('深入理解Java虚拟机', '周志明', '978-7-111-64374-3',
             '编程技术', 'JVM原理深度剖析，Java程序员必读', 2, 2),
            ('人工智能：一种现代方法', 'Stuart Russell', '978-7-302-60080-5',
             '人工智能', 'AI领域标准教材，第四版', 1, 1),
            ('数据库系统概论', '王珊', '978-7-04-047124-5',
             '数据库', '数据库系统经典教材，第五版', 3, 3),
            ('设计模式：可复用面向对象软件的基础', 'GoF', '978-7-111-53075-1',
             '软件工程', '面向对象设计的经典参考书', 2, 2),
            ('操作系统概念', 'Abraham Silberschatz', '978-7-111-51419-5',
             '操作系统', '操作系统经典教材，第九版', 4, 4),
            ('编译原理', 'Alfred Aho', '978-7-111-52387-4',
             '计算机科学', '龙书——编译原理领域经典', 1, 1),
            ('机器学习', '周志华', '978-7-302-48507-8',
             '人工智能', '国内机器学习经典教材', 3, 3),
        ]
        cursor.executemany(
            'INSERT INTO books (title, author, isbn, category, description, stock, total) '
            'VALUES (?, ?, ?, ?, ?, ?, ?)',
            test_books
        )

    conn.commit()
    conn.close()


# ==================== 装饰器 ====================
def login_required(f):
    """登录验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录系统', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


# ==================== 辅助函数 ====================
def get_current_user():
    """获取当前登录用户信息"""
    if 'user_id' not in session:
        return None
    conn = get_db()
    user = conn.execute(
        'SELECT * FROM users WHERE id = ?', (session['user_id'],)
    ).fetchone()
    conn.close()
    return user


# ==================== 用户认证模块 ====================
@app.route('/')
def index():
    """首页 - 图书列表"""
    return redirect(url_for('book_list'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    """用户登录"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        # 前端输入校验
        errors = []
        if not username:
            errors.append('请输入用户名')
        if not password:
            errors.append('请输入密码')
        if len(username) > 50:
            errors.append('用户名长度不能超过50个字符')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('login.html')

        conn = get_db()
        user = conn.execute(
            'SELECT * FROM users WHERE username = ?', (username,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash(f'欢迎回来，{user["real_name"] or user["username"]}！', 'success')
            return redirect(url_for('book_list'))
        else:
            flash('用户名或密码错误', 'danger')

    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    """用户注册"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        real_name = request.form.get('real_name', '').strip()

        # 服务端输入校验
        errors = []
        if not username or len(username) < 3:
            errors.append('用户名至少需要3个字符')
        if len(username) > 50:
            errors.append('用户名不能超过50个字符')
        if not password or len(password) < 6:
            errors.append('密码至少需要6个字符')
        if password != confirm_password:
            errors.append('两次输入的密码不一致')
        if email and '@' not in email:
            errors.append('请输入有效的邮箱地址')
        if phone and not (phone.isdigit() and len(phone) == 11):
            errors.append('请输入有效的11位手机号码')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('register.html')

        conn = get_db()
        existing = conn.execute(
            'SELECT id FROM users WHERE username = ?', (username,)
        ).fetchone()

        if existing:
            conn.close()
            flash('该用户名已被注册，请更换', 'danger')
            return render_template('register.html')

        try:
            conn.execute(
                'INSERT INTO users (username, password, email, phone, real_name) '
                'VALUES (?, ?, ?, ?, ?)',
                (username, generate_password_hash(password), email, phone, real_name)
            )
            conn.commit()
            conn.close()
            flash('注册成功！请登录', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            conn.close()
            flash(f'注册失败：{str(e)}', 'danger')

    return render_template('register.html')


@app.route('/logout')
def logout():
    """退出登录"""
    session.clear()
    flash('已成功退出登录', 'info')
    return redirect(url_for('login'))


# ==================== 图书管理模块 ====================
@app.route('/books')
@login_required
def book_list():
    """图书列表页 - 支持搜索、筛选、分页"""
    search = request.args.get('search', '').strip()
    category = request.args.get('category', '').strip()
    page = request.args.get('page', 1, type=int)

    # 表单输入校验：检查search参数的合法性
    search_error = None
    if search and len(search) > 100:
        search_error = '搜索关键词不能超过100个字符'
        search = search[:100]

    per_page = 6
    offset = (page - 1) * per_page

    conn = get_db()
    query = 'SELECT * FROM books WHERE 1=1'
    count_query = 'SELECT COUNT(*) FROM books WHERE 1=1'
    params = []

    if search:
        query += ' AND (title LIKE ? OR author LIKE ? OR isbn LIKE ?)'
        count_query += ' AND (title LIKE ? OR author LIKE ? OR isbn LIKE ?)'
        search_param = f'%{search}%'
        params.extend([search_param, search_param, search_param])

    if category and category != '全部':
        query += ' AND category = ?'
        count_query += ' AND category = ?'
        params.append(category)

    query += ' ORDER BY id DESC LIMIT ? OFFSET ?'
    params.extend([per_page, offset])

    if search:
        total = conn.execute(
            count_query,
            [search_param, search_param, search_param] + ([] if not category or category == '全部' else [category])
        ).fetchone()[0]
    else:
        count_params = params[:-2] if params else []
        total = conn.execute(count_query, count_params).fetchone()[0]

    books = conn.execute(query, params).fetchall()

    # 获取所有分类
    categories = conn.execute(
        'SELECT DISTINCT category FROM books ORDER BY category'
    ).fetchall()

    # 获取用户收藏列表
    favorites = []
    if 'user_id' in session:
        fav_rows = conn.execute(
            'SELECT book_id FROM favorites WHERE user_id = ?',
            (session['user_id'],)
        ).fetchall()
        favorites = [row['book_id'] for row in fav_rows]

    conn.close()

    total_pages = max(1, (total + per_page - 1) // per_page)

    return render_template(
        'book_list.html',
        books=books,
        categories=categories,
        favorites=favorites,
        search=search,
        current_category=category,
        page=page,
        total_pages=total_pages,
        total=total,
        search_error=search_error
    )


@app.route('/books/add', methods=['GET', 'POST'])
@login_required
def book_add():
    """添加图书"""
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        author = request.form.get('author', '').strip()
        isbn = request.form.get('isbn', '').strip()
        category = request.form.get('category', '未分类').strip()
        description = request.form.get('description', '').strip()
        stock = request.form.get('stock', 1, type=int)

        # 服务端输入校验
        errors = []
        if not title:
            errors.append('请输入书名')
        if not author:
            errors.append('请输入作者')
        if isbn and len(isbn) > 20:
            errors.append('ISBN不能超过20个字符')
        if stock < 0:
            errors.append('库存数量不能为负数')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('book_form.html', book=None, action='add')

        conn = get_db()
        try:
            conn.execute(
                'INSERT INTO books (title, author, isbn, category, description, stock, total) '
                'VALUES (?, ?, ?, ?, ?, ?, ?)',
                (title, author, isbn, category, description, stock, stock)
            )
            conn.commit()
            conn.close()
            flash(f'图书《{title}》添加成功！', 'success')
            return redirect(url_for('book_list'))
        except sqlite3.IntegrityError:
            conn.close()
            flash('ISBN已存在，请检查', 'danger')

    return render_template('book_form.html', book=None, action='add')


@app.route('/books/<int:book_id>/edit', methods=['GET', 'POST'])
@login_required
def book_edit(book_id):
    """编辑图书"""
    conn = get_db()
    book = conn.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()

    if not book:
        conn.close()
        flash('图书不存在', 'danger')
        return redirect(url_for('book_list'))

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        author = request.form.get('author', '').strip()
        isbn = request.form.get('isbn', '').strip()
        category = request.form.get('category', '未分类').strip()
        description = request.form.get('description', '').strip()
        stock = request.form.get('stock', 1, type=int)

        errors = []
        if not title:
            errors.append('请输入书名')
        if not author:
            errors.append('请输入作者')
        if stock < 0:
            errors.append('库存数量不能为负数')

        if errors:
            for error in errors:
                flash(error, 'danger')
            conn.close()
            return render_template('book_form.html', book=book, action='edit')

        try:
            conn.execute(
                'UPDATE books SET title=?, author=?, isbn=?, category=?, '
                'description=?, stock=? WHERE id=?',
                (title, author, isbn, category, description, stock, book_id)
            )
            conn.commit()
            conn.close()
            flash(f'图书《{title}》更新成功！', 'success')
            return redirect(url_for('book_list'))
        except sqlite3.IntegrityError:
            conn.close()
            flash('ISBN与其他图书重复，请检查', 'danger')
            return render_template('book_form.html', book=book, action='edit')

    conn.close()
    return render_template('book_form.html', book=book, action='edit')


@app.route('/books/<int:book_id>/delete', methods=['POST'])
@login_required
def book_delete(book_id):
    """删除图书"""
    conn = get_db()
    book = conn.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()

    if not book:
        conn.close()
        flash('图书不存在', 'danger')
        return redirect(url_for('book_list'))

    conn.execute('DELETE FROM favorites WHERE book_id = ?', (book_id,))
    conn.execute('DELETE FROM borrows WHERE book_id = ?', (book_id,))
    conn.execute('DELETE FROM books WHERE id = ?', (book_id,))
    conn.commit()
    conn.close()
    flash(f'图书《{book["title"]}》已删除', 'info')
    return redirect(url_for('book_list'))


# ==================== 收藏管理模块 ====================
@app.route('/favorites')
@login_required
def favorites_list():
    """收藏列表"""
    conn = get_db()
    favorites = conn.execute(
        'SELECT f.*, b.title, b.author, b.isbn, b.category '
        'FROM favorites f JOIN books b ON f.book_id = b.id '
        'WHERE f.user_id = ? ORDER BY f.created_at DESC',
        (session['user_id'],)
    ).fetchall()
    conn.close()
    return render_template('favorites_list.html', favorites=favorites)


@app.route('/favorites/toggle/<int:book_id>', methods=['POST'])
@login_required
def favorite_toggle(book_id):
    """切换收藏状态 (添加/取消)"""
    conn = get_db()
    existing = conn.execute(
        'SELECT id FROM favorites WHERE user_id = ? AND book_id = ?',
        (session['user_id'], book_id)
    ).fetchone()

    if existing:
        conn.execute('DELETE FROM favorites WHERE id = ?', (existing['id'],))
        conn.commit()
        conn.close()
        return jsonify({'status': 'removed', 'message': '已取消收藏'})
    else:
        conn.execute(
            'INSERT INTO favorites (user_id, book_id) VALUES (?, ?)',
            (session['user_id'], book_id)
        )
        conn.commit()
        conn.close()
        return jsonify({'status': 'added', 'message': '已添加收藏'})


# ==================== 借阅管理模块 ====================
@app.route('/borrows')
@login_required
def borrow_list():
    """借阅列表"""
    conn = get_db()
    borrows = conn.execute(
        'SELECT br.*, b.title, b.author, b.isbn '
        'FROM borrows br JOIN books b ON br.book_id = b.id '
        'WHERE br.user_id = ? ORDER BY br.borrow_date DESC',
        (session['user_id'],)
    ).fetchall()
    conn.close()
    # 使用字符串格式的 now 以便与 SQLite 存储的日期字符串比较
    now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    return render_template('borrow_list.html', borrows=borrows, now=now_str)


@app.route('/borrows/create/<int:book_id>', methods=['POST'])
@login_required
def borrow_create(book_id):
    """创建借阅"""
    conn = get_db()

    # 检查图书是否存在
    book = conn.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()
    if not book:
        conn.close()
        flash('图书不存在', 'danger')
        return redirect(url_for('book_list'))

    # 检查库存
    if book['stock'] <= 0:
        conn.close()
        flash('该图书库存不足，暂时无法借阅', 'danger')
        return redirect(url_for('book_list'))

    # 检查是否已借阅同一本书未归还
    existing = conn.execute(
        'SELECT id FROM borrows WHERE user_id = ? AND book_id = ? AND status = ?',
        (session['user_id'], book_id, 'borrowed')
    ).fetchone()
    if existing:
        conn.close()
        flash('您已借阅过该图书，请先归还后再借', 'warning')
        return redirect(url_for('borrow_list'))

    # 检查借阅数量上限 (3本)
    borrow_count = conn.execute(
        'SELECT COUNT(*) FROM borrows WHERE user_id = ? AND status = ?',
        (session['user_id'], 'borrowed')
    ).fetchone()[0]
    if borrow_count >= 3:
        conn.close()
        flash('借阅数量已达上限(3本)，请先归还部分图书', 'warning')
        return redirect(url_for('borrow_list'))

    # 创建借阅记录
    due_date = datetime.now() + timedelta(days=30)
    conn.execute(
        'INSERT INTO borrows (user_id, book_id, borrow_date, due_date, status) '
        'VALUES (?, ?, ?, ?, ?)',
        (session['user_id'], book_id, datetime.now(), due_date, 'borrowed')
    )
    conn.execute('UPDATE books SET stock = stock - 1 WHERE id = ?', (book_id,))
    conn.commit()
    conn.close()
    flash(f'借阅《{book["title"]}》成功！请在{due_date.strftime("%Y-%m-%d")}前归还', 'success')
    return redirect(url_for('borrow_list'))


@app.route('/borrows/<int:borrow_id>/return', methods=['POST'])
@login_required
def borrow_return(borrow_id):
    """归还图书"""
    conn = get_db()
    borrow = conn.execute(
        'SELECT * FROM borrows WHERE id = ? AND user_id = ?',
        (borrow_id, session['user_id'])
    ).fetchone()

    if not borrow:
        conn.close()
        flash('借阅记录不存在', 'danger')
        return redirect(url_for('borrow_list'))

    if borrow['status'] == 'returned':
        conn.close()
        flash('该图书已归还', 'info')
        return redirect(url_for('borrow_list'))

    conn.execute(
        'UPDATE borrows SET status = ?, return_date = ? WHERE id = ?',
        ('returned', datetime.now(), borrow_id)
    )
    conn.execute('UPDATE books SET stock = stock + 1 WHERE id = ?', (borrow['book_id'],))
    conn.commit()
    conn.close()
    flash('归还成功！', 'success')
    return redirect(url_for('borrow_list'))


# ==================== 个人中心模块 ====================
@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """个人中心 - 查看和编辑个人信息"""
    user = get_current_user()

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        real_name = request.form.get('real_name', '').strip()

        errors = []
        if email and '@' not in email:
            errors.append('请输入有效的邮箱地址')
        if phone and not (phone.isdigit() and len(phone) == 11):
            errors.append('请输入有效的11位手机号码')
        if real_name and len(real_name) > 50:
            errors.append('姓名不能超过50个字符')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('profile.html', user=user)

        conn = get_db()
        conn.execute(
            'UPDATE users SET email=?, phone=?, real_name=? WHERE id=?',
            (email, phone, real_name, session['user_id'])
        )
        conn.commit()
        conn.close()
        flash('个人信息更新成功！', 'success')
        return redirect(url_for('profile'))

    return render_template('profile.html', user=user)


@app.route('/profile/change-password', methods=['POST'])
@login_required
def change_password():
    """修改密码"""
    old_password = request.form.get('old_password', '')
    new_password = request.form.get('new_password', '')
    confirm_password = request.form.get('confirm_password', '')

    errors = []
    if not old_password:
        errors.append('请输入当前密码')
    if not new_password or len(new_password) < 6:
        errors.append('新密码至少需要6个字符')
    if new_password != confirm_password:
        errors.append('两次输入的新密码不一致')

    if errors:
        for error in errors:
            flash(error, 'danger')
        return redirect(url_for('profile'))

    conn = get_db()
    user = conn.execute(
        'SELECT * FROM users WHERE id = ?', (session['user_id'],)
    ).fetchone()

    if not check_password_hash(user['password'], old_password):
        conn.close()
        flash('当前密码输入错误', 'danger')
        return redirect(url_for('profile'))

    conn.execute(
        'UPDATE users SET password = ? WHERE id = ?',
        (generate_password_hash(new_password), session['user_id'])
    )
    conn.commit()
    conn.close()
    flash('密码修改成功！', 'success')
    return redirect(url_for('profile'))


# ==================== 启动应用 ====================
if __name__ == '__main__':
    init_db()
    print('=' * 60)
    print('  图书管理系统已启动')
    print('  访问地址: http://127.0.0.1:5000')
    print('  测试账号: admin / admin123')
    print('           zhangsan / zs123456')
    print('           lisi / ls123456')
    print('=' * 60)
    app.run(debug=True, host='127.0.0.1', port=5000)
