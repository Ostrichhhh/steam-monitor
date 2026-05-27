import streamlit as st
import pyodbc

# 1. 网页全局基础配置
st.set_page_config(page_title="PixelSteam 史低监控", page_icon="🕹️", layout="wide")

# 2. 注入“复古红白机/暗黑像素风”的自定义 CSS 样式
st.markdown("""
    <style>
    /* 引入复古像素字体（如果用户电脑没有，会自动降级为等宽黑体） */
    @import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap');
    
    .stApp {
        background: linear-gradient(to bottom, #10151f 0%, #070a0f 100%);
        color: #a3c2de;
        font-family: 'Courier New', Courier, monospace;
    }
    
    /* 侧边栏像素风格 */
    [data-testid="stSidebar"] {
        background-color: #0b0e14 !important;
        border-right: 4px solid #1f2d3d;
    }
    
    /* 像素大标题 */
    .pixel-title {
        color: #00ffcc !important;
        text-align: center;
        font-weight: bold;
        text-transform: uppercase;
        letter-spacing: 2px;
        text-shadow: 3px 3px 0px #ff0055;
        margin-bottom: 40px;
    }
    
    /* 🎮 像素风游戏卡片容器 */
    .game-box {
        background: #16202d;
        border: 3px solid #2a3f5a;
        padding: 15px;
        margin-bottom: 20px;
        box-shadow: 5px 5px 0px #000000;
        display: flex;
        gap: 20px;
        align-items: center;
    }
    .game-box:hover {
        border-color: #00ffcc;
        box-shadow: 5px 5px 0px #ff0055;
    }
    
    /* 🖼️ 游戏封面像素边框 */
    .game-img {
        width: 220px;
        height: 102px;
        object-fit: cover;
        border: 2px solid #3a4b5b;
        box-shadow: 2px 2px 0px #000000;
    }
    
    /* 🏷️ 复古绿底黑字像素折扣标签 */
    .pixel-discount {
        background-color: #a3d200;
        color: #000000;
        padding: 6px 10px;
        font-size: 22px;
        font-weight: bold;
        text-shadow: none;
        box-shadow: 2px 2px 0px #000000;
    }
    
    /* 按钮魔改：街机投币风按钮 */
    .stButton>button {
        background: #ff0055 !important;
        color: white !important;
        border: 2px solid #ffffff !important;
        font-weight: bold;
        box-shadow: 3px 3px 0px #000000;
        text-transform: uppercase;
    }
    .stButton>button:hover {
        background: #00ffcc !important;
        color: #000000 !important;
        box-shadow: 1px 1px 0px #000000;
        transform: translate(2px, 2px);
    }
    </style>
""", unsafe_allow_html=True)

# 3. 连接本地默认实例
def get_db_connection():
    conn_str = (
        "DRIVER={SQL Server};"
        "SERVER=(local);"         
        "DATABASE=SteamMonitorDB;" 
        "Trusted_Connection=yes;"   
    )
    return pyodbc.connect(conn_str)

# 像素标题渲染
st.markdown("<h1 class='pixel-title'>🕹️ PIXEL-STEAM 史低特惠雷达 🕹️</h1>", unsafe_allow_html=True)

# 4. 侧边栏：面板过滤器与追踪
st.sidebar.markdown("<h2 style='color:#00ffcc;'>🎛️ 筛选条件</h2>", unsafe_allow_html=True)
filter_discount = st.sidebar.slider("最低折扣要求(%)：", min_value=0, max_value=95, value=25)

st.sidebar.markdown("---")
st.sidebar.markdown("<h2 style='color:#ff0055;'>🛰️ 锁定新目标</h2>", unsafe_allow_html=True)
game_id = st.sidebar.number_input("输入游戏 AppID：", min_value=1, value=1184370)

if st.sidebar.button("INSERT TO RADAR (追踪)"):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO User_Wishlists (UserEmail, GameID, ExpectedDiscount) VALUES (?, ?, ?)",
            'LocalPlayer', game_id, filter_discount
        )
        conn.commit()
        st.sidebar.success(f"TARGET LOCKED: 成功锁定游戏 {game_id}！")
        conn.close()
    except pyodbc.IntegrityError:
        st.sidebar.warning("TARGET EXISTS: 目标已在雷达中！")
    except Exception as e:
        st.sidebar.error(f"ERROR: {e}")

# 5. 主界面：读取数据库，结合动态图片网址进行“图文排版”
st.header(f"📡 雷达扫描结果：折扣 >= {filter_discount}% 的游戏大作")

try:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 💡 亮点：不仅查出名字价格，顺便把主键 GameID 也查出来，用来生成图片网址！
    query = """
        SELECT GameID, GameName, OriginalPrice, CurrentPrice, CAST(DiscountRate*100 AS INT) 
        FROM Steam_Games 
        WHERE CAST(DiscountRate*100 AS INT) >= ?
        ORDER BY DiscountRate DESC
    """
    cursor.execute(query, filter_discount)
    rows = cursor.fetchall()
    conn.close()
    
    if rows:
        for row in rows:
            g_id = row[0]
            g_name = row[1]
            orig_p = row[2]
            curr_p = row[3]
            discount = row[4]
            
            # 🎯 拼装官方无水印的封面图片高清直链
            img_url = f"https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/{g_id}/header.jpg"
            
            # 使用 HTML Flex 布局，把图片码在左边，文字和价格码在右边，完美对称！
            st.markdown(f"""
                <div class="game-box">
                    <img class="game-img" src="{img_url}" onerror="this.src='https://via.placeholder.com/220x102/16202d/ffffff?text=Pixel_Game'"/>
                    
                    <div style="flex: 2; padding-left: 10px;">
                        <h3 style="color: #ffffff; margin: 0 0 5px 0; font-size: 22px; font-weight: bold;">《{g_name}》</h3>
                        <div style="color: #00ffcc; font-size: 12px; font-family: monospace;">SYS_STATUS: DATA_OK | APP_ID: {g_id}</div>
                    </div>
                    
                    <div style="flex: 1; display: flex; align-items: center; justify-content: flex-end; gap: 20px;">
                        <div class="pixel-discount">-{discount}%</div>
                        <div style="text-align: right; min-width: 90px;">
                            <div style="color: #8f98a0; text-decoration: line-through; font-size: 13px;">¥{orig_p}</div>
                            <div style="color: #00ffcc; font-size: 24px; font-weight: bold;">¥{curr_p}</div>
                        </div>
                    </div>
                </div>
            """, unsafe_allow_html=True)
    else:
        st.info(f"💡 报告长官：雷达未扫描到满足 -{filter_discount}% 折扣的游戏，调低过滤器试试！")

except Exception as e:
    st.error(f"无法读取数据库，错误信息: {e}")
