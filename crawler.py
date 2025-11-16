import requests
import xml.etree.ElementTree as ET
import time
import re
import os


HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36 Edg/142.0.0.0',
    'Referer': 'https://www.bilibili.com/',
    'Cookie': "buvid3=72686EC8-3574-AC3B-D5F5-F17F4CE0D0A079264infoc; b_nut=1754894579; _uuid=DDAF3106B-C395-3C103-F583-4A72E54F6EFF78095infoc; buvid_fp=67753742774471af81d8b885a2889d11; enable_web_push=DISABLE; buvid4=569B26C1-45D5-F127-D4BC-D305AE4B441481211-025081114-MRUdRg7QEgsY2lJ8yJGvAw%3D%3D; bmg_af_switch=1; bili_jct=0ab63e7695ed4a28df2d1c352ae559df; DedeUserID=60370977; DedeUserID__ckMd5=c605a5590997b7bb; theme-tip-show=SHOWED; sid=79ybb6o6; rpdid=|(kmJ))lul~|0J'u~lR)mlJYu; LIVE_BUVID=AUTO7417554313329338; theme-avatar-tip-show=SHOWED; hit-dyn-v2=1; CURRENT_QUALITY=116; share_source_origin=QQ; bmg_src_def_domain=i2.hdslb.com; PVID=1; bsource=search_bing; CURRENT_FNVAL=4048; bili_ticket=eyJhbGciOiJIUzI1NiIsImtpZCI6InMwMyIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3NjM1NDI2ODAsImlhdCI6MTc2MzI4MzQyMCwicGx0IjotMX0.L7l_BXMLfwT20pPbWPbRGCjkOO8mRp1kY17dC-ccsJ4; bili_ticket_expires=1763542620; b_lsid=372B2CD1_19A8C359427; bp_t_offset_60370977=1135812910405124096; home_feed_column=4; browser_resolution=1357-954"
}

# 搜索关键词
KEYWORDS = ['大语言模型', '大模型', 'LLM']

PAGES_PER_KEYWORD = 6
VIDEOS_PER_PAGE = 20 # B站搜索API目前每页返回20个

# 基础API
SEARCH_API_URL = "https://api.bilibili.com/x/web-interface/search/type"
VIEW_API_URL = "https://api.bilibili.com/x/web-interface/view"
DANMAKU_API_URL = "https://api.bilibili.com/x/v1/dm/list.so"

# 爬取间隔（秒）
SLEEP_TIME = 2


def search_videos(keyword, pages):
    """根据关键词搜索视频，获取bvid列表"""
    bvids = []
    print(f"--- 正在搜索关键词: '{keyword}' ---")
    for page in range(1, pages + 1):
        print(f"  正在爬取第 {page} 页...")
        params = {
            'search_type': 'video',
            'keyword': keyword,
            'order': 'totalrank', 
            'page': page
        }
        try:
            response = requests.get(SEARCH_API_URL, params=params, headers=HEADERS)
            response.raise_for_status() # 如果状态码不是200，则引发异常
            data = response.json()

            if data['code'] != 0:
                print(f"  搜索API返回错误: {data['message']}")
                break

            result = data.get('data', {}).get('result', [])
            if not result:
                print("  该页没有更多结果。")
                break
            
            for video in result:
                bvids.append(video['bvid'])
            
            print(f"  成功获取 {len(result)} 个视频 BVID。")
            time.sleep(SLEEP_TIME) 

        except Exception as e:
            print(f"  搜索请求失败: {e}")
            print("  !! 失败：可能是Cookie/Header失效或IP被限制。")
            break
    return bvids


def get_cid(bvid):
    """根据bvid获取cid (弹幕ID)"""
    params = {"bvid": bvid}
    try:
        response = requests.get(VIEW_API_URL, params=params, headers=HEADERS)
        response.raise_for_status()
        data = response.json()
        if data['code'] == 0:
            return data['data']['cid']
        else:
            print(f"  获取CID失败 (BVID: {bvid}): {data['message']}")
            return None
    except Exception as e:
        print(f"  获取CID请求异常 (BVID: {bvid}): {e}")
        return None

def get_danmaku(cid):
    """根据cid获取弹幕列表"""
    url = f"{DANMAKU_API_URL}?oid={cid}"
    danmaku_list = []
    try:
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()
        
        # B站弹幕是XML格式，需要指定UTF-8编码
        response.encoding = 'utf-8'
        
        # 使用ElementTree解析XML
        root = ET.fromstring(response.text)
        
        # 弹幕文本在 <d> 标签中
        for d in root.findall('d'):
            if d.text:
                danmaku_list.append(d.text)
        return danmaku_list
    
    except ET.ParseError:
        print(f"  XML解析失败 (CID: {cid})。可能是弹幕为空或格式错误。")
        return []
    except Exception as e:
        print(f"  获取弹幕请求异常 (CID: {cid}): {e}")
        return []

# --- 主执行程序 ---
def main():
    print("--- B站弹幕爬虫启动 ---")
    
    # 检查Headers是否已配置
    if "请替换" in HEADERS['User-Agent'] or "请替换" in HEADERS['Cookie']:
        print("\错误：请在代码中填入您自己的 'User-Agent' 和 'Cookie'！")
        print("程序已终止。")
        return

    all_bvids = set() # 使用set自动去重
    
    for keyword in KEYWORDS:
        bvids = search_videos(keyword, PAGES_PER_KEYWORD)
        all_bvids.update(bvids)
        print(f"关键词 '{keyword}' 搜索完毕，目前总计 {len(all_bvids)} 个独立BVID。")

    print(f"\n--- 搜索完成，共获取到 {len(all_bvids)} 个不重复的视频BVID ---")
    print(f"--- 目标是爬取 {min(len(all_bvids), 360)} 个视频 ---")
    
    # 限制最多爬取360个
    target_bvids = list(all_bvids)[:360]
    all_danmaku = []
    
    output_filename = 'danmaku_list.txt'
    
    # 如果文件已存在，先删除，以便重新写入
    if os.path.exists(output_filename):
        os.remove(output_filename)
        print(f"已删除旧文件: {output_filename}")

    print("\n--- 开始逐个爬取视频弹幕 ---")
    
    for i, bvid in enumerate(target_bvids):
        print(f"\n正在处理第 {i+1}/{len(target_bvids)} 个视频 (BVID: {bvid})...")
        
        # 1. 获取 CID
        cid = get_cid(bvid)
        if not cid:
            time.sleep(SLEEP_TIME) # 即使失败也要等待
            continue
        
        print(f"  成功获取 CID: {cid}")
        time.sleep(SLEEP_TIME) # 等待
        
        # 2. 获取弹幕
        danmaku = get_danmaku(cid)
        if danmaku:
            print(f"  成功获取 {len(danmaku)} 条弹幕。")
            
            # 3. 实时写入文件
            try:
                with open(output_filename, 'a', encoding='utf-8') as f:
                    for dm in danmaku:
                        f.write(dm.strip() + '\n')
                all_danmaku.extend(danmaku)
            except Exception as e:
                print(f"  写入文件失败: {e}")
        else:
            print(f"  未获取到弹幕 (CID: {cid})。")
            
        time.sleep(SLEEP_TIME) 
        
    print("\n--- 爬取完毕 ---")
    print(f"总共爬取了 {len(target_bvids)} 个视频")
    print(f"总共获取了 {len(all_danmaku)} 条弹幕")
    print(f"所有弹幕已保存到 '{output_filename}'")
    
    print("\n下一步：请使用 '2.2 数据统计' 和 '2.3 数据可视化' 的代码来处理这个 'danmaku_list.txt' 文件。")

if __name__ == "__main__":
    main()