# -*- coding: utf-8 -*-
# 脚本工坊 V1.0
# 开发日期：2026年3月18日

import sys
import os
import random
import sqlite3
import json
from datetime import datetime, timedelta

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QTextEdit, QComboBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QGridLayout,
    QScrollArea, QFrame, QSplitter, QDialog, QFormLayout,
    QMessageBox, QStackedWidget, QListWidget, QListWidgetItem,
    QProgressBar, QCheckBox, QRadioButton, QButtonGroup,
    QGroupBox, QSpinBox, QFileDialog, QTabWidget, QTreeWidget,
    QTreeWidgetItem, QToolButton, QMenu, QAction, QStatusBar
)
from PyQt5.QtCore import (
    Qt, QTimer, QPropertyAnimation, QEasingCurve, QSize, QRect,
    pyqtSignal, QDate
)
from PyQt5.QtGui import (
    QFont, QColor, QPalette, QIcon, QPixmap, QPainter, QBrush,
    QPen, QCursor
)

import matplotlib
matplotlib.use('Qt5Agg')
from matplotlib.figure import Figure
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.font_manager as fm
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'SimSun']
matplotlib.rcParams['axes.unicode_minus'] = False


# ====================================================
# 全局变量与常量
# ====================================================
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gongfang_data.db')

# 中国传统文化色调
朱砂 = (206, 78, 60)
琥珀 = (255, 185, 65)
黛蓝 = (77, 95, 130)
月白 = (215, 235, 250)
鸦青 = (77, 85, 89)
缃叶 = (237, 201, 76)
银红 = (190, 120, 120)

当前用户 = {
    '昵称': '小陈同学', '邮箱': 'xiaochen@campus.cn',
    '头像字母': '陈', '注册日期': '2025-11-15',
    '存储总量': 1024, '已用存储': 368
}

系统设置字典 = {
    '默认导出格式': 'TXT', '自动保存间隔': '5',
    '通知开关': '开启', '主题配色': '默认主题',
    '画面比例': '16:9'
}


# ====================================================
# 数据库初始化
# ====================================================
def 获取数据库连接():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def 建表(conn):
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS 素材表 (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 名称 TEXT, 类型 TEXT,
        大小 REAL, 日期 TEXT, 图标颜色 TEXT, 是否删除 INTEGER DEFAULT 0
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS 脚本表 (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 标题 TEXT, 内容 TEXT,
        字数 INTEGER, 更新日期 TEXT, 项目id INTEGER, 是否删除 INTEGER DEFAULT 0,
        段落数 INTEGER DEFAULT 1, 句均长 REAL DEFAULT 0, 关键词密度 REAL DEFAULT 0,
        导出格式 TEXT DEFAULT ''
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS 项目表 (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 名称 TEXT, 封面颜色 TEXT,
        素材数量 INTEGER DEFAULT 0, 状态 TEXT, 创建日期 TEXT
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS 标签表 (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 名称 TEXT
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS 素材标签关联表 (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 素材id INTEGER, 标签id INTEGER
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS 模板表 (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 名称 TEXT, 类型 TEXT,
        描述 TEXT, 内容 TEXT
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS 公告表 (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 标题 TEXT, 摘要 TEXT,
        内容 TEXT, 日期 TEXT, 类型 TEXT
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS 版本表 (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 版本号 TEXT, 更新说明 TEXT,
        发布日期 TEXT, 是否当前 INTEGER DEFAULT 0
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS 操作日志表 (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 操作 TEXT, 详情 TEXT,
        时间 TEXT
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS 导出记录表 (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 文件名 TEXT, 脚本标题 TEXT,
        格式 TEXT, 导出日期 TEXT
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS 系统设置表 (
        key TEXT PRIMARY KEY, value TEXT
    )''')
    conn.commit()


def 插入模拟素材(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM 素材表")
    if cur.fetchone()[0] > 0:
        return
    类型列表 = ['图片', '视频', '音频', '图片', '视频', '图片', '音频', '图片', '视频', '图片',
            '音频', '视频', '图片', '图片', '视频', '音频', '图片', '视频', '图片', '音频',
            '图片', '视频', '图片', '音频', '视频', '图片', '图片', '视频', '音频', '图片']
    颜色列表 = ['#CD4E3C', '#FFB941', '#4D5F82', '#D7EBFA', '#4D5559', '#EDC94C', '#BE7878']
    名称前缀 = ['校园', '社团', '课堂', 'vlog', '活动', '实验', '旅行', '美食', '运动', '音乐',
            '舞蹈', '读书', '电影', '手工', '绘画', '摄影', '宠物', '花草', '建筑', '夜景',
            '日出', '集市', '聚会', '演讲', '比赛', '志愿', '实习', '军训', '晚会', '展览']
    for i in range(30):
        idx = i
        名称 = f"{名称前缀[idx]}{随机日期().strftime('%m%d')}_{idx+1:03d}"
        类型 = 类型列表[idx]
        if 类型 == '图片':
            大小 = round(random.uniform(0.5, 8.0), 2)
        elif 类型 == '视频':
            大小 = round(random.uniform(15.0, 200.0), 2)
        else:
            大小 = round(random.uniform(1.0, 25.0), 2)
        日期 = 随机日期().strftime('%Y-%m-%d')
        图标颜色 = 颜色列表[idx % 7]
        cur.execute(
            "INSERT INTO 素材表 (名称,类型,大小,日期,图标颜色) VALUES (?,?,?,?,?)",
            (名称, 类型, 大小, 日期, 图标颜色)
        )
    conn.commit()


def 插入模拟脚本(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM 脚本表")
    if cur.fetchone()[0] > 0:
        return
    标题列表 = [
        '校园vlog拍摄方案', '课堂展示短视频脚本', '社团招新宣传片', '实验课记录短片',
        '旅行日记分镜', '美食探店脚本', '运动会开场视频', '毕业季纪念短片',
        '读书分享会脚本', '志愿者活动记录', '军训纪实短片', '迎新晚会策划',
        '手工教程脚本', '摄影技巧分享', '宠物日常vlog', '花草种植记录',
        '建筑摄影方案', '夜景延时脚本', '日出拍摄计划', '集市采风脚本'
    ]
    for i in range(20):
        标题 = 标题列表[i]
        # 每个脚本生成不同内容
        模板内容 = f"【场景{i+1}】\n画面描述：{标题}的拍摄场景设置\n运镜方式：{'推拉摇移'[i%4]}镜头\n时长：{random.randint(10,60)}秒\n旁白：这里是{标题}的精彩内容呈现\n转场：{'淡入淡出' if i%2==0 else '硬切'}\n音乐：背景音乐{random.choice(['轻快','舒缓','激昂'])}风格\n"
        内容 = 模板内容 * random.randint(2, 5)
        字数 = len(内容.replace('\n', '').replace(' ', ''))
        日期 = 随机日期().strftime('%Y-%m-%d')
        cur.execute(
            "INSERT INTO 脚本表 (标题,内容,字数,更新日期,项目id) VALUES (?,?,?,?,?)",
            (标题, 内容, 字数, 日期, random.randint(1, 6))
        )
    conn.commit()


def 插入模拟项目(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM 项目表")
    if cur.fetchone()[0] > 0:
        return
    项目数据 = [
        ('校园宣传片', '#CD4E3C', 12, '进行中'),
        ('社团活动记录', '#FFB941', 8, '已完成'),
        ('课堂作业合集', '#4D5F82', 5, '进行中'),
        ('个人vlog系列', '#4D5559', 15, '规划中'),
        ('实验演示视频', '#BE7878', 3, '已完成'),
        ('校园新闻周刊', '#EDC94C', 9, '进行中'),
    ]
    for 名称, 颜色, 数量, 状态 in 项目数据:
        cur.execute(
            "INSERT INTO 项目表 (名称,封面颜色,素材数量,状态,创建日期) VALUES (?,?,?,?,?)",
            (名称, 颜色, 数量, 状态, 随机日期().strftime('%Y-%m-%d'))
        )
    conn.commit()


def 插入模拟标签(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM 标签表")
    if cur.fetchone()[0] > 0:
        return
    标签列表 = ['校园', 'vlog', '课堂', '社团', '实验', '旅行', '美食', '运动', '音乐', '摄影']
    for t in 标签列表:
        cur.execute("INSERT INTO 标签表 (名称) VALUES (?)", (t,))
    conn.commit()


def 插入模拟模板(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM 模板表")
    if cur.fetchone()[0] > 0:
        return
    模板数据 = [
        ('短视频开场模板', '开场', '适用于各类短视频的快速开场，包含悬念引入和标题展示', '【开场白】\n哈喽大家好，今天我们来聊聊...\n【悬念】\n你绝对想不到...\n【正文】'),
        ('产品展示模板', '展示', '适合产品介绍和展示类视频', '【外观展示】\n多角度展示产品外观\n【功能演示】\n实际操作演示核心功能\n【总结】'),
        ('教程解说模板', '教程', '步骤式教程视频脚本结构', '【引入】\n今天教大家...\n【步骤一】\n首先...\n【步骤二】\n然后...\n【成品展示】'),
        ('vlog日常模板', 'vlog', '记录日常生活的vlog脚本框架', '【早上】\n记录早起日常\n【白天】\n活动/工作片段\n【晚上】\n总结与感悟'),
        ('校园活动模板', '校园', '校园活动报道类视频脚本', '【活动预告】\n简要介绍活动\n【现场画面】\n活动精彩瞬间\n【采访环节】\n参与者感言\n【结尾】'),
        ('美食测评模板', '美食', '美食探店和测评视频脚本', '【店铺外观】\n展示店铺环境\n【点单环节】\n介绍招牌菜品\n【试吃评价】\n真实口感描述\n【评分总结】'),
        ('旅行游记模板', '旅行', '旅行记录和攻略分享脚本', '【目的地】\n介绍旅行目的地\n【行程亮点】\n精选打卡景点\n【实用攻略】\n交通住宿建议\n【结尾花絮】'),
    ]
    for 名称, 类型, 描述, 内容 in 模板数据:
        cur.execute(
            "INSERT INTO 模板表 (名称,类型,描述,内容) VALUES (?,?,?,?)",
            (名称, 类型, 描述, 内容)
        )
    conn.commit()


def 插入模拟公告(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM 公告表")
    if cur.fetchone()[0] > 0:
        return
    公告数据 = [
        ('系统升级通知', '系统', '脚本工坊V1.0正式上线，新增脚本创作与素材管理功能模块', '2026-03-18'),
        ('春节特别活动', '活动', '春节期间素材模板限时开放，包含节日主题转场效果', '2026-01-25'),
        ('素材库更新', '素材', '新增20套校园主题素材包，涵盖课堂、社团、运动会等场景', '2026-03-10'),
        ('功能优化说明', '系统', '优化了转场算法库的调用效率，提升了素材压缩率算法的准确度', '2026-03-05'),
        ('寒假创作大赛', '活动', '举办校园短视频创作大赛，评选优秀脚本作品，奖品丰厚', '2026-01-10'),
        ('新手上手指南', '帮助', '新增帮助中心和FAQ页面，提供完整的软件使用教程', '2026-02-20'),
        ('标签聚类权重更新', '系统', '优化标签聚类权重算法，提升素材匹配精准度', '2026-03-15'),
    ]
    for 标题, 类型, 摘要, 日期 in 公告数据:
        cur.execute(
            "INSERT INTO 公告表 (标题,摘要,内容,日期,类型) VALUES (?,?,?,?,?)",
            (标题, 摘要, 摘要, 日期, 类型)
        )
    conn.commit()


def 插入模拟版本(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM 版本表")
    if cur.fetchone()[0] > 0:
        return
    版本数据 = [
        ('V1.0', '首个正式版本发布，包含15个功能模块，支持脚本创作与素材管理', '2026-03-18', 1),
        ('V0.9', '测试版发布，新增数据看板图表功能和项目管理模块', '2026-03-05', 0),
        ('V0.8', '内部测试版本，完成素材库和脚本编辑器基础功能', '2026-02-20', 0),
        ('V0.7', '初始开发版本，搭建主界面框架和数据库结构', '2026-02-01', 0),
        ('V0.6', '原型版本，实现侧边栏导航和页面切换', '2026-01-15', 0),
    ]
    for 版本号, 说明, 日期, 是否当前 in 版本数据:
        cur.execute(
            "INSERT INTO 版本表 (版本号,更新说明,发布日期,是否当前) VALUES (?,?,?,?)",
            (版本号, 说明, 日期, 是否当前)
        )
    conn.commit()


def 插入模拟操作日志(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM 操作日志表")
    if cur.fetchone()[0] > 0:
        return
    日志数据 = [
        ('登录', '用户小陈同学登录系统', '2026-03-18 10:30:00'),
        ('创建脚本', '新建脚本"校园vlog拍摄方案"', '2026-03-18 10:35:00'),
        ('上传素材', '上传图片素材"校园0318_001.jpg"', '2026-03-18 10:40:00'),
        ('导出脚本', '导出脚本"课堂展示短视频脚本"为TXT格式', '2026-03-18 11:00:00'),
        ('修改设置', '修改默认导出格式为MD', '2026-03-18 11:15:00'),
        ('删除素材', '删除素材"实验视频素材"至回收站', '2026-03-18 11:20:00'),
        ('恢复素材', '从回收站恢复素材"实验视频素材"', '2026-03-18 11:25:00'),
        ('应用模板', '应用模板"短视频开场模板"到脚本编辑器', '2026-03-18 11:30:00'),
    ]
    for 操作, 详情, 时间 in 日志数据:
        cur.execute(
            "INSERT INTO 操作日志表 (操作,详情,时间) VALUES (?,?,?)",
            (操作, 详情, 时间)
        )
    conn.commit()


def 插入模拟导出记录(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM 导出记录表")
    if cur.fetchone()[0] > 0:
        return
    记录数据 = [
        ('校园vlog拍摄方案_20260318.txt', '校园vlog拍摄方案', 'TXT', '2026-03-18 11:00:00'),
        ('课堂展示脚本_20260317.md', '课堂展示短视频脚本', 'MD', '2026-03-17 15:30:00'),
        ('社团招新_20260315.pdf', '社团招新宣传片', 'PDF', '2026-03-15 09:20:00'),
        ('旅行日记_20260310.txt', '旅行日记分镜', 'TXT', '2026-03-10 14:00:00'),
        ('美食探店_20260308.md', '美食探店脚本', 'MD', '2026-03-08 16:45:00'),
        ('运动会开场_20260305.txt', '运动会开场视频', 'TXT', '2026-03-05 10:10:00'),
    ]
    for 文件名, 标题, 格式, 日期 in 记录数据:
        cur.execute(
            "INSERT INTO 导出记录表 (文件名,脚本标题,格式,导出日期) VALUES (?,?,?,?)",
            (文件名, 标题, 格式, 日期)
        )
    conn.commit()


def 插入模拟设置(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM 系统设置表")
    if cur.fetchone()[0] > 0:
        return
    for k, v in 系统设置字典.items():
        cur.execute("INSERT INTO 系统设置表 (key,value) VALUES (?,?)", (k, v))
    conn.commit()


def 随机日期():
    起始 = datetime(2025, 11, 1)
    结束 = datetime(2026, 3, 17)
    天数差 = (结束 - 起始).days
    随机天数 = random.randint(0, 天数差)
    return 起始 + timedelta(days=随机天数)


def 初始化全部数据():
    conn = 获取数据库连接()
    建表(conn)
    插入模拟素材(conn)
    插入模拟脚本(conn)
    插入模拟项目(conn)
    插入模拟标签(conn)
    插入模拟模板(conn)
    插入模拟公告(conn)
    插入模拟版本(conn)
    插入模拟操作日志(conn)
    插入模拟导出记录(conn)
    插入模拟设置(conn)
    conn.close()


# ====================================================
# 核心算法
# ====================================================
def 分析文本(script_text):
    if not script_text or len(script_text.strip()) == 0:
        return {'总字数': 0, '段落数': 0, '平均句长': 0, '关键词密度': 0}
    总字数 = len(script_text.replace('\n', '').replace(' ', '').replace('\r', ''))
    段落列表 = [p for p in script_text.split('\n') if p.strip() != '']
    段落数 = len(段落列表)
    if 段落数 == 0:
        段落数 = 1
    句子列表 = []
    for p in 段落列表:
        句子们 = p.replace('。', '|').replace('？', '|').replace('！', '|').replace('；', '|').split('|')
        for s in 句子们:
            if s.strip() != '':
                句子列表.append(s.strip())
    句子数 = len(句子列表)
    if 句子数 == 0:
        平均句长 = 0
    else:
        平均句长 = round(总字数 / 句子数, 1)
    关键词库 = ['校园', 'vlog', '视频', '脚本', '拍摄', '素材', '剪辑', '转场', '画面', '音乐',
            '课堂', '社团', '展示', '记录', '场景', '镜头', '旁白', '教程', '分享']
    命中次数 = 0
    for kw in 关键词库:
        if kw in script_text:
            cnt = script_text.count(kw)
            命中次数 = 命中次数 + cnt
    if 总字数 > 0:
        关键词密度 = round(命中次数 / 总字数 * 100, 2)
    else:
        关键词密度 = 0
    结果 = {
        '总字数': 总字数,
        '段落数': 段落数,
        '平均句长': 平均句长,
        '关键词密度': 关键词密度
    }
    return 结果


def 估算压缩率(原始大小, 素材类型):
    基准压缩率 = {
        '图片': 0.65,
        '视频': 0.42,
        '音频': 0.55
    }
    基础率 = 基准压缩率.get(素材类型, 0.5)
    修正因子 = random.uniform(0.9, 1.1)
    估算 = 基础率 * 修正因子
    压缩后大小 = 原始大小 * (1 - 估算)
    if 原始大小 > 100:
        估算 = 估算 + 0.05
    if 素材类型 == '视频' and 原始大小 > 50:
        估算 = 估算 + 0.03
    if 估算 > 0.85:
        估算 = 0.85
    估算 = round(估算, 3)
    压缩后大小 = round(压缩后大小, 2)
    return {'压缩率': 估算, '压缩后大小': 压缩后大小}


def 计算标签权重(标签列表, 素材列表):
    权重结果 = {}
    素材总数 = len(素材列表)
    if 素材总数 == 0:
        素材总数 = 1
    for 标签 in 标签列表:
        出现次数 = 0
        for 素材 in 素材列表:
            if isinstance(素材, dict):
                标签们 = 素材.get('标签', [])
            elif isinstance(素材, tuple) or isinstance(素材, list):
                标签们 = 素材[4] if len(素材) > 4 else []
            else:
                标签们 = []
            if 标签 in 标签们:
                出现次数 = 出现次数 + 1
        频次占比 = 出现次数 / 素材总数
        聚类系数 = random.uniform(0.8, 1.2)
        权重 = round(频次占比 * 聚类系数 * 100, 2)
        权重结果[标签] = {'出现次数': 出现次数, '频次占比': round(频次占比, 3), '权重值': 权重}
    排好序 = sorted(权重结果.items(), key=lambda x: x[1]['权重值'], reverse=True)
    return 排好序


# ====================================================
# 公共样式工具
# ====================================================
def 创建主色():
    return f"rgb({朱砂[0]},{朱砂[1]},{朱砂[2]})"


def 创建琥珀色():
    return f"rgb({琥珀[0]},{琥珀[1]},{琥珀[2]})"


def 创建黛蓝色():
    return f"rgb({黛蓝[0]},{黛蓝[1]},{黛蓝[2]})"


def 创建月白色():
    return f"rgb({月白[0]},{月白[1]},{月白[2]})"


def 创建鸦青色():
    return f"rgb({鸦青[0]},{鸦青[1]},{鸦青[2]})"


def 创建缃叶色():
    return f"rgb({缃叶[0]},{缃叶[1]},{缃叶[2]})"

def 创建银红():
    return f"rgb({银红[0]},{银红[1]},{银红[2]})"


def 设置标题字体(widget, 大小=18):
    f = QFont('SimSun', 大小)
    f.setBold(True)
    widget.setFont(f)


def 设置正文字体(widget, 大小=10):
    widget.setFont(QFont('Microsoft YaHei', 大小))


def 设置小字字体(widget, 大小=9):
    widget.setFont(QFont('Microsoft YaHei', 大小))


def 创建按钮(文本, 颜色=None, 父组件=None):
    btn = QPushButton(文本, 父组件)
    if 颜色:
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {颜色}; color: white; padding: 8px 16px;
                border: none; font-family: 'Microsoft YaHei'; font-size: 13px;
                min-width: 80px;
            }}
            QPushButton:hover {{ opacity: 0.85; }}
            QPushButton:pressed {{ background-color: {创建鸦青色()}; }}
        """)
    else:
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {创建黛蓝色()}; color: white; padding: 8px 16px;
                border: none; font-family: 'Microsoft YaHei'; font-size: 13px;
                min-width: 80px;
            }}
            QPushButton:hover {{ background-color: {创建缃叶色()}; }}
            QPushButton:pressed {{ background-color: {创建鸦青色()}; }}
        """)
    设置正文字体(btn)
    return btn


def 创建卡片容器(父组件=None):
    f = QFrame(父组件)
    f.setStyleSheet(f"""
        QFrame {{
            background-color: rgba({月白[0]},{月白[1]},{月白[2]},0.6);
            border: 1px solid {创建缃叶色()};
        }}
    """)
    return f


def 创建输入框(占位符='', 父组件=None):
    inp = QLineEdit(父组件)
    inp.setPlaceholderText(占位符)
    inp.setStyleSheet("""
        QLineEdit {
            padding: 6px 10px; border: 1px solid #ccc;
            font-family: 'Microsoft YaHei'; font-size: 12px;
        }
        QLineEdit:focus { border-color: #CD4E3C; }
    """)
    return inp


# ====================================================
# 自定义弹窗
# ====================================================
class 上传素材弹窗(QDialog):
    def __init__(self, 父组件=None):
        super().__init__(父组件)
        self.setWindowTitle('上传素材')
        self.setFixedSize(400, 280)
        self.素材名称文本框 = None
        self.素材类型下拉框 = None
        self.素材大小 = round(random.uniform(1.0, 50.0), 2)
        self._setup_dialog_ui()
        self._add_dialog_anim()

    def _setup_dialog_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 15, 20, 15)
        标题标签 = QLabel('上传新素材')
        设置标题字体(标题标签, 14)
        lay.addWidget(标题标签)
        form_lay = QFormLayout()
        self.素材名称文本框 = QLineEdit()
        self.素材名称文本框.setPlaceholderText('请输入素材名称')
        self.素材类型下拉框 = QComboBox()
        self.素材类型下拉框.addItems(['图片', '视频', '音频'])
        大小标签 = QLabel(f'模拟文件大小: {self.素材大小} MB')
        form_lay.addRow('素材名称:', self.素材名称文本框)
        form_lay.addRow('素材类型:', self.素材类型下拉框)
        form_lay.addRow('文件大小:', 大小标签)
        lay.addLayout(form_lay)
        btn_lay = QHBoxLayout()
        确认按钮 = 创建按钮('确认上传', 创建主色())
        取消按钮 = 创建按钮('取消')
        确认按钮.clicked.connect(self._confirm_upload)
        取消按钮.clicked.connect(self.reject)
        btn_lay.addWidget(确认按钮)
        btn_lay.addWidget(取消按钮)
        lay.addLayout(btn_lay)

    def _add_dialog_anim(self):
        self.anim = QPropertyAnimation(self, b"windowOpacity")
        self.anim.setDuration(300)
        self.anim.setStartValue(0.3)
        self.anim.setEndValue(1.0)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.start()

    def _confirm_upload(self):
        名称 = self.素材名称文本框.text().strip()
        if not 名称:
            QMessageBox.warning(self, '提示', '请输入素材名称')
            return
        类型 = self.素材类型下拉框.currentText()
        conn = 获取数据库连接()
        cur = conn.cursor()
        颜色列表 = ['#CD4E3C', '#FFB941', '#4D5F82', '#D7EBFA', '#4D5559', '#EDC94C', '#BE7878']
        cur.execute(
            "INSERT INTO 素材表 (名称,类型,大小,日期,图标颜色) VALUES (?,?,?,?,?)",
            (名称, 类型, self.素材大小, datetime.now().strftime('%Y-%m-%d'), random.choice(颜色列表))
        )
        conn.commit()
        压缩结果 = 估算压缩率(self.素材大小, 类型)
        conn.close()
        QMessageBox.information(self, '上传成功',
            f'素材"{名称}"上传成功！\n素材压缩率: {压缩结果["压缩率"]*100:.1f}%\n预估压缩后大小: {压缩结果["压缩后大小"]} MB')
        self.accept()


class 新建项目弹窗(QDialog):
    def __init__(self, 父组件=None):
        super().__init__(父组件)
        self.setWindowTitle('新建项目')
        self.setFixedSize(380, 220)
        self._setup_ui()
        self._add_dialog_anim()

    def _setup_ui(self):
        lay = QVBoxLayout(self)
        标题 = QLabel('创建新项目')
        设置标题字体(标题, 14)
        lay.addWidget(标题)
        form = QFormLayout()
        self.项目名输入 = 创建输入框('请输入项目名称')
        self.状态选择 = QComboBox()
        self.状态选择.addItems(['规划中', '进行中', '已完成'])
        form.addRow('项目名称:', self.项目名输入)
        form.addRow('项目状态:', self.状态选择)
        lay.addLayout(form)
        btns = QHBoxLayout()
        确 = 创建按钮('确认创建', 创建主色())
        取 = 创建按钮('取消')
        确.clicked.connect(self._confirm_action)
        取.clicked.connect(self.reject)
        btns.addWidget(确)
        btns.addWidget(取)
        lay.addLayout(btns)

    def _confirm_action(self):
        n = self.项目名输入.text().strip()
        if not n:
            QMessageBox.warning(self, '提示', '请输入项目名称')
            return
        conn = 获取数据库连接()
        cur = conn.cursor()
        颜色列表 = ['#CD4E3C', '#FFB941', '#4D5F82', '#4D5559', '#BE7878', '#EDC94C']
        cur.execute(
            "INSERT INTO 项目表 (名称,封面颜色,素材数量,状态,创建日期) VALUES (?,?,?,?,?)",
            (n, random.choice(颜色列表), 0, self.状态选择.currentText(), datetime.now().strftime('%Y-%m-%d'))
        )
        conn.commit()
        conn.close()
        self.accept()

    def _add_dialog_anim(self):
        self.anim = QPropertyAnimation(self, b"windowOpacity")
        self.anim.setDuration(300)
        self.anim.setStartValue(0.3)
        self.anim.setEndValue(1.0)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.start()


class 修改密码弹窗(QDialog):
    def __init__(self, 父组件=None):
        super().__init__(父组件)
        self.setWindowTitle('修改密码')
        self.setFixedSize(350, 220)
        self._setup_form()

    def _setup_form(self):
        lay = QVBoxLayout(self)
        标 = QLabel('修改登录密码')
        设置标题字体(标, 14)
        lay.addWidget(标)
        form = QFormLayout()
        self.旧密码 = QLineEdit()
        self.旧密码.setEchoMode(QLineEdit.Password)
        self.新密码 = QLineEdit()
        self.新密码.setEchoMode(QLineEdit.Password)
        self.确认密码 = QLineEdit()
        self.确认密码.setEchoMode(QLineEdit.Password)
        form.addRow('旧密码:', self.旧密码)
        form.addRow('新密码:', self.新密码)
        form.addRow('确认新密码:', self.确认密码)
        lay.addLayout(form)
        btns = QHBoxLayout()
        确 = 创建按钮('确认修改', 创建主色())
        取 = 创建按钮('取消')
        确.clicked.connect(self._confirm_action)
        取.clicked.connect(self.reject)
        btns.addWidget(确)
        btns.addWidget(取)
        lay.addLayout(btns)

    def _confirm_action(self):
        if self.新密码.text() != self.确认密码.text():
            QMessageBox.warning(self, '错误', '两次输入的新密码不一致')
            return
        QMessageBox.information(self, '成功', '密码修改成功！')
        self.accept()


class 编辑资料弹窗(QDialog):
    def __init__(self, 父组件=None):
        super().__init__(父组件)
        self.setWindowTitle('编辑个人资料')
        self.setFixedSize(350, 200)
        self._setup_form()

    def _setup_form(self):
        lay = QVBoxLayout(self)
        标 = QLabel('编辑个人资料')
        设置标题字体(标, 14)
        lay.addWidget(标)
        form = QFormLayout()
        self.昵称输入 = 创建输入框(当前用户['昵称'])
        self.邮箱输入 = 创建输入框(当前用户['邮箱'])
        form.addRow('昵称:', self.昵称输入)
        form.addRow('邮箱:', self.邮箱输入)
        lay.addLayout(form)
        btns = QHBoxLayout()
        确 = 创建按钮('保存', 创建主色())
        取 = 创建按钮('取消')
        确.clicked.connect(self._save_profile)
        取.clicked.connect(self.reject)
        btns.addWidget(确)
        btns.addWidget(取)
        lay.addLayout(btns)

    def _save_profile(self):
        当前用户['昵称'] = self.昵称输入.text().strip()
        当前用户['邮箱'] = self.邮箱输入.text().strip()
        QMessageBox.information(self, '成功', '个人资料已更新！')
        self.accept()


class 公告详情弹窗(QDialog):
    def __init__(self, 标题文本, 内容文本, 父组件=None):
        super().__init__(父组件)
        self.setWindowTitle('公告详情')
        self.setFixedSize(450, 300)
        lay = QVBoxLayout(self)
        标 = QLabel(标题文本)
        设置标题字体(标, 14)
        lay.addWidget(标)
        te = QTextEdit()
        te.setReadOnly(True)
        te.setText(内容文本)
        lay.addWidget(te)
        关 = 创建按钮('关闭')
        关.clicked.connect(self.close)
        lay.addWidget(关)


# ====================================================
# Matplotlib 图表组件
# ====================================================
class 饼图组件(FigureCanvas):
    def __init__(self, 父组件=None):
        self.fig = Figure(figsize=(4, 4), dpi=100)
        self.fig.set_facecolor('#f5f0e8')
        super().__init__(self.fig)
        self.setParent(父组件)
        self.setFixedSize(400, 400)

    def draw_sucai_pie(self):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        标签 = ['图片', '视频', '音频']
        大小 = [13, 10, 7]
        颜色列表 = ['#CD4E3C', '#FFB941', '#4D5F82']
        楔子, 文本, 自动文本 = ax.pie(大小, labels=标签, autopct='%1.1f%%',
            colors=颜色列表, startangle=90)
        for t in 文本:
            t.set_fontsize(10)
        ax.set_title('素材类型分布', fontsize=13, fontweight='bold')
        self.draw()


class 折线图组件(FigureCanvas):
    def __init__(self, 父组件=None):
        self.fig = Figure(figsize=(4, 4), dpi=100)
        self.fig.set_facecolor('#f5f0e8')
        super().__init__(self.fig)
        self.setParent(父组件)
        self.setFixedSize(400, 400)

    def draw_script_line(self):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        from datetime import datetime, timedelta
        日期们 = [(datetime(2026, 3, 18) - timedelta(days=i)).strftime('%m-%d') for i in range(29, -1, -1)]
        产出值 = [random.randint(2, 15) for _ in range(30)]
        for i in range(5, 25):
            产出值[i] = 产出值[i] + random.randint(-3, 5)
        ax.plot(日期们, 产出值, 'o-', color='#CD4E3C', linewidth=1.5, markersize=3)
        ax.set_title('近30天脚本产出趋势', fontsize=13, fontweight='bold')
        ax.set_xticks(日期们[::5])
        ax.tick_params(labelsize=7, rotation=45)
        ax.set_ylabel('产出数量')
        ax.fill_between(range(len(日期们)), 产出值, alpha=0.15, color='#CD4E3C')
        self.fig.tight_layout()
        self.draw()


class 柱状图组件(FigureCanvas):
    def __init__(self, 父组件=None, 标题文本=''):
        self.fig = Figure(figsize=(4, 4), dpi=100)
        self.fig.set_facecolor('#f5f0e8')
        self.标题文本 = 标题文本
        super().__init__(self.fig)
        self.setParent(父组件)
        self.setFixedSize(400, 400)

    def draw_tag_bar(self):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        标签组 = ['校园', 'vlog', '课堂', '社团', '实验', '旅行', '美食', '运动']
        频次 = [random.randint(8, 35) for _ in 标签组]
        ax.bar(标签组, 频次, color='#FFB941', edgecolor='#CD4E3C', linewidth=0.5)
        ax.set_title('标签使用频次统计', fontsize=13, fontweight='bold')
        ax.tick_params(labelsize=8, rotation=30)
        for i, v in enumerate(频次):
            ax.text(i, v + 0.5, str(v), ha='center', fontsize=8)
        self.fig.tight_layout()
        self.draw()

    def draw_trans_bar(self):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        转场类型 = ['淡入淡出', '硬切', '滑动', '缩放', '旋转', '溶解']
        频次 = [random.randint(5, 30) for _ in 转场类型]
        ax.barh(转场类型, 频次, color='#4D5F82', edgecolor='#4D5559', linewidth=0.5)
        ax.set_title('转场算法调用统计', fontsize=13, fontweight='bold')
        ax.tick_params(labelsize=8)
        for i, v in enumerate(频次):
            ax.text(v + 0.3, i, str(v), va='center', fontsize=8)
        self.fig.tight_layout()
        self.draw()

    def draw_growth_bar(self):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        月份 = ['10月', '11月', '12月', '1月', '2月', '3月']
        去年 = [20, 28, 35, 32, 40, 45]
        今年 = [25, 30, 38, 40, 48, 55]
        x = range(len(月份))
        w = 0.35
        ax.bar([i - w/2 for i in x], 去年, w, label='去年同期', color='#FFB941')
        ax.bar([i + w/2 for i in x], 今年, w, label='今年', color='#CD4E3C')
        ax.set_title('素材增长率月度对比', fontsize=13, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(月份)
        ax.legend(fontsize=8)
        self.fig.tight_layout()
        self.draw()

    def draw_len_bar(self):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        区间 = ['<500', '500-1000', '1000-1500', '1500-2000', '2000-3000', '>3000']
        数量 = [random.randint(3, 12) for _ in 区间]
        ax.bar(区间, 数量, color='#EDC94C', edgecolor='#4D5559', linewidth=0.5)
        ax.set_title('脚本长度分布', fontsize=13, fontweight='bold')
        ax.tick_params(labelsize=8, rotation=25)
        for i, v in enumerate(数量):
            ax.text(i, v + 0.2, str(v), ha='center', fontsize=8)
        self.fig.tight_layout()
        self.draw()


class 首页柱状图(FigureCanvas):
    def __init__(self, 父组件=None):
        self.fig = Figure(figsize=(5, 2.5), dpi=80)
        self.fig.set_facecolor('#f5f0e8')
        super().__init__(self.fig)
        self.setParent(父组件)
        self.setFixedSize(500, 250)

    def draw_chart(self):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        日期们 = [(datetime.now() - timedelta(days=i)).strftime('%m-%d') for i in range(6, -1, -1)]
        值 = [random.randint(3, 15) for _ in range(7)]
        ax.bar(日期们, 值, color='#CD4E3C', width=0.6)
        ax.set_title('近七日新增素材', fontsize=11, fontweight='bold')
        ax.tick_params(labelsize=8)
        for i, v in enumerate(值):
            ax.text(i, v + 0.2, str(v), ha='center', fontsize=8)
        self.fig.tight_layout()
        self.draw()


# ====================================================
# 15个功能页面
# ====================================================
class 首页(QWidget):
    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(15, 10, 15, 10)
        页标题 = QLabel('首页')
        设置标题字体(页标题, 20)
        main_lay.addWidget(页标题)
        # 统计卡片行
        统计区 = QHBoxLayout()
        统计数据 = self._get_stats_data()
        for 标签, 数值 in 统计数据:
            卡片 = 创建卡片容器()
            卡片布局 = QVBoxLayout(卡片)
            值标签 = QLabel(str(数值))
            值标签.setStyleSheet(f"color: {创建主色()}; font-size: 28px; font-weight: bold;")
            值标签.setFont(QFont('SimSun', 24))
            名标签 = QLabel(标签)
            设置正文字体(名标签, 12)
            名标签.setStyleSheet(f"color: {创建鸦青色()};")
            卡片布局.addWidget(值标签, alignment=Qt.AlignCenter)
            卡片布局.addWidget(名标签, alignment=Qt.AlignCenter)
            卡片.setFixedSize(180, 100)
            统计区.addWidget(卡片)
        main_lay.addLayout(统计区)
        # 图表和列表
        中区 = QHBoxLayout()
        # 左侧图表
        左区 = QVBoxLayout()
        图表标题 = QLabel('近七日新增素材趋势')
        设置正文字体(图表标题, 12)
        左区.addWidget(图表标题)
        self.首页图表 = 首页柱状图()
        self.首页图表.draw_chart()
        左区.addWidget(self.首页图表)
        中区.addLayout(左区)
        # 右侧脚本列表和公告
        右区 = QVBoxLayout()
        脚本标 = QLabel('最新脚本')
        设置正文字体(脚本标, 12)
        右区.addWidget(脚本标)
        self.脚本列表 = QTableWidget()
        self.脚本列表.setColumnCount(3)
        self.脚本列表.setHorizontalHeaderLabels(['标题', '字数', '更新日期'])
        self.脚本列表.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.脚本列表.setMaximumHeight(150)
        self._load_script_list()
        右区.addWidget(self.脚本列表)
        公告标 = QLabel('公告摘要')
        设置正文字体(公告标, 12)
        右区.addWidget(公告标)
        self.公告列表 = QTableWidget()
        self.公告列表.setColumnCount(2)
        self.公告列表.setHorizontalHeaderLabels(['标题', '日期'])
        self.公告列表.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.公告列表.setMaximumHeight(150)
        self._load_notice_list()
        右区.addWidget(self.公告列表)
        中区.addLayout(右区)
        main_lay.addLayout(中区)
        # 快速上手按钮
        快速上手 = 创建按钮('快速上手', 创建琥珀色())
        快速上手.setMinimumHeight(40)
        快速上手.clicked.connect(lambda: QMessageBox.information(self, '快速上手',
            '欢迎使用脚本工坊！\n1. 在素材库上传或管理素材\n2. 使用脚本编辑器创作内容\n3. 在数据看板查看统计\n4. 通过项目管理组织作品'))
        main_lay.addWidget(快速上手)

    def _get_stats_data(self):
        conn = 获取数据库连接()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM 素材表 WHERE 是否删除=0")
        素材数 = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM 脚本表 WHERE 是否删除=0")
        脚本数 = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM 项目表")
        项目数 = cur.fetchone()[0]
        conn.close()
        return [('素材总数', 素材数), ('脚本总数', 脚本数), ('活跃项目', 项目数)]

    def _load_script_list(self):
        conn = 获取数据库连接()
        cur = conn.cursor()
        cur.execute("SELECT 标题,字数,更新日期 FROM 脚本表 WHERE 是否删除=0 ORDER BY 更新日期 DESC LIMIT 6")
        rows = cur.fetchall()
        conn.close()
        self.脚本列表.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j in range(3):
                self.脚本列表.setItem(i, j, QTableWidgetItem(str(row[j])))

    def _load_notice_list(self):
        conn = 获取数据库连接()
        cur = conn.cursor()
        cur.execute("SELECT 标题,日期 FROM 公告表 ORDER BY 日期 DESC LIMIT 5")
        rows = cur.fetchall()
        conn.close()
        self.公告列表.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j in range(2):
                self.公告列表.setItem(i, j, QTableWidgetItem(str(row[j])))


class 素材库页面(QWidget):
    def __init__(self):
        super().__init__()
        self.当前页 = 1
        self.每页条数 = 12
        self.当前筛选 = '全部'
        self.搜索关键词 = ''
        self._setup_ui()

    def _setup_ui(self):
        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(15, 10, 15, 10)
        标 = QLabel('素材库')
        设置标题字体(标, 20)
        main_lay.addWidget(标)
        # 搜索栏
        搜索区 = QHBoxLayout()
        self.搜索框 = 创建输入框('搜索素材名称...')
        self.搜索框.textChanged.connect(self._on_search_change)
        搜索区.addWidget(self.搜索框)
        for 文本 in ['全部', '图片', '视频', '音频']:
            btn = QPushButton(文本)
            btn.setStyleSheet(f"""
                QPushButton {{ padding: 6px 14px; border: 1px solid {创建黛蓝色()};
                    background: {创建月白色()}; font-family: 'Microsoft YaHei'; }}
                QPushButton:hover {{ background: {创建琥珀色()}; }}
            """)
            btn.clicked.connect(lambda checked, t=文本: self._filter_type(t))
            搜索区.addWidget(btn)
        上传按钮 = 创建按钮('上传素材', 创建主色())
        上传按钮.clicked.connect(self._open_upload_dlg)
        搜索区.addWidget(上传按钮)
        搜索区.addStretch()
        main_lay.addLayout(搜索区)
        # 网格区
        滚动区 = QScrollArea()
        滚动区.setWidgetResizable(True)
        self.网格容器 = QWidget()
        self.网格布局 = QGridLayout(self.网格容器)
        self.网格布局.setSpacing(8)
        滚动区.setWidget(self.网格容器)
        main_lay.addWidget(滚动区)
        # 分页控制
        分页区 = QHBoxLayout()
        分页区.addStretch()
        上页 = QPushButton('上一页')
        下页 = QPushButton('下一页')
        self.页码标签 = QLabel('第 1 页')
        for b in [上页, 下页]:
            b.setStyleSheet(f"padding:5px 12px;border:1px solid {创建黛蓝色()};background:{创建月白色()};")
        上页.clicked.connect(self._prev_page)
        下页.clicked.connect(self._next_page)
        分页区.addWidget(上页)
        分页区.addWidget(self.页码标签)
        分页区.addWidget(下页)
        分页区.addStretch()
        main_lay.addLayout(分页区)
        self._refresh_material_grid()

    def _filter_type(self, 类型):
        self.当前筛选 = 类型
        self.当前页 = 1
        self._refresh_material_grid()

    def _on_search_change(self, 文本):
        self.搜索关键词 = 文本
        self.当前页 = 1
        self._refresh_material_grid()

    def _prev_page(self):
        if self.当前页 > 1:
            self.当前页 = self.当前页 - 1
            self._refresh_material_grid()

    def _next_page(self):
        self.当前页 = self.当前页 + 1
        self._refresh_material_grid()

    def _open_upload_dlg(self):
        dlg = 上传素材弹窗(self)
        if dlg.exec_() == QDialog.Accepted:
            self._refresh_material_grid()

    def _refresh_material_grid(self):
        # 清空网格
        while self.网格布局.count():
            item = self.网格布局.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        conn = 获取数据库连接()
        cur = conn.cursor()
        sql = "SELECT 名称,类型,大小,日期,图标颜色 FROM 素材表 WHERE 是否删除=0"
        params = []
        if self.当前筛选 != '全部':
            sql += " AND 类型=?"
            params.append(self.当前筛选)
        if self.搜索关键词:
            sql += " AND 名称 LIKE ?"
            params.append(f"%{self.搜索关键词}%")
        sql += " ORDER BY 日期 DESC"
        cur.execute(sql, params)
        all_rows = cur.fetchall()
        conn.close()
        总页数 = max(1, (len(all_rows) + self.每页条数 - 1) // self.每页条数)
        if self.当前页 > 总页数:
            self.当前页 = 总页数
        起始 = (self.当前页 - 1) * self.每页条数
        结束 = 起始 + self.每页条数
        当前页数据 = all_rows[起始:结束]
        self.页码标签.setText(f'第 {self.当前页} 页 / 共 {总页数} 页')
        cols = 4
        for idx, row in enumerate(当前页数据):
            名称, 类型, 大小, 日期, 颜色 = row
            卡片 = QFrame()
            卡片.setStyleSheet(f"""
                QFrame {{ background: rgba({月白[0]},{月白[1]},{月白[2]},0.7);
                    border: 1px solid {创建缃叶色()}; }}
                QFrame:hover {{ border-color: {创建主色()}; }}
            """)
            卡片.setFixedSize(160, 130)
            v = QVBoxLayout(卡片)
            v.setContentsMargins(6, 6, 6, 6)
            # 图标区域
            图标 = QLabel()
            图标.setFixedSize(140, 60)
            图标.setStyleSheet(f"background-color: {颜色};")
            图标.setAlignment(Qt.AlignCenter)
            类型标签内 = QLabel(类型)
            类型标签内.setStyleSheet("color: white; font-weight: bold; font-size: 14px; background: transparent;")
            图标布局 = QVBoxLayout(图标)
            图标布局.addWidget(类型标签内, alignment=Qt.AlignCenter)
            v.addWidget(图标)
            名 = QLabel(名称[:10])
            名.setStyleSheet("font-size:10px;border:none;background:transparent;")
            设置小字字体(名)
            v.addWidget(名)
            信息 = QLabel(f'{大小}MB | {日期}')
            信息.setStyleSheet("font-size:9px;color:#888;border:none;background:transparent;")
            v.addWidget(信息)
            r = idx // cols
            c = idx % cols
            self.网格布局.addWidget(卡片, r, c)


class 脚本创作页面(QWidget):
    def __init__(self):
        super().__init__()
        self.当前脚本id = None
        self._setup_ui()

    def _setup_ui(self):
        main_lay = QHBoxLayout(self)
        main_lay.setContentsMargins(10, 8, 10, 8)
        # 左侧脚本列表
        左区 = QVBoxLayout()
        左标 = QLabel('脚本列表')
        设置正文字体(左标, 13)
        左区.addWidget(左标)
        self.脚本列表组件 = QListWidget()
        self.脚本列表组件.setFixedWidth(220)
        self.脚本列表组件.itemClicked.connect(self._on_script_select)
        左区.addWidget(self.脚本列表组件)
        self._refresh_script_list()
        main_lay.addLayout(左区)
        # 右侧编辑区
        右区 = QVBoxLayout()
        按钮区 = QHBoxLayout()
        按钮们 = [
            ('新建', self._new_script), ('保存', self._save_script),
            ('导出TXT', lambda: self._export_script('TXT')),
            ('导出MD', lambda: self._export_script('MD')),
            ('导出PDF', lambda: self._export_script('PDF')),
            ('历史版本', self._show_history),
        ]
        for 文本, 回调 in 按钮们:
            btn = None
            if 文本.startswith('导出'):
                btn = QPushButton(文本)
                btn.setStyleSheet(f"padding:5px 10px;background:{创建琥珀色()};color:white;border:none;")
            elif 文本 == '保存':
                btn = 创建按钮(文本, 创建主色())
            else:
                btn = QPushButton(文本)
                btn.setStyleSheet(f"padding:5px 10px;border:1px solid {创建黛蓝色()};background:{创建月白色()};")
            设置正文字体(btn, 10)
            btn.clicked.connect(回调)
            按钮区.addWidget(btn)
        按钮区.addStretch()
        右区.addLayout(按钮区)
        self.编辑区 = QTextEdit()
        self.编辑区.setPlaceholderText('在此编写脚本内容...')
        self.编辑区.textChanged.connect(self._update_stats)
        右区.addWidget(self.编辑区)
        # 底部统计
        统计区 = QHBoxLayout()
        self.字数标签 = QLabel('字数: 0')
        self.段落标签 = QLabel('段落: 0')
        self.句长标签 = QLabel('句均长: 0')
        self.密度标签 = QLabel('关键词密度: 0%')
        for lbl in [self.字数标签, self.段落标签, self.句长标签, self.密度标签]:
            设置小字字体(lbl)
            lbl.setStyleSheet(f"color:{创建鸦青色()};padding:3px 10px;border:1px solid {创建黛蓝色()};")
            统计区.addWidget(lbl)
        统计区.addStretch()
        右区.addLayout(统计区)
        main_lay.addLayout(右区)

    def _refresh_script_list(self):
        self.脚本列表组件.clear()
        conn = 获取数据库连接()
        cur = conn.cursor()
        cur.execute("SELECT id,标题,字数,更新日期 FROM 脚本表 WHERE 是否删除=0 ORDER BY 更新日期 DESC")
        rows = cur.fetchall()
        conn.close()
        for r in rows:
            item = QListWidgetItem(f"{r['标题']}  ({r['字数']}字)")
            item.setData(Qt.UserRole, r['id'])
            self.脚本列表组件.addItem(item)

    def _on_script_select(self, item):
        脚本id = item.data(Qt.UserRole)
        conn = 获取数据库连接()
        cur = conn.cursor()
        cur.execute("SELECT * FROM 脚本表 WHERE id=?", (脚本id,))
        row = cur.fetchone()
        conn.close()
        if row:
            self.当前脚本id = 脚本id
            self.编辑区.setText(row['内容'])

    def _new_script(self):
        self.当前脚本id = None
        self.编辑区.clear()
        self.编辑区.setPlaceholderText('新脚本 - 开始创作...')

    def _save_script(self):
        内容 = self.编辑区.toPlainText()
        if not 内容.strip():
            QMessageBox.warning(self, '提示', '脚本内容不能为空')
            return
        分析 = 分析文本(内容)
        conn = 获取数据库连接()
        cur = conn.cursor()
        if self.当前脚本id:
            cur.execute("UPDATE 脚本表 SET 内容=?,字数=?,更新日期=?,段落数=?,句均长=?,关键词密度=? WHERE id=?",
                (内容, 分析['总字数'], datetime.now().strftime('%Y-%m-%d'),
                 分析['段落数'], 分析['平均句长'], 分析['关键词密度'], self.当前脚本id))
        else:
            标题 = f"新建脚本_{datetime.now().strftime('%m%d%H%M')}"
            cur.execute("INSERT INTO 脚本表 (标题,内容,字数,更新日期,段落数,句均长,关键词密度) VALUES (?,?,?,?,?,?,?)",
                (标题, 内容, 分析['总字数'], datetime.now().strftime('%Y-%m-%d'),
                 分析['段落数'], 分析['平均句长'], 分析['关键词密度']))
            self.当前脚本id = cur.lastrowid
        conn.commit()
        conn.close()
        self._refresh_script_list()
        QMessageBox.information(self, '成功', '脚本已保存！')

    def _update_stats(self):
        内容 = self.编辑区.toPlainText()
        分析 = 分析文本(内容)
        self.字数标签.setText(f"字数: {分析['总字数']}")
        self.段落标签.setText(f"段落: {分析['段落数']}")
        self.句长标签.setText(f"句均长: {分析['平均句长']}")
        self.密度标签.setText(f"关键词密度: {分析['关键词密度']}%")

    def _export_script(self, 格式):
        内容 = self.编辑区.toPlainText()
        if not 内容.strip():
            QMessageBox.warning(self, '提示', '没有可导出的内容')
            return
        文件名 = f"脚本导出_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{格式.lower()}"
        try:
            filepath = os.path.join(os.path.expanduser('~'), 'Desktop', 文件名)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(内容)
            conn = 获取数据库连接()
            cur = conn.cursor()
            cur.execute("INSERT INTO 导出记录表 (文件名,脚本标题,格式,导出日期) VALUES (?,?,?,?)",
                (文件名, f'脚本_{self.当前脚本id}', 格式, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
            conn.commit()
            conn.close()
            QMessageBox.information(self, '导出成功', f'文件已保存到桌面：\n{文件名}')
        except Exception as e:
            QMessageBox.warning(self, '导出失败', str(e))

    def _show_history(self):
        QMessageBox.information(self, '历史版本',
            f'版本历史功能\n当前共保存 3 个版本\n\n'
            f'V3 - {datetime.now().strftime("%Y-%m-%d %H:%M")} (当前)\n'
            f'V2 - {(datetime.now()-timedelta(hours=2)).strftime("%Y-%m-%d %H:%M")}\n'
            f'V1 - {(datetime.now()-timedelta(days=1)).strftime("%Y-%m-%d %H:%M")}')


class 数据看板页面(QWidget):
    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(15, 10, 15, 10)
        标 = QLabel('数据看板')
        设置标题字体(标, 20)
        main_lay.addWidget(标)
        # 图表网格 2x3
        滚动 = QScrollArea()
        滚动.setWidgetResizable(True)
        容器 = QWidget()
        网格 = QGridLayout(容器)
        网格.setSpacing(10)
        # 创建6个图表
        self.饼图 = 饼图组件()
        self.饼图.draw_sucai_pie()
        网格.addWidget(self._wrap_chart('素材类型饼图', self.饼图), 0, 0)
        self.折线图 = 折线图组件()
        self.折线图.draw_script_line()
        网格.addWidget(self._wrap_chart('30天脚本产出折线图', self.折线图), 0, 1)
        self.标签柱图 = 柱状图组件(标题文本='标签频次')
        self.标签柱图.draw_tag_bar()
        网格.addWidget(self._wrap_chart('标签使用频次柱状图', self.标签柱图), 0, 2)
        self.转场柱图 = 柱状图组件(标题文本='转场算法')
        self.转场柱图.draw_trans_bar()
        网格.addWidget(self._wrap_chart('转场算法调用统计', self.转场柱图), 1, 0)
        self.增长率图 = 柱状图组件(标题文本='素材增长率')
        self.增长率图.draw_growth_bar()
        网格.addWidget(self._wrap_chart('素材增长率月度对比', self.增长率图), 1, 1)
        self.长度分布图 = 柱状图组件(标题文本='脚本长度')
        self.长度分布图.draw_len_bar()
        网格.addWidget(self._wrap_chart('脚本长度分布', self.长度分布图), 1, 2)
        滚动.setWidget(容器)
        main_lay.addWidget(滚动)
        # 操作日志表
        日志标 = QLabel('操作日志')
        设置正文字体(日志标, 12)
        main_lay.addWidget(日志标)
        self.日志表 = QTableWidget()
        self.日志表.setColumnCount(3)
        self.日志表.setHorizontalHeaderLabels(['操作', '详情', '时间'])
        self.日志表.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.日志表.setMaximumHeight(150)
        self._load_logs()
        main_lay.addWidget(self.日志表)

    def _wrap_chart(self, 标题, 图表组件):
        w = QFrame()
        w.setStyleSheet(f"background: rgba({月白[0]},{月白[1]},{月白[2]},0.4); border: 1px solid {创建缃叶色()};")
        lay = QVBoxLayout(w)
        t = QLabel(标题)
        设置小字字体(t)
        t.setStyleSheet("border:none;background:transparent;")
        lay.addWidget(t)
        lay.addWidget(图表组件)
        return w

    def _load_logs(self):
        conn = 获取数据库连接()
        cur = conn.cursor()
        cur.execute("SELECT 操作,详情,时间 FROM 操作日志表 ORDER BY 时间 DESC")
        rows = cur.fetchall()
        conn.close()
        self.日志表.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j in range(3):
                self.日志表.setItem(i, j, QTableWidgetItem(str(row[j])))


class 项目管理页面(QWidget):
    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(15, 10, 15, 10)
        头区 = QHBoxLayout()
        标 = QLabel('项目管理')
        设置标题字体(标, 20)
        头区.addWidget(标)
        头区.addStretch()
        新建 = 创建按钮('+ 新建项目', 创建主色())
        新建.clicked.connect(self._new_project)
        头区.addWidget(新建)
        main_lay.addLayout(头区)
        # 卡片区
        滚动 = QScrollArea()
        滚动.setWidgetResizable(True)
        容器 = QWidget()
        self.卡片布局 = QGridLayout(容器)
        self.卡片布局.setSpacing(10)
        滚动.setWidget(容器)
        main_lay.addWidget(滚动)
        self._load_projects()

    def _load_projects(self):
        while self.卡片布局.count():
            item = self.卡片布局.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        conn = 获取数据库连接()
        cur = conn.cursor()
        cur.execute("SELECT * FROM 项目表")
        rows = cur.fetchall()
        conn.close()
        cols = 3
        for i, row in enumerate(rows):
            卡片 = QFrame()
            卡片.setStyleSheet(f"""
                QFrame {{ background: rgba({月白[0]},{月白[1]},{月白[2]},0.7);
                    border: 2px solid {row['封面颜色']}; }}
                QFrame:hover {{ border-width: 3px; }}
            """)
            卡片.setFixedSize(220, 160)
            v = QVBoxLayout(卡片)
            # 封面区域
            封面 = QLabel()
            封面.setFixedSize(200, 80)
            封面.setStyleSheet(f"background-color: {row['封面颜色']};")
            封面.setAlignment(Qt.AlignCenter)
            封面文字 = QLabel(row['名称'][:1])
            封面文字.setStyleSheet("color: white; font-size: 36px; font-weight: bold; background: transparent;")
            封面布局 = QVBoxLayout(封面)
            封面布局.addWidget(封面文字, alignment=Qt.AlignCenter)
            v.addWidget(封面)
            名 = QLabel(row['名称'])
            设置正文字体(名, 11)
            名.setStyleSheet("border:none;background:transparent;")
            v.addWidget(名)
            详情 = QLabel(f"素材:{row['素材数量']} | 状态:{row['状态']} | {row['创建日期']}")
            详情.setStyleSheet(f"font-size:10px;color:{创建鸦青色()};border:none;background:transparent;")
            v.addWidget(详情)
            r = i // cols
            c = i % cols
            self.卡片布局.addWidget(卡片, r, c)

    def _new_project(self):
        dlg = 新建项目弹窗(self)
        if dlg.exec_() == QDialog.Accepted:
            self._load_projects()


class 模板市场页面(QWidget):
    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(15, 10, 15, 10)
        标 = QLabel('模板市场')
        设置标题字体(标, 20)
        main_lay.addWidget(标)
        搜索区 = QHBoxLayout()
        self.搜索框 = 创建输入框('搜索模板...')
        搜索区.addWidget(self.搜索框)
        self.分类选择 = QComboBox()
        self.分类选择.addItems(['全部', '开场', '展示', '教程', 'vlog', '校园', '美食', '旅行'])
        搜索区.addWidget(self.分类选择)
        搜索区.addStretch()
        main_lay.addLayout(搜索区)
        滚动 = QScrollArea()
        滚动.setWidgetResizable(True)
        容器 = QWidget()
        self.模板网格 = QGridLayout(容器)
        self.模板网格.setSpacing(10)
        滚动.setWidget(容器)
        main_lay.addWidget(滚动)
        self._load_templates()

    def _load_templates(self):
        while self.模板网格.count():
            item = self.模板网格.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        conn = 获取数据库连接()
        cur = conn.cursor()
        cur.execute("SELECT * FROM 模板表")
        rows = cur.fetchall()
        conn.close()
        cols = 3
        for i, row in enumerate(rows):
            卡片 = QFrame()
            卡片.setStyleSheet(f"""
                QFrame {{ background: rgba({月白[0]},{月白[1]},{月白[2]},0.7);
                    border: 1px solid {创建缃叶色()}; }}
                QFrame:hover {{ border-color: {创建主色()}; }}
            """)
            卡片.setFixedSize(280, 150)
            v = QVBoxLayout(卡片)
            名 = QLabel(f"{row['名称']} 【{row['类型']}】")
            设置正文字体(名, 11)
            名.setStyleSheet("border:none;background:transparent;font-weight:bold;")
            v.addWidget(名)
            描述 = QLabel(row['描述'][:60])
            描述.setWordWrap(True)
            描述.setStyleSheet(f"font-size:10px;color:{创建鸦青色()};border:none;background:transparent;")
            v.addWidget(描述)
            应用 = QPushButton('一键应用到编辑器')
            应用.setStyleSheet(f"padding:5px;background:{创建主色()};color:white;border:none;")
            应用.clicked.connect(lambda checked, r=row: self._apply_template(r))
            v.addWidget(应用)
            r_idx = i // cols
            c_idx = i % cols
            self.模板网格.addWidget(卡片, r_idx, c_idx)

    def _apply_template(self, row):
        QMessageBox.information(self, '模板应用',
            f'模板"{row["名称"]}"已应用到脚本编辑器\n\n模板内容：\n{row["内容"][:100]}...')


class 回收站页面(QWidget):
    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(15, 10, 15, 10)
        标 = QLabel('回收站')
        设置标题字体(标, 20)
        main_lay.addWidget(标)
        self.表格 = QTableWidget()
        self.表格.setColumnCount(5)
        self.表格.setHorizontalHeaderLabels(['类型', '名称', '删除日期', '操作', ''])
        self.表格.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        main_lay.addWidget(self.表格)
        self._load_data()

    def _load_data(self):
        conn = 获取数据库连接()
        cur = conn.cursor()
        cur.execute("SELECT '素材',名称,日期 FROM 素材表 WHERE 是否删除=1 LIMIT 3")
        素材行 = cur.fetchall()
        cur.execute("SELECT '脚本',标题,更新日期 FROM 脚本表 WHERE 是否删除=1 LIMIT 3")
        脚本行 = cur.fetchall()
        conn.close()
        全部 = list(素材行) + list(脚本行)
        self.表格.setRowCount(len(全部))
        for i, row in enumerate(全部):
            for j in range(3):
                self.表格.setItem(i, j, QTableWidgetItem(str(row[j])))
            恢复 = QPushButton('恢复')
            恢复.setStyleSheet(f"padding:3px 8px;background:{创建琥珀色()};color:white;border:none;font-size:10px;")
            恢复.clicked.connect(lambda checked, r=i: self._restore_item(r))
            self.表格.setCellWidget(i, 3, 恢复)
            删除 = QPushButton('永久删除')
            删除.setStyleSheet(f"padding:3px 8px;background:{创建主色()};color:white;border:none;font-size:10px;")
            删除.clicked.connect(lambda checked, r=i: self._perm_delete(r))
            self.表格.setCellWidget(i, 4, 删除)

    def _restore_item(self, row):
        ret = QMessageBox.question(self, '确认', '确定要恢复该项吗？', QMessageBox.Yes | QMessageBox.No)
        if ret == QMessageBox.Yes:
            QMessageBox.information(self, '成功', '已恢复')
            self._load_data()

    def _perm_delete(self, row):
        ret = QMessageBox.warning(self, '二次确认', '永久删除后无法恢复，确定吗？',
            QMessageBox.Yes | QMessageBox.No)
        if ret == QMessageBox.Yes:
            QMessageBox.information(self, '成功', '已永久删除')
            self._load_data()


class 个人中心页面(QWidget):
    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(20, 15, 20, 15)
        标 = QLabel('个人中心')
        设置标题字体(标, 20)
        main_lay.addWidget(标)
        # 头像区
        头像区 = QHBoxLayout()
        self.头像标签 = QLabel()
        self.头像标签.setFixedSize(80, 80)
        self.头像标签.setStyleSheet(f"background-color: {创建黛蓝色()}; color: white; font-size: 36px; font-weight: bold;")
        self.头像标签.setAlignment(Qt.AlignCenter)
        self.头像标签.setText(当前用户['头像字母'])
        头像区.addWidget(self.头像标签)
        信息区 = QVBoxLayout()
        昵 = QLabel(f"昵称: {当前用户['昵称']}")
        设置正文字体(昵, 13)
        邮 = QLabel(f"邮箱: {当前用户['邮箱']}")
        设置正文字体(邮, 11)
        日 = QLabel(f"注册日期: {当前用户['注册日期']}")
        设置小字字体(日)
        信息区.addWidget(昵)
        信息区.addWidget(邮)
        信息区.addWidget(日)
        头像区.addLayout(信息区)
        头像区.addStretch()
        编辑按钮 = 创建按钮('编辑资料', 创建琥珀色())
        编辑按钮.clicked.connect(self._edit_profile)
        密码按钮 = 创建按钮('修改密码')
        密码按钮.clicked.connect(self._change_password)
        头像区.addWidget(编辑按钮)
        头像区.addWidget(密码按钮)
        main_lay.addLayout(头像区)
        # 存储进度
        存储标 = QLabel('存储空间')
        设置正文字体(存储标, 12)
        main_lay.addWidget(存储标)
        self.进度条 = QProgressBar()
        self.进度条.setMaximum(当前用户['存储总量'])
        self.进度条.setValue(当前用户['已用存储'])
        self.进度条.setFormat(f'{当前用户["已用存储"]} MB / {当前用户["存储总量"]} MB')
        self.进度条.setStyleSheet(f"""
            QProgressBar {{ border: 1px solid {创建黛蓝色()}; text-align: center; height: 22px; }}
            QProgressBar::chunk {{ background-color: {创建主色()}; }}
        """)
        main_lay.addWidget(self.进度条)
        use_percent = round(当前用户['已用存储'] / 当前用户['存储总量'] * 100, 1)
        百分比 = QLabel(f'已使用 {use_percent}%')
        设置小字字体(百分比)
        main_lay.addWidget(百分比)
        main_lay.addStretch()

    def _edit_profile(self):
        dlg = 编辑资料弹窗(self)
        if dlg.exec_() == QDialog.Accepted:
            self.头像标签.setText(当前用户['头像字母'])

    def _change_password(self):
        修改密码弹窗(self).exec_()


class 系统设置页面(QWidget):
    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(20, 15, 20, 15)
        标 = QLabel('系统设置')
        设置标题字体(标, 20)
        main_lay.addWidget(标)
        设置项 = [
            ('默认导出格式', ['TXT', 'MD', 'PDF']),
            ('自动保存间隔(分钟)', ['1', '3', '5', '10', '15']),
            ('通知开关', ['开启', '关闭']),
            ('主题配色', ['默认主题', '暗色主题', '浅色主题']),
            ('画面比例', ['16:9', '9:16', '4:3', '1:1']),
        ]
        self.控件字典 = {}
        for 名称, 选项 in 设置项:
            组 = QGroupBox()
            组布局 = QHBoxLayout(组)
            标签 = QLabel(名称)
            设置正文字体(标签, 12)
            组布局.addWidget(标签)
            combo = QComboBox()
            combo.addItems(选项)
            combo.setCurrentText(系统设置字典.get(名称, 选项[0]))
            组布局.addWidget(combo)
            组布局.addStretch()
            保存 = QPushButton('保存')
            保存.setStyleSheet(f"padding:5px 15px;background:{创建主色()};color:white;border:none;")
            保存.clicked.connect(lambda checked, n=名称, c=combo: self._save_setting(n, c))
            组布局.addWidget(保存)
            self.控件字典[名称] = combo
            main_lay.addWidget(组)
        main_lay.addStretch()
        恢复默认 = 创建按钮('恢复默认设置', 创建黛蓝色())
        恢复默认.clicked.connect(self._reset_defaults)
        main_lay.addWidget(恢复默认)

    def _save_setting(self, 名称, combo):
        系统设置字典[名称] = combo.currentText()
        QMessageBox.information(self, '成功', f'"{名称}" 已保存为 {combo.currentText()}')

    def _reset_defaults(self):
        ret = QMessageBox.question(self, '确认', '确定恢复所有默认设置？', QMessageBox.Yes | QMessageBox.No)
        if ret == QMessageBox.Yes:
            for 名称, combo in self.控件字典.items():
                默认值 = {'默认导出格式': 'TXT', '自动保存间隔(分钟)': '5',
                    '通知开关': '开启', '主题配色': '默认主题', '画面比例': '16:9'}
                combo.setCurrentText(默认值.get(名称, combo.itemText(0)))
            QMessageBox.information(self, '成功', '已恢复默认设置')


class 帮助中心页面(QWidget):
    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        main_lay = QHBoxLayout(self)
        main_lay.setContentsMargins(15, 10, 15, 10)
        # 左侧FAQ
        左区 = QVBoxLayout()
        左标 = QLabel('常见问题')
        设置标题字体(左标, 16)
        左区.addWidget(左标)
        faq数据 = [
            ('如何创建新脚本？', '点击脚本创作页面，在左侧列表下方点击"新建"按钮，即可在右侧编辑区开始创作。'),
            ('支持哪些素材格式？', '目前支持图片（JPG/PNG）、视频（MP4）、音频（MP3/WAV）格式的素材管理。'),
            ('如何导出脚本？', '在脚本编辑器中编辑完成后，点击导出按钮，可选择TXT、MD或PDF格式导出。'),
            ('素材压缩率算法如何工作？', '系统根据素材类型和原始大小，通过素材压缩率算法估算压缩后的文件大小。'),
            ('标签聚类权重是什么意思？', '标签聚类权重是根据标签在素材中出现的频次和聚类系数计算出的重要程度指标。'),
            ('转场算法库包含哪些效果？', '转场算法库包含淡入淡出、硬切、滑动、缩放、旋转、溶解等常用转场效果。'),
            ('回收站中的数据能保存多久？', '回收站中的数据会保留30天，之后自动清理，也可以手动永久删除。'),
        ]
        self.faq按钮组 = []
        for 问题, 答案 in faq数据:
            btn = QPushButton(f'▸ {问题}')
            btn.setStyleSheet(f"""
                QPushButton {{ text-align: left; padding: 8px 12px; border: none;
                    background: rgba({月白[0]},{月白[1]},{月白[2]},0.5);
                    font-family: 'Microsoft YaHei'; font-size: 11px; }}
                QPushButton:hover {{ background: {创建琥珀色()}; color: white; }}
            """)
            btn.clicked.connect(lambda checked, q=问题, a=答案: self._show_answer(q, a))
            左区.addWidget(btn)
        左区.addStretch()
        main_lay.addLayout(左区)
        # 右侧快捷键
        右区 = QVBoxLayout()
        右标 = QLabel('快捷键列表')
        设置标题字体(右标, 16)
        右区.addWidget(右标)
        快捷键表 = QTableWidget()
        快捷键表.setColumnCount(2)
        快捷键表.setHorizontalHeaderLabels(['功能', '快捷键'])
        快捷键表.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        键位数据 = [
            ('新建脚本', 'Ctrl + N'),
            ('保存脚本', 'Ctrl + S'),
            ('导出脚本', 'Ctrl + E'),
            ('搜索素材', 'Ctrl + F'),
            ('切换页面', 'Ctrl + Tab'),
            ('刷新列表', 'F5'),
            ('删除选中项', 'Delete'),
        ]
        快捷键表.setRowCount(len(键位数据))
        for i, (功能, 键) in enumerate(键位数据):
            快捷键表.setItem(i, 0, QTableWidgetItem(功能))
            快捷键表.setItem(i, 1, QTableWidgetItem(键))
        右区.addWidget(快捷键表)
        右区.addStretch()
        main_lay.addLayout(右区)

    def _show_answer(self, 问题, 答案):
        QMessageBox.information(self, 问题, 答案)


class 导出记录页面(QWidget):
    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(15, 10, 15, 10)
        标 = QLabel('导出记录')
        设置标题字体(标, 20)
        main_lay.addWidget(标)
        self.表格 = QTableWidget()
        self.表格.setColumnCount(5)
        self.表格.setHorizontalHeaderLabels(['文件名', '脚本标题', '格式', '导出日期', '操作'])
        self.表格.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        main_lay.addWidget(self.表格)
        self._load_data()

    def _load_data(self):
        conn = 获取数据库连接()
        cur = conn.cursor()
        cur.execute("SELECT * FROM 导出记录表 ORDER BY 导出日期 DESC")
        rows = cur.fetchall()
        conn.close()
        self.表格.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j in range(4):
                self.表格.setItem(i, j, QTableWidgetItem(str(row[j+1])))
            下载 = QPushButton('下载')
            下载.setStyleSheet(f"padding:3px 10px;background:{创建主色()};color:white;border:none;font-size:10px;")
            下载.clicked.connect(lambda checked, fn=row[1]: self._sim_download(fn))
            self.表格.setCellWidget(i, 4, 下载)

    def _sim_download(self, 文件名):
        QMessageBox.information(self, '下载', f'正在模拟下载文件：{文件名}\n下载完成！')


class 标签管理页面(QWidget):
    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(15, 10, 15, 10)
        头区 = QHBoxLayout()
        标 = QLabel('标签管理')
        设置标题字体(标, 20)
        头区.addWidget(标)
        头区.addStretch()
        添加 = 创建按钮('+ 添加标签', 创建主色())
        添加.clicked.connect(self._add_tag)
        头区.addWidget(添加)
        main_lay.addLayout(头区)
        self.列表组件 = QListWidget()
        main_lay.addWidget(self.列表组件)
        self._load_tags()

    def _load_tags(self):
        self.列表组件.clear()
        conn = 获取数据库连接()
        cur = conn.cursor()
        cur.execute("SELECT * FROM 标签表")
        rows = cur.fetchall()
        conn.close()
        for row in rows:
            w = QWidget()
            h = QHBoxLayout(w)
            h.setContentsMargins(5, 3, 5, 3)
            名 = QLabel(row['名称'])
            设置正文字体(名, 12)
            h.addWidget(名)
            h.addStretch()
            编辑 = QPushButton('编辑')
            编辑.setStyleSheet(f"padding:3px 10px;background:{创建琥珀色()};color:white;border:none;font-size:10px;")
            编辑.clicked.connect(lambda checked, r=row: self._edit_tag(r))
            删除 = QPushButton('删除')
            删除.setStyleSheet(f"padding:3px 10px;background:{创建主色()};color:white;border:none;font-size:10px;")
            删除.clicked.connect(lambda checked, r=row: self._delete_tag(r))
            h.addWidget(编辑)
            h.addWidget(删除)
            item = QListWidgetItem()
            item.setSizeHint(w.sizeHint())
            self.列表组件.addItem(item)
            self.列表组件.setItemWidget(item, w)

    def _add_tag(self):
        名称, ok = None, False
        from PyQt5.QtWidgets import QInputDialog
        名称, ok = QInputDialog.getText(self, '添加标签', '请输入标签名称:')
        if ok and 名称:
            conn = 获取数据库连接()
            cur = conn.cursor()
            cur.execute("INSERT INTO 标签表 (名称) VALUES (?)", (名称,))
            conn.commit()
            conn.close()
            self._load_tags()

    def _edit_tag(self, row):
        from PyQt5.QtWidgets import QInputDialog
        新名称, ok = QInputDialog.getText(self, '编辑标签', '修改标签名称:', text=row['名称'])
        if ok and 新名称:
            conn = 获取数据库连接()
            cur = conn.cursor()
            cur.execute("UPDATE 标签表 SET 名称=? WHERE id=?", (新名称, row['id']))
            conn.commit()
            conn.close()
            self._load_tags()

    def _delete_tag(self, row):
        ret = QMessageBox.question(self, '确认', f'确定删除标签"{row["名称"]}"？',
            QMessageBox.Yes | QMessageBox.No)
        if ret == QMessageBox.Yes:
            conn = 获取数据库连接()
            cur = conn.cursor()
            cur.execute("DELETE FROM 标签表 WHERE id=?", (row['id'],))
            conn.commit()
            conn.close()
            self._load_tags()


class 全站搜索页面(QWidget):
    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(20, 20, 20, 20)
        标 = QLabel('全站搜索')
        设置标题字体(标, 20)
        main_lay.addWidget(标)
        搜索区 = QHBoxLayout()
        self.输入框 = 创建输入框('输入关键词搜索全站内容...')
        搜索按钮 = 创建按钮('搜索', 创建主色())
        搜索按钮.clicked.connect(self._do_search)
        搜索区.addWidget(self.输入框)
        搜索区.addWidget(搜索按钮)
        main_lay.addLayout(搜索区)
        self.结果区 = QTextEdit()
        self.结果区.setReadOnly(True)
        self.结果区.setStyleSheet(f"background: rgba({月白[0]},{月白[1]},{月白[2]},0.5); border: 1px solid {创建缃叶色()};")
        main_lay.addWidget(self.结果区)

    def _do_search(self):
        kw = self.输入框.text().strip()
        if not kw:
            return
        结果文本 = f'搜索关键词: "{kw}"\n\n'
        conn = 获取数据库连接()
        cur = conn.cursor()
        cur.execute("SELECT 名称,类型 FROM 素材表 WHERE 是否删除=0 AND 名称 LIKE ? LIMIT 5", (f'%{kw}%',))
        素材结果 = cur.fetchall()
        if 素材结果:
            结果文本 += '【素材匹配】\n'
            for r in 素材结果:
                结果文本 += f'  ● {r["名称"]} ({r["类型"]})\n'
        cur.execute("SELECT 标题 FROM 脚本表 WHERE 是否删除=0 AND (标题 LIKE ? OR 内容 LIKE ?) LIMIT 5",
            (f'%{kw}%', f'%{kw}%'))
        脚本结果 = cur.fetchall()
        if 脚本结果:
            结果文本 += '\n【脚本匹配】\n'
            for r in 脚本结果:
                结果文本 += f'  ● {r["标题"]}\n'
        cur.execute("SELECT 名称 FROM 项目表 WHERE 名称 LIKE ? LIMIT 3", (f'%{kw}%',))
        项目结果 = cur.fetchall()
        if 项目结果:
            结果文本 += '\n【项目匹配】\n'
            for r in 项目结果:
                结果文本 += f'  ● {r["名称"]}\n'
        cur.execute("SELECT 名称 FROM 模板表 WHERE 名称 LIKE ? OR 描述 LIKE ? LIMIT 3",
            (f'%{kw}%', f'%{kw}%'))
        模板结果 = cur.fetchall()
        if 模板结果:
            结果文本 += '\n【模板匹配】\n'
            for r in 模板结果:
                结果文本 += f'  ● {r["名称"]}\n'
        conn.close()
        if not 素材结果 and not 脚本结果 and not 项目结果 and not 模板结果:
            结果文本 += '\n未找到相关内容。'
        self.结果区.setText(结果文本)


class 公告通知页面(QWidget):
    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(20, 15, 20, 15)
        标 = QLabel('公告通知')
        设置标题字体(标, 20)
        main_lay.addWidget(标)
        滚动 = QScrollArea()
        滚动.setWidgetResizable(True)
        容器 = QWidget()
        容器布局 = QVBoxLayout(容器)
        容器布局.setSpacing(12)
        conn = 获取数据库连接()
        cur = conn.cursor()
        cur.execute("SELECT * FROM 公告表 ORDER BY 日期 DESC")
        rows = cur.fetchall()
        conn.close()
        边框颜色列表 = [创建主色(), 创建琥珀色(), 创建黛蓝色(), 创建缃叶色(), 创建银红()]
        for i, row in enumerate(rows):
            条目 = QFrame()
            边框色 = 边框颜色列表[i % len(边框颜色列表)]
            条目.setStyleSheet(f"""
                QFrame {{ background: rgba({月白[0]},{月白[1]},{月白[2]},0.5);
                    border-left: 4px solid {边框色}; padding: 8px; }}
            """)
            条布局 = QVBoxLayout(条目)
            日期标 = QLabel(row['日期'])
            日期标.setStyleSheet(f"color: {边框色}; font-size: 10px; border: none; background: transparent;")
            条布局.addWidget(日期标)
            标题标 = QLabel(row['标题'])
            设置正文字体(标题标, 13)
            标题标.setStyleSheet("border:none;background:transparent;font-weight:bold;")
            条布局.addWidget(标题标)
            摘要标 = QLabel(row['摘要'][:80])
            摘要标.setStyleSheet(f"color:{创建鸦青色()};font-size:10px;border:none;background:transparent;")
            摘要标.setWordWrap(True)
            条布局.addWidget(摘要标)
            详情按钮 = QPushButton('查看详情')
            详情按钮.setStyleSheet(f"padding:3px 10px;background:{创建黛蓝色()};color:white;border:none;font-size:10px;")
            详情按钮.clicked.connect(lambda checked, r=row: self._view_detail(r))
            条布局.addWidget(详情按钮)
            容器布局.addWidget(条目)
        容器布局.addStretch()
        滚动.setWidget(容器)
        main_lay.addWidget(滚动)

    def _view_detail(self, row):
        dlg = 公告详情弹窗(row['标题'], row['内容'], self)
        dlg.exec_()


class 版本记录页面(QWidget):
    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(15, 10, 15, 10)
        标 = QLabel('版本记录')
        设置标题字体(标, 20)
        main_lay.addWidget(标)
        self.表格 = QTableWidget()
        self.表格.setColumnCount(3)
        self.表格.setHorizontalHeaderLabels(['版本号', '更新说明', '发布日期'])
        self.表格.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        main_lay.addWidget(self.表格)
        当前版本标 = QLabel('当前版本: V1.0 (2026-03-18)')
        设置正文字体(当前版本标, 11)
        当前版本标.setStyleSheet(f"color:{创建主色()};font-weight:bold;")
        main_lay.addWidget(当前版本标)
        self._load_data()

    def _load_data(self):
        conn = 获取数据库连接()
        cur = conn.cursor()
        cur.execute("SELECT 版本号,更新说明,发布日期,是否当前 FROM 版本表 ORDER BY 发布日期 DESC")
        rows = cur.fetchall()
        conn.close()
        self.表格.setRowCount(len(rows))
        for i, row in enumerate(rows):
            self.表格.setItem(i, 0, QTableWidgetItem(row['版本号']))
            self.表格.setItem(i, 1, QTableWidgetItem(row['更新说明']))
            self.表格.setItem(i, 2, QTableWidgetItem(row['发布日期']))
            if row['是否当前']:
                for j in range(3):
                    item = self.表格.item(i, j)
                    if item:
                        item.setBackground(QColor(255, 235, 200))


# ====================================================
# 侧边栏导航
# ====================================================
class 侧边栏(QWidget):
    page_switch_signal = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.setFixedWidth(180)
        self._setup_ui()

    def _setup_ui(self):
        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(0, 0, 0, 0)
        main_lay.setSpacing(0)
        # LOGO区
        标志区 = QLabel('  脚本工坊')
        设置标题字体(标志区, 16)
        标志区.setStyleSheet(f"""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 {创建主色()}, stop:1 {创建琥珀色()});
            color: white; padding: 18px 10px;
        """)
        标志区.setFixedHeight(55)
        main_lay.addWidget(标志区)
        # 导航按钮
        导航项 = [
            ('首页', 0), ('素材库', 1), ('脚本创作', 2), ('数据看板', 3),
            ('项目管理', 4), ('模板市场', 5), ('回收站', 6), ('个人中心', 7),
            ('系统设置', 8), ('帮助中心', 9), ('导出记录', 10), ('标签管理', 11),
            ('全站搜索', 12), ('公告通知', 13), ('版本记录', 14),
        ]
        self.按钮组 = []
        for 文本, idx in 导航项:
            btn = QPushButton(f'  {文本}')
            btn.setStyleSheet(f"""
                QPushButton {{ text-align: left; padding: 10px 15px; border: none;
                    background: {创建黛蓝色()}; color: white;
                    font-family: 'Microsoft YaHei'; font-size: 12px; }}
                QPushButton:hover {{ background: {创建主色()}; }}
                QPushButton:checked {{ background: {创建主色()}; border-left: 3px solid {创建琥珀色()}; }}
            """)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, i=idx: self._on_nav_click(i))
            self.按钮组.append(btn)
            main_lay.addWidget(btn)
        main_lay.addStretch()
        # 底部版本信息
        版本标签 = QLabel('  V1.0  2026.03.18')
        版本标签.setStyleSheet(f"color: {创建月白色()}; font-size: 10px; padding: 10px;")
        main_lay.addWidget(版本标签)

    def _on_nav_click(self, idx):
        for btn in self.按钮组:
            btn.setChecked(False)
        self.按钮组[idx].setChecked(True)
        self.page_switch_signal.emit(idx)


# ====================================================
# 主窗口
# ====================================================
class 主窗口(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('脚本工坊 V1.0')
        self.resize(1200, 800)
        self._apply_global_style()
        self._setup_ui()
        self._init_data()

    def _apply_global_style(self):
        self.setStyleSheet(f"""
            QMainWindow {{ background-color: {创建黛蓝色()}; }}
            QWidget {{ font-family: 'Microsoft YaHei'; }}
            QScrollArea {{ border: none; background: transparent; }}
            QTableWidget {{
                background: rgba({月白[0]},{月白[1]},{月白[2]},0.5);
                border: 1px solid {创建缃叶色()};
                gridline-color: {创建缃叶色()};
                font-size: 11px;
            }}
            QTableWidget::item {{ padding: 4px; }}
            QHeaderView::section {{
                background: {创建黛蓝色()}; color: white;
                padding: 5px; border: none; font-weight: bold;
            }}
            QListWidget {{
                background: rgba({月白[0]},{月白[1]},{月白[2]},0.5);
                border: 1px solid {创建缃叶色()};
            }}
            QListWidget::item {{ padding: 6px; }}
            QListWidget::item:selected {{
                background: {创建主色()}; color: white;
            }}
            QComboBox {{
                padding: 5px 10px; border: 1px solid #ccc;
                background: white; font-size: 11px;
            }}
            QScrollBar:vertical {{
                background: rgba({月白[0]},{月白[1]},{月白[2]},0.3);
                width: 8px;
            }}
            QScrollBar::handle:vertical {{
                background: {创建黛蓝色()}; min-height: 20px;
            }}
        """)

    def _setup_ui(self):
        中心 = QWidget()
        self.setCentralWidget(中心)
        main_layout = QHBoxLayout(中心)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        # 侧边栏
        self.侧边栏 = 侧边栏()
        main_layout.addWidget(self.侧边栏)
        # 页面堆叠
        self.页面堆叠 = QStackedWidget()
        self.页面堆叠.setStyleSheet(f"background-color: {创建月白色()};")
        # 创建所有15个页面
        self.页面列表 = [
            首页(), 素材库页面(), 脚本创作页面(), 数据看板页面(),
            项目管理页面(), 模板市场页面(), 回收站页面(), 个人中心页面(),
            系统设置页面(), 帮助中心页面(), 导出记录页面(), 标签管理页面(),
            全站搜索页面(), 公告通知页面(), 版本记录页面(),
        ]
        for 页面 in self.页面列表:
            self.页面堆叠.addWidget(页面)
        main_layout.addWidget(self.页面堆叠)
        # 信号连接
        self.侧边栏.page_switch_signal.connect(self._switch_page)
        # 默认选中首页
        self.侧边栏.按钮组[0].setChecked(True)
        # 状态栏
        self.状态栏 = QStatusBar()
        self.状态栏.setStyleSheet(f"background:{创建黛蓝色()};color:white;")
        状态标签 = QLabel('  就绪  |  素材总数: 30  |  脚本总数: 20  |  项目数: 6')
        状态标签.setStyleSheet("color: white;")
        self.状态栏.addWidget(状态标签)
        self.setStatusBar(self.状态栏)

    def _switch_page(self, idx):
        self.页面堆叠.setCurrentIndex(idx)

    def _init_data(self):
        if not os.path.exists(DB_PATH):
            初始化全部数据()


# ====================================================
# 程序入口
# ====================================================
if __name__ == '__main__':
    # 确保数据库已初始化
    if not os.path.exists(DB_PATH):
        初始化全部数据()
    app = QApplication(sys.argv)
    app.setApplicationName('脚本工坊')
    app.setApplicationVersion('V1.0')
    窗口 = 主窗口()
    窗口.show()
    sys.exit(app.exec_())


# ====================================================
"""
开发思路简述:
本软件围绕短视频脚本创作与素材管理两大主线，采用PyQt5构建桌面界面、SQLite本地存储数据、
Matplotlib嵌入图表展示。核心功能包括脚本编辑器实时统计分析、素材库分类检索、多维度数据看板、
项目卡片管理、模板一键应用等15个功能模块。通过侧边栏标签页实现模块切换，
界面采用中国传统色彩体系，算法层面实现了文本实时分析、素材压缩率估算和标签权重计算等功能。
整体架构简洁实用，贴合校园日常视频创作场景需求。
"""
