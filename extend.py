import requests
import jieba
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import os
import re
from matplotlib.font_manager import FontProperties


FONT_PATH = 'C:/Windows/Fonts/simhei.ttf'
# Steam 游戏 ID (1091500 是《赛博朋克 2077》)
APP_ID = 1091500
# 停用词 (补充游戏相关词汇)
STOPWORDS = {
    '的', '了', '是', '在', '也', '和', '就', '都', '说', '这个', '那个',
    '什么', '一个', '我们', '你们', '他们', '她', '他', '我', '你',
    '哈哈', '哈哈哈哈', 'doge', '233', '666', '一种', '就是', '这么', '那么',
    '以及', '如何', '为什么', '是否', '所以', '但是', '然而',
    '游戏', 'BUG', 'bug', 'PC', 'ps5', '真的', '没有', '感觉', '觉得',
    'IGN', 'ign', '游戏', '玩家'
}

# --- 设置 Matplotlib 全局字体 ---
if os.path.exists(FONT_PATH):
    plt.rcParams['font.sans-serif'] = [FontProperties(fname=FONT_PATH).get_name()]
    plt.rcParams['axes.unicode_minus'] = False
else:
    print(f"警告：字体路径 '{FONT_PATH}' 不存在，图表标题可能显示为方框！")
# ===================================================================

import time # 确保已导入

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'Referer': 'https://store.steampowered.com/', # 模拟从Steam商店跳转
    'Connection': 'keep-alive'
}

def fetch_steam_reviews(app_id, review_type='all', num=1000):
    print(f"--- 正在获取 AppID:{app_id} 的 {review_type} 评论 ---")
    url = f"https://store.steampowered.com/appreviews/{app_id}"
    params = {
        'json': 1,
        'filter': 'recent',
        'language': 'schinese',
        'review_type': review_type,
        'num_per_page': 100
    }
    
    all_reviews_text = []
    cursor = '*'
    
    for i in range(num // 100):
        params['cursor'] = cursor
        
        try:
            response = requests.get(url, params=params, headers=HEADERS, timeout=15)
            if response.status_code != 200:
                print(f"  请求失败，HTTP 状态码: {response.status_code}")
                break
                
            data = response.json()
            
            if data['success'] != 1 or not data.get('reviews'):
                print("  获取失败或没有更多评论。")
                break
                
            reviews = data['reviews']
            for review in reviews:
                clean_text = re.sub(r'\[.*?\]', '', review['review'])
                all_reviews_text.append(clean_text)
            
            print(f"  成功获取 {len(reviews)} 条评论。")
            cursor = data['cursor'] # 获取下一页的 'cursor'
            time.sleep(3) 

        except Exception as e:
            print(f"  请求过程中发生异常: {e}")
            break
            
    print(f"--- 共获取 {len(all_reviews_text)} 条 {review_type} 评论文本 ---")
    return " ".join(all_reviews_text)


def process_and_plot(text_positive, text_negative):
    
    if not os.path.exists(FONT_PATH):
        print(f"失败：字体路径 '{FONT_PATH}' 不存在。")
        return

    # 1. 中文分词
    words_pos = jieba.lcut(text_positive)
    words_neg = jieba.lcut(text_negative)
    
    # 2. 过滤停用词
    text_pos_filtered = " ".join([w for w in words_pos if w.strip() not in STOPWORDS and len(w.strip()) > 1])
    text_neg_filtered = " ".join([w for w in words_neg if w.strip() not in STOPWORDS and len(w.strip()) > 1])

    if not text_pos_filtered or not text_neg_filtered:
        print("  过滤后文本为空，无法生成词云图。")
        return

    # 3. 创建 WordCloud 对象
    # 好评词云 (暖色调)
    wc_pos = WordCloud(
        font_path=FONT_PATH,
        background_color='white',
        width=800,
        height=600,
        colormap='Oranges', 
        max_words=100
    )
    
    # 差评词云 (冷色调)
    wc_neg = WordCloud(
        font_path=FONT_PATH,
        background_color='black',
        width=800,
        height=600,
        colormap='Blues',
        max_words=100
    )

    wc_pos.generate(text_pos_filtered)
    wc_neg.generate(text_neg_filtered)
    
    # 4. 绘制对比图 (1行2列)
    fig, axes = plt.subplots(1, 2, figsize=(20, 10))
    
    # 绘制好评图
    axes[0].imshow(wc_pos, interpolation='bilinear')
    axes[0].set_title('👍 好评关键词', fontsize=25, color='orange', pad=20)
    axes[0].axis('off')
    
    # 绘制差评图
    axes[1].imshow(wc_neg, interpolation='bilinear')
    axes[1].set_title('👎 差评关键词', fontsize=25, color='blue', pad=20)
    axes[1].axis('off')
    
    plt.suptitle(f'Steam 游戏 (AppID: {APP_ID}) 评测对比', fontsize=30, y=1.02)
    plt.tight_layout()
    
    # 保存
    output_image = f'steam_reviews_comparison_{APP_ID}.png'
    plt.savefig(output_image, dpi=300, bbox_inches='tight')
    print(f"\n 成功！对比词云图已保存为 '{output_image}'")
    # plt.show() # 如果在本地IDE中，可以取消注释以显示

# --- 主程序 ---
def main_creative():
    # 1. 爬取数据
    text_positive = fetch_steam_reviews(APP_ID, 'positive', num=500)
    text_negative = fetch_steam_reviews(APP_ID, 'negative', num=500)
    
    if text_positive and text_negative:
        process_and_plot(text_positive, text_negative)
    else:
        print("未能获取到足够的评论数据，程序终止。")

if __name__ == "__main__":
    main_creative()