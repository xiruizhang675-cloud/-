# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 环境

- Python 环境：`D:\anaconda3\envs\Li\python.exe`（不在系统 PATH，必须使用完整路径）
- 依赖：PyQt5、Matplotlib（已安装）

```bash
"D:\anaconda3\envs\Li\python.exe" -m pip install PyQt5 matplotlib
```

## 运行

```bash
"D:\anaconda3\envs\Li\python.exe" "D:\Python Projects\Li\脚本工坊.py"
```

## 架构

单文件 PyQt5 桌面应用（`脚本工坊.py`，~2200 行），结构如下：

1. **全局常量**（L40-64）：数据库路径 `gongfang_data.db`、中国传统文化配色元组、当前用户/系统设置字典
2. **数据库模块**（L67-300）：`获取数据库连接()` + 10 张表的 DDL + 9 个模拟数据插入函数，首次运行 `初始化全部数据()` 自动建库
3. **核心算法**（~L300-380）：
   - `分析文本(script_text)` → `{总字数, 段落数, 平均句长, 关键词密度}`
   - `估算压缩率(原始大小, 素材类型)` → `{压缩率, 压缩后大小}`
   - `计算标签权重(标签列表, 素材列表)` → 按权重降序的 (标签, 统计) 列表
4. **公共样式工具**（~L380-500）：`创建主色()` 等颜色函数（返回 `rgb(R,G,B)` 供 Qt 样式表用）、`创建按钮()`、`创建卡片容器()` 等
5. **自定义弹窗**（~L500-780）：上传素材、新建项目、修改密码、编辑资料、公告详情（均带 QPropertyAnimation）
6. **Matplotlib 图表组件**（~L780-920）：饼图、折线图、柱状图（内嵌 FigureCanvas，固定 400×400）
7. **15 个功能页面**（~L920-2050）：每个页面一个 QWidget 子类，通过 `_setup_ui()` 构建布局
8. **主窗口**（~L2050-2180）：`ZhuChuangKou`（QMainWindow），侧边栏 CeBianLan + QStackedWidget 切换页面
9. **入口**（~L2180-end）：`if __name__ == '__main__'` 启动 QApplication

## 重要技术约束

**PyQt5 不支持中文 Python 标识符。** 底层 C++ 在 `pyqtSignal` 属性名、`connect()` 绑定的方法名、以及 Qt 对象属性名出现中文字符时会抛出 `UnicodeEncodeError: 'ascii' codec can't encode`。

- 所有类名使用拼音（如 `ShouYePage`、`CeBianLan`）
- 所有方法名使用 ASCII（如 `_setup_ui`、`_load_data`）
- 界面文字、数据库字段、注释均保持中文

**Matplotlib 颜色格式**必须使用 hex（`#CD4E3C`），不接受 Qt 的 `rgb(R,G,B)` 格式。图表绘制方法中已直接硬编码 hex 值。

## 数据库

- 首次运行时若 `gongfang_data.db` 不存在则自动创建并插入模拟数据
- 删除数据库文件即可重置所有数据
- 表：素材表、脚本表、项目表、标签表、素材标签关联表、模板表、公告表、版本表、操作日志表、导出记录表、系统设置表

## 配色常量

```python
朱砂 = (206, 78, 60)   # #CD4E3C  主色/红色
琥珀 = (255, 185, 65)  # #FFB941  强调色/黄色
黛蓝 = (77, 95, 130)   # #4D5F82  背景色/蓝色
月白 = (215, 235, 250) # #D7EBFA  卡片背景/浅蓝
鸦青 = (77, 85, 89)    # #4D5559  文字色/深灰
缃叶 = (237, 201, 76)  # #EDC94C  边框色/金色
银红 = (190, 120, 120) # #BE7878  辅助色/粉红
```
