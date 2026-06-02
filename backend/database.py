import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "qingyuan.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn

def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS attractions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            rating TEXT NOT NULL,
            location TEXT NOT NULL,
            description TEXT,
            highlights TEXT,
            price TEXT,
            duration TEXT,
            category TEXT NOT NULL,
            image_gradient TEXT DEFAULT '#2D6A4F,#52B788',
            sort_order INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            attraction_id INTEGER NOT NULL,
            author TEXT DEFAULT '匿名游客',
            content TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (attraction_id) REFERENCES attractions(id)
        );

        CREATE TABLE IF NOT EXISTS routes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            attractions TEXT,
            tag TEXT,
            tag_color TEXT DEFAULT '#2D6A4F',
            sort_order INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS contact_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT,
            message TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now')),
            replied INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS site_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            page_views INTEGER DEFAULT 0
        );
    """)

    # Seed data if empty
    cursor = conn.execute("SELECT COUNT(*) as cnt FROM attractions")
    if cursor.fetchone()["cnt"] == 0:
        _seed_data(conn)

    cursor = conn.execute("SELECT COUNT(*) as cnt FROM site_stats")
    if cursor.fetchone()["cnt"] == 0:
        conn.execute("INSERT INTO site_stats (page_views) VALUES (0)")

    conn.commit()
    conn.close()

def _seed_data(conn):
    attractions = [
        ("连州地下河", "5A", "连州市东陂镇大洞村", "华南唯一巨型地下溶洞暗河，全长1.5公里，四季恒温18°C。拥有洞中有洞、洞中有桥、洞中有河、洞中有瀑布四大绝景。", "乘船探秘地下银河|千奇百怪钟乳石景观|四季恒温18°C|中国洞河奇观", "约¥100", "建议2小时", "核心景点", "#2D6A4F,#52B788", 1),
        ("古龙峡", "4A", "清远市清新区太和镇", "拥有12项世界纪录！国际漂流赛道全程6063米，落差378米，被誉为浪尖上的过山车。", "12项世界纪录|漂流赛道6063米|云天玻霸玻璃大峡谷|万丈崖瀑布群", "约¥220", "建议3-4小时", "核心景点", "#D4A84B,#E6C86E", 2),
        ("黄腾峡", "4A", "清远市清城区", "漂流之王！全程4.8公里，130多处落差。天门悬廊是世界最长高空环形玻璃观景台，周长168米，离地500米。", "漂流全程4.8公里|130多处大小落差|天门悬廊500米高空|夜晚灯光秀", "¥178起", "建议3小时", "核心景点", "#52B788,#74C69D", 3),
        ("英西峰林走廊", "4A", "英德市黄花镇", "绵延20公里喀斯特峰丛，上千座石灰岩山峰，被誉为广东小桂林。洞天仙境有华南第一天坑之称。", "1000+座石灰岩山峰|洞天仙境华南第一天坑|骑行徒步胜地|峰林晓镇热气球", "免费", "建议1天", "核心景点", "#40916C,#74C69D", 4),
        ("千年瑶寨", "4A", "连南瑶族自治县", "全国最大、最古老、最有特色的瑶寨，始建于宋代，保留368幢明清青砖瓦房。", "始建于宋代|368幢明清青砖瓦房|盘王节国家级非遗|瑶族刺绣体验", "约¥80", "建议半天", "核心景点", "#1B4332,#2D6A4F", 5),
        ("清新温矿泉", "4A", "清远市清新区", "中国第一个4A级温泉度假区，融合山水诗意与温泉养生。水温42-65°C，富含多种矿物质。", "中国首个4A温泉度假区|水温42-65°C|矿物质丰富|山水诗意环境", "咨询景区", "建议半天", "温泉休闲", "#52B788,#95D5B2", 6),
        ("宝晶宫", "4A", "英德市", "集溶洞、湖泊、花海、茶园为一体。溶洞全长1680米，内有龙王宝殿奇观。", "溶洞全长1680米|天宫玻璃桥|蹦极项目|天鹅湖游船", "咨询景区", "建议半天", "温泉休闲", "#2D6A4F,#40916C", 7),
        ("金子山", "4A", "连山壮族瑶族自治县", "海拔1417米，广东第八高峰。80度陡峭天梯步道挑战极限，冬季可观雾凇云海，被誉为岭南雪乡。", "海拔1417米|80度天梯步道|冬季雾凇云海|岭南雪乡", "约¥70", "建议半天", "自然奇观", "#D4A84B,#E8C876", 8),
        ("广东第一峰", "4A", "阳山县", "海拔1902米，广东最高峰！可观云海、赏冰雪，配套天泉温泉度假村。", "广东最高峰1902米|云海日出|天泉温泉度假村|登顶俯瞰粤湘", "约¥98", "建议半天", "自然奇观", "#2D6A4F,#52B788", 9),
    ]
    conn.executemany(
        "INSERT INTO attractions (name, rating, location, description, highlights, price, duration, category, image_gradient, sort_order) VALUES (?,?,?,?,?,?,?,?,?,?)",
        attractions
    )

    routes = [
        ("经典一日游", "连州地下河（5A）+ 湟川三峡（4A）——上午探地下河，下午游船", "1,2", "推荐 AAAAA", "#2D6A4F", 1),
        ("漂流探险一日游", "古龙峡（4A）+ 黄腾峡（4A）——刺激与美景兼得", "3,4", "推荐 AAAA+", "#52B788", 2),
        ("民族风情游", "千年瑶寨（4A）+ 广东瑶族博物馆——感受瑶族千年文化", "5", "推荐 AAAA", "#D4A84B", 3),
        ("自然山水两日游", "英西峰林 + 洞天仙境 + 宝晶宫——骑行徒步，溶洞湖泊，温泉收尾", "4,7", "推荐 AAAAA", "#1B4332", 4),
    ]
    conn.executemany(
        "INSERT INTO routes (name, description, attractions, tag, tag_color, sort_order) VALUES (?,?,?,?,?,?)",
        routes
    )

# Auto-init
init_db()
