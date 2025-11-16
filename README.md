# Bilibili 弹幕爬虫与数据可视化分析系统

本次作业包含 3 个核心模块：

1. crawler.py —— B 站弹幕自动爬虫
2. main.py —— B 站弹幕统计与词云可视化
3. extend.py —— 附加功能：Steam 游戏评论关键词分析

本项目用于对 B 站“大语言模型 / 大模型 / LLM”相关视频进行弹幕抓取、统计分析和可视化展示。

---

## 功能特点

### 1. B 站弹幕爬虫（crawler.py）

* 自动搜索指定关键词：大语言模型 / 大模型 / LLM
* 多页视频检索，自动去重 BVID
* 获取视频 CID 并提取 XML 弹幕
* 自动保存为 danmaku_list.txt
* 支持 Cookie + User-Agent 防风控机制
* 简单错误处理与重试机制

### 2. 弹幕数据统计与词云生成（main.py）

* 加载弹幕文本文件 danmaku_list.txt
* 筛选 AI 应用相关弹幕（如 AI 绘画、AI 写作、ChatGPT 等）
* 统计频次 Top 8 并导出 Excel 文件
* 基于 jieba 分词 + WordCloud 生成高质量词云图
* 内置停用词过滤，支持中文字体渲染

### 3. Steam 评论关键词分析（extend.py）

* 爬取指定 Steam 游戏的 recent 评论
* 区分 positive / negative 两类评论
* 分词并生成左右对比词云图
* 支持自动清洗无效文本

---

## 项目文件结构

```
├── crawler.py                 # B站弹幕爬虫模块
├── main.py                    # 弹幕统计与词云可视化
├── extend.py                  # Steam 评论分析附加功能
├── danmaku_list.txt           # 爬虫输出的弹幕文本（自动生成）
├── AI应用弹幕Top8统计.xlsx       # 数据统计结果（自动生成）
├── danmaku_wordcloud.png      # 弹幕词云图（自动生成）
├── steam_reviews_comparison_xxx.png  # Steam 热评/差评词云图（可选自动生成）
```

---

## 环境依赖

### Python 版本

* Python 3.10 或以上版本（3.13 完美兼容）

### 安装依赖

```
pip install requests pandas matplotlib jieba wordcloud openpyxl
```

---

## 使用方法

### 第一步：爬取 B 站弹幕

```
python crawler.py
```

运行后，会在当前目录生成：

```
danmaku_list.txt
```

提示：必须在 crawler.py 中设置你自己的 B 站 Cookie，否则无法访问接口。

---

### 第二步：统计分析与生成词云图

```
python main.py
```

运行后将生成：

* AI应用弹幕Top8统计.xlsx
* danmaku_wordcloud.png

---

### 第三步（可选）：Steam 评论分析

```
python extend.py
```

运行后将生成：

* steam_reviews_comparison_游戏ID.png
  （默认游戏：赛博朋克 2077，AppID=1091500）

---

## 字体设置说明（重要）

若词云图中文字显示为方块，请修改 main.py 和 extend.py 中的：

```
FONT_PATH = 'C:/Windows/Fonts/simhei.ttf'
```

将其改为你系统真实存在的中文字体，例如：

* Windows: C:/Windows/Fonts/msyh.ttc
* MacOS: /System/Library/Fonts/STHeiti Medium.ttc
* Linux: /usr/share/fonts/truetype/wqy/wqy-microhei.ttc

---

## 项目工作流程

1. 调用 B 站 API 搜索视频
2. 获取 BVID → CID
3. 请求 XML 弹幕并解析
4. 生成 danmaku_list.txt
5. 分词、停用词过滤
6. 高频词统计、生成 Excel
7. WordCloud 可视化输出词云

---

## 常见问题

### 1. 为什么爬虫不能获取视频？

可能原因：

* Cookie 过期
* 请求频率过高
* IP 被限制
  解决方法：更换 Cookie、调整 UA、增加 sleep 时间

### 2. 为什么词云中文乱码？

需要正确设置 FONT_PATH 指向中文字体文件。

### 3. Excel 写入失败？

确保 Excel 文件未被打开，并正确安装 openpyxl。
