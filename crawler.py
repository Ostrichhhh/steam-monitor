import pyodbc
import requests
import time
from datetime import datetime

# 数据库连接配置（专门针对你本地默认实例的秘密通道，免网线免防火墙）
CONN_STR = (
    "DRIVER={SQL Server};"
    "SERVER=(local);"
    "DATABASE=SteamMonitorDB;"
    "Trusted_Connection=yes;"
)

# 全球前 50 款畅销/打折大作黄金列表（覆盖 10%~90% 全折扣段，专为滑动条过滤与大数据答辩设计）
REAL_APP_IDS = [
    2358720, 1245620, 1623730, 1091500, 1174180, 227300, 444090, 251570, 105600, 413150,
    1184370, 435150, 2379780, 1966720, 1551360, 2669320, 1286580, 2195250, 1446780, 550,
    292030,  # 巫师3：狂猎
    271590,  # GTA5
    400,     # 传送门 Portal
    218620,  # 收获日2 Payday 2
    252490,  # 腐蚀 Rust
    394360,  # 钢铁雄心4
    281990,  # 群星 Stellaris
    322330,  # 饥荒联机版
    646570,  # 生化危机7
    883710,  # 生化危机2重制版
    1238810, # 战地5
    1238840, # 战地1
    489830,  # 上古卷轴5：天际特别版
    582010,  # 怪物猎人：世界
    1449850, # 哥地亚战纪
    1151640, # 极限竞速：地平线4
    949230,  # 城市：天际线
    391540,  # 战锤：全面战争
    1794680, # 吸血鬼幸存者
    2050650, # 生化危机4重制版
    1868140, # 卧龙：苍天陨落
    1145360, # 哈迪斯 Hades
    1593500, # 战神 God of War
]

def fetch_all_discounts():
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()
        
        # 核心防封锁大杀器：给 Python 穿上真正的 Windows 谷歌浏览器外衣（Headers）
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Referer': 'https://store.steampowered.com/'
        }
        
        print(f"🚀 正在通过高级网络伪装，批量扫描 {len(REAL_APP_IDS)} 款全球大作真实售价...")
        
        for app_id in REAL_APP_IDS:
            detail_url = f"https://store.steampowered.com/api/appdetails?appids={app_id}&cc=cn&l=zh-cn"
            try:
                res = requests.get(detail_url, headers=headers, timeout=10)
                detail_data = res.json()
                
                if detail_data and detail_data[str(app_id)]["success"]:
                    game_data = detail_data[str(app_id)]["data"]
                    game_name = game_data["name"]
                    
                    if "price_overview" in game_data:
                        price_info = game_data["price_overview"]
                        discount_percent = price_info.get("discount_percent", 0)
                        
                        # 严格核心清洗：只抓取当前真正正在打折商品（折扣 > 0%），免费和原价游戏直接过滤
                        if discount_percent == 0:
                            continue
                        
                        orig_price = price_info["initial"] / 100.0
                        curr_price = price_info["final"] / 100.0
                        
                        # 检测游戏是否已经在仓库中
                        cursor.execute("SELECT 1 FROM Steam_Games WHERE GameID = ?", app_id)
                        exists = cursor.fetchone()
                        now = datetime.now()
                        
                        if not exists:
                            # 写入时完全去掉 DiscountRate 列，严格服从 SQL 端的计算列规则
                            cursor.execute(
                                "INSERT INTO Steam_Games (GameID, GameName, OriginalPrice, CurrentPrice, LastUpdated) VALUES (?, ?, ?, ?, ?)",
                                app_id, game_name, orig_price, curr_price, now
                            )
                            print(f"✨ [捕捉大史低] 《{game_name}》| 原价: ¥{orig_price} -> 现价: ¥{curr_price} | 实时折扣: -{discount_percent}%")
                        else:
                            # 更新时同样不手动修改 DiscountRate，交由数据库内部处理
                            cursor.execute(
                                "UPDATE Steam_Games SET CurrentPrice = ?, OriginalPrice = ?, LastUpdated = ? WHERE GameID = ?",
                                curr_price, orig_price, now, app_id
                            )
                            print(f"🔄 [数据同步刷新] 《{game_name}》最新价格: ¥{curr_price} | 折扣: -{discount_percent}%")
                            
                        # 写入历史价格表（触发器毫秒级联动）
                        cursor.execute(
                            "INSERT INTO Price_History (GameID, RecordedPrice, RecordedDate) VALUES (?, ?, ?)",
                            app_id, curr_price, now
                        )
                
                # 优雅减速，防止访问过快被 Steam 暂时拉黑 IP
                time.sleep(0.4)
                
            except Exception:
                continue
                
        conn.commit()
        conn.close()
        print("\n🏆 【大批量真折扣资产】已全自动安全灌入您的数据库！")
    except Exception as e:
        print(f"❌ 运行崩溃: {e}")

if __name__ == "__main__":
    fetch_all_discounts()
