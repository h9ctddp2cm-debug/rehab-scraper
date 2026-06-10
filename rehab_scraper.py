import requests
from bs4 import BeautifulSoup
import time
import random
import os
from supabase import create_client, Client

# ==========================================
# 1. 自動讀取 Supabase 連線設定 (不需手動修改)
# ==========================================
SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")

if SUPABASE_URL and SUPABASE_KEY:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
else:
    supabase = None
    print("⚠️ 未偵測到 Supabase 設定，將以測試模式運行（不寫入數據庫）")

# ==========================================
# 2. 10個PDF入面所有產品嘅主資料庫
# ==========================================
PRODUCT_DATABASE = [
    # 1. 便椅
    {"sku": "H-61-G-D-PW3", "name": "不銹鋼沐浴便廁椅", "supplier": "just_med"},
    {"sku": "ECM30442", "name": "304不銹鋼沐浴便椅", "supplier": "medicare"},
    {"sku": "ECM30444S", "name": "304不銹鋼沐浴便椅(短)", "supplier": "medicare"},
    # 2. 沖涼椅
    {"sku": "FS-798L", "name": "靠背沐浴椅", "supplier": "just_med"},
    {"sku": "FHA-DW-3500", "name": "洗澡椅", "supplier": "health_top"},
    {"sku": "FHA-FZK-186/B", "name": "鋁合金可摺疊U形沐浴椅", "supplier": "health_top"},
    # 3. 電動床
    {"sku": "GHM-NB-888", "name": "二功能電動護理床", "supplier": "get_health"},
    {"sku": "FHA-FO-KS-828A/888B", "name": "電動三功能護理床", "supplier": "health_top"},
    {"sku": "EHB00055", "name": "3尺電動三攪鋼板護理床", "supplier": "medicare"},
    # 4. 氣墊床褥
    {"sku": "RX-AM40A", "name": "ROSSMAX 條狀氣墊床褥", "supplier": "just_med"},
    {"sku": "SING-0009", "name": "台灣 Brick 減壓氣墊床", "supplier": "healthy_living"},
    # 5. 斜台板
    {"sku": "FHA-WS-RUB", "name": "橡膠門檻斜板", "supplier": "health_top"},
    {"sku": "WOH-TRRUB-RUB-1525-2", "name": "WONSH 膠斜台", "supplier": "just_med"},
    # 6. 扶手
    {"sku": "NOT-F19467", "name": "防滑浴室扶手", "supplier": "just_med"},
    {"sku": "EMS00532", "name": "白色尼龍鋁管防滑扶手", "supplier": "medicare"},
    {"sku": "DBPE-0001", "name": "安全防滑扶手", "supplier": "healthy_living"},
    # 7. 輪椅
    {"sku": "AD-0171", "name": "Advanced 7510 多功能輕輪椅", "supplier": "healthy_living"},
    {"sku": "ALP-DS1807PF-T05", "name": "Alpha T05 自助式輪椅", "supplier": "just_med"},
    {"sku": "GHM-WC-EX2", "name": "Invacare Tracer EX2 輪椅", "supplier": "get_health"},
    # 8. 浴缸板
    {"sku": "NOT-L71134", "name": "NUVO 沐浴板/沖涼板", "supplier": "just_med"},
    {"sku": "ESB00100", "name": "塑料沐浴板連扶手", "supplier": "medicare"},
    # 9. 長柄夾
    {"sku": "NOT-L36237", "name": "多用途取物夾/手鉗", "supplier": "just_med"},
    {"sku": "TF-50-1100", "name": "多用途取物夾", "supplier": "golden_horse"},
    {"sku": "FHA-HE-1626", "name": "取物器", "supplier": "health_top"},
    # 10. 坐廁增高器
    {"sku": "FHA-TB-9000", "name": "廁所加高器", "supplier": "health_top"},
    {"sku": "NOT-M53564", "name": "廁所加高器 (2吋/4吋)", "supplier": "just_med"},
    {"sku": "EMS00600", "name": "廁所加高器", "supplier": "medicare"}
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def scrape_price(sku, supplier):
    """去網店搵價錢嘅功能"""
    try:
        if supplier == "health_top":
            # 唯健康 搜尋
            res = requests.get(f"https://healthtop.com.hk/products?search={sku}", headers=HEADERS, timeout=10)
            if res.status_code == 200:
                soup = BeautifulSoup(res.text, 'html.parser')
                price_tag = soup.find(class_="price") or soup.find(class_="variant-price")
                if price_tag:
                    return price_tag.text.strip()
                    
        elif supplier == "just_med":
            # 真善美 搜尋
            res = requests.get(f"https://www.justmed.com.hk/product-list.php?key={sku}", headers=HEADERS, timeout=10)
            if res.status_code == 200:
                soup = BeautifulSoup(res.text, 'html.parser')
                price_tag = soup.find(class_="product-price-sale") or soup.find(class_="price")
                if price_tag:
                    return price_tag.text.strip()
                    
        elif supplier == "healthy_living":
            # 盈康 搜尋
            res = requests.get(f"https://www.healthy-living.com.hk/index.php?route=product/search&search={sku}", headers=HEADERS, timeout=10)
            if res.status_code == 200:
                soup = BeautifulSoup(res.text, 'html.parser')
                price_tag = soup.find(class_="price-new") or soup.find(class_="price")
                if price_tag:
                    return price_tag.text.strip()
    except Exception as e:
        print(f"❌ 連線失敗 [{sku}]: {e}")
    return None

def main():
    print("🚀 [自動化爬蟲] 啟動，開始掃描各大復康網店...")
    
    success_count = 0
    
    for item in PRODUCT_DATABASE:
        sku = item["sku"]
        name = item["name"]
        supplier = item["supplier"]
        
        # 去網頁搵最新價錢
        current_price = scrape_price(sku, supplier)
        
        # 👑 核心過濾：只有網上有價錢，先會寫入或更新數據庫
        if current_price:
            print(f"✅ 搵到價錢: [{sku}] {name} -> 價格: {current_price}")
            
            if supabase:
                data = {
                    "sku": sku,
                    "name": name,
                    "price": current_price,
                    "supplier_channel": supplier,
                    "image_path": f"images/{sku}.png",
                    "last_updated": time.strftime("%Y-%m-%d %H:%M:%S")
                }
                # Upsert：有就自動 Update 價錢，冇就新增
                supabase.table("active_products").upsert(data).execute()
                success_count += 1
        else:
            print(f"❌ 網店未上架/已停產，略過: [{sku}] {name}")
            
        # 隨機停 1 至 3 秒，防止被封鎖
        time.sleep(random.uniform(1.0, 3.0))
        
    print(f"\n📊 掃描完畢！今日成功上架/更新咗 {success_count} 件產品。")

if __name__ == "__main__":
    main()
