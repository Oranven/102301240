import pandas as pd
import re
import jieba
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import os
from matplotlib.font_manager import FontProperties 


# 指定一个电脑上存在的.ttf或.otf中文字体文件路径
FONT_PATH = 'C:/Windows/Fonts/simhei.ttf' 

# --- 新增代码：解决 Matplotlib 标题和标签的中文显示问题 ---
# 检查字体文件是否存在
if os.path.exists(FONT_PATH):
    plt.rcParams['font.sans-serif'] = [FontProperties(fname=FONT_PATH).get_name()]
    plt.rcParams['axes.unicode_minus'] = False 
    print(f"已设置 Matplotlib 全局字体为: {FontProperties(fname=FONT_PATH).get_name()}")
else:
    print(f"警告：未在 '{FONT_PATH}' 找到字体文件。")
    print("词云图和图表标题中的中文可能都无法正常显示。")
    print("请务必修改 FONT_PATH 为您电脑上的真实字体路径！")
# -------------------------------------------------------------

DATA_FILE = 'danmaku_list.txt'
EXCEL_FILENAME = 'AI应用弹幕Top8统计.xlsx'
APPLICATION_KEYWORDS = [
    'AI绘画', 'AI画画', 'AI写稿', 'AI写作', 'AI聊天', 'AI写代码',
    'AI视频', 'AI生成', '应用', '落地', '效率', '生产力', '替代',
    '工作', '失业', '客服', '翻译', '编程', 'Midjourney', 'Stable Diffusion',
    'ChatGPT', '文心一言', 'Kimi'
]

IMAGE_FILENAME = 'danmaku_wordcloud.png'
STOPWORDS = {
    '的', '了', '是', '在', '也', '和', '就', '都', '说', '这个', '那个', 
    '什么', '一个', '我们', '你们', '他们', '她', '他', '我', '你', 
    '哈哈', '哈哈哈哈', 'doge', '233', '666', '一种', '就是', '这么', '那么',
    '以及', '如何', '为什么', '是否', '所以', '但是', '然而', 
    '模型', '语言', '大模型', 'LLM', 'AI' 
}

def load_data(filename):
    """从 .txt 文件加载弹幕数据"""
    all_danmaku = []
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            all_danmaku = [line.strip() for line in f if line.strip()]
        if not all_danmaku:
            print(f"警告：文件 '{filename}' 为空。")
            return None
        print(f"成功从 '{filename}' 加载了 {len(all_danmaku)} 条弹幕。")
        return all_danmaku
    # 防止爬取失败报错 
    except FileNotFoundError:
        print(f"错误：未找到数据文件 '{filename}'。")
        print("将使用内置的示例数据继续运行...")
        return [
            "AI绘画太强了", "AI绘画太强了", "AI绘画太强了",
            "感觉要失业了", "感觉要失业了", "AI写代码无敌", "AI写代码无敌",
            "这个是AI生成的吗？", "这个是AI生成的吗？", "AI聊天好玩",
            "未来已来", "电费要爆炸了", "纯属胡扯"
        ]
    except Exception as e:
        print(f"加载数据时出错: {e}")
        return None

def run_statistics(all_danmaku):
    
    keyword_pattern = re.compile('|'.join(APPLICATION_KEYWORDS), re.IGNORECASE)
    application_danmaku = [dm for dm in all_danmaku if keyword_pattern.search(dm)]

    print(f"筛选出 {len(application_danmaku)} 条与AI应用相关的弹幕。")

    if not application_danmaku:
        print("未筛选到任何与AI应用相关的弹幕，无法生成统计。")
        return

    s = pd.Series(application_danmaku)
    df_top8 = s.value_counts().head(8).reset_index()
    df_top8.columns = ['弹幕内容', '数量']
    
    try:
        df_top8.to_excel(EXCEL_FILENAME, index=False, engine='openpyxl')
        print("\n--- AI技术应用方面Top 8弹幕 ---")
        print(df_top8.to_string())
        print(f"\n 成功！Top 8 统计数据已写入到 '{EXCEL_FILENAME}'")
    except Exception as e:
        print(f"\n 写入Excel失败: {e}")

def run_visualization(all_danmaku):
    print("\n--- [开始生成词云图] ---")
    
    # 检查字体路径是否有效，如果无效，词云和标题都会失败
    if not os.path.exists(FONT_PATH):
        print(f" 失败：未在 '{FONT_PATH}' 找到字体文件。")
        print("  无法生成词云图。请检查 FONT_PATH 变量。")
        return

    # 1. 文本预处理
    text_all = " ".join(all_danmaku)
    try:
        words = jieba.lcut(text_all)
    except Exception as e:
        print(f"  Jieba 分词失败: {e}")
        return

    filtered_words = [word.strip() for word in words if word.strip() not in STOPWORDS and len(word.strip()) > 1]
    text_for_wordcloud = " ".join(filtered_words)

    if not text_for_wordcloud:
        print("  过滤停用词后没有剩余内容，无法生成词云图。")
        return

    try:
        wc = WordCloud(
            font_path=FONT_PATH, 
            background_color='white',
            width=1000,
            height=800,
            max_words=150,
            colormap='viridis',
            margin=2
        )
        wc.generate(text_for_wordcloud)

        plt.figure(figsize=(12, 9))
        plt.imshow(wc, interpolation='bilinear')
        plt.axis('off')
        plt.title('B站“大语言模型”弹幕词云图', fontsize=20, pad=20)
        plt.savefig(IMAGE_FILENAME, dpi=300, bbox_inches='tight')
        print(f"\n   成功！词云图已保存为 '{IMAGE_FILENAME}'")

    except Exception as e:
        print(f"\n 词云图生成失败: {e}")

def main():
    print("--- B站弹幕数据处理与可视化脚本启动 ---")
    if '请替换' in FONT_PATH or not os.path.exists(FONT_PATH):
        print("="*50)
        print("!! 关键错误：FONT_PATH 未正确配置或文件不存在 !!")
        print(f"  当前路径: {FONT_PATH}")
        print("  请打开此脚本文件，修改 FONT_PATH 变量为您电脑上的真实中文字体路径。")
        print("="*50)
        return # 提前终止程序

    # 步骤 1: 加载数据
    all_danmaku = load_data(DATA_FILE)
    
    if all_danmaku:
        # 步骤 2: 执行数据统计
        run_statistics(all_danmaku)
        
        # 步骤 3: 执行数据可视化
        run_visualization(all_danmaku)
    else:
        print("数据加载失败，后续任务无法执行。")
        
    print("\n--- 脚本执行完毕 ---")

if __name__ == "__main__":
    main()