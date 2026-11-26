import json
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

VN_TZ = timezone(timedelta(hours=7))

QUERIES = {
    "macro": "xuất nhập khẩu Việt Nam hải quan 2026",
    "agri": "xuất khẩu nông sản cà phê điều gạo Việt Nam",
    "textile": "xuất nhập khẩu dệt may vải sợi Việt Nam",
    "machinery": "nhập khẩu máy móc thiết bị logistics cảng biển"
}

def get_rss_news(keyword, limit=4):
    encoded = urllib.parse.quote(keyword)
    url = f"https://news.google.com/rss/search?q={encoded}&hl=vi&gl=VN&ceid=VN:vi"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    items = []
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            xml_data = resp.read()
        root = ET.fromstring(xml_data)
        for item in root.findall('./channel/item')[:limit]:
            title_raw = item.find('title').text or ""
            link = item.find('link').text or ""
            source_el = item.find('source')
            source = source_el.text if source_el is not None else "Tin thị trường"
            title = title_raw.rsplit(' - ', 1)[0]
            pub_date = item.find('pubDate').text or ""
            items.append({
                "title": title,
                "link": link,
                "source": source,
                "time": pub_date[:16]
            })
    except Exception as e:
        print(f"Lỗi lấy tin {keyword}: {e}")
    return items

data = {
    "updated_at": datetime.now(VN_TZ).strftime("%d/%m/%Y • %H:%M GMT+7"),
    "macro": get_rss_news(QUERIES["macro"]),
    "agri": get_rss_news(QUERIES["agri"]),
    "textile": get_rss_news(QUERIES["textile"]),
    "machinery": get_rss_news(QUERIES["machinery"])
}

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
import json
import os
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

VN_TZ = timezone(timedelta(hours=7))
NOW = datetime.now(VN_TZ)

QUERIES = {
    "macro": "xuất nhập khẩu Việt Nam hải quan 2026",
    "agri": "xuất khẩu nông sản cà phê điều gạo Việt Nam",
    "textile": "xuất nhập khẩu dệt may vải sợi Việt Nam",
    "machinery": "nhập khẩu máy móc thiết bị logistics cảng biển"
}

POLICY_QUERY = "quy định mới xuất nhập khẩu thông tư hải quan Bộ Công Thương"

def get_rss_news(keyword, limit=4):
    encoded = urllib.parse.quote(keyword)
    url = f"https://news.google.com/rss/search?q={encoded}&hl=vi&gl=VN&ceid=VN:vi"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    items = []
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            xml_data = resp.read()
        root = ET.fromstring(xml_data)
        for item in root.findall('./channel/item')[:limit]:
            title_raw = item.find('title').text or ""
            link = item.find('link').text or ""
            source_el = item.find('source')
            source = source_el.text if source_el is not None else "Cơ quan quản lý"
            title = title_raw.rsplit(' - ', 1)[0]
            pub_date = item.find('pubDate').text or ""
            items.append({
                "title": title,
                "link": link,
                "source": source,
                "time": pub_date[:16]
            })
    except Exception as e:
        print(f"Lỗi lấy dữ liệu {keyword}: {e}")
    return items

# Đọc dữ liệu cũ để giữ lịch sử 15 ngày cho mục Chính sách & Quy định
old_data = {}
if os.path.exists("data.json"):
    try:
        with open("data.json", "r", encoding="utf-8") as f:
            old_data = json.load(f)
    except Exception:
        old_data = {}

policies = old_data.get("policies", [])
policy_updated_at = old_data.get("policy_updated_at", "")
last_policy_ts = old_data.get("policy_timestamp", 0)

# Kiểm tra nếu đã qua 15 ngày (15 * 86400 giây) hoặc chưa có dữ liệu chính sách thì tự động cập nhật
if (NOW.timestamp() - last_policy_ts) >= (15 * 86400) or not policies:
    raw_policies = get_rss_news(POLICY_QUERY, limit=5)
    if raw_policies:
        policies = [
            {
                "code": p["source"],
                "scope": "Quy định XNK & Hải quan",
                "summary": p["title"],
                "effective": p["time"],
                "link": p["link"]
            }
            for p in raw_policies
        ]
        policy_updated_at = NOW.strftime("%d/%m/%Y")
        last_policy_ts = int(NOW.timestamp())

data = {
    "updated_at": NOW.strftime("%d/%m/%Y • %H:%M GMT+7"),
    "policy_updated_at": policy_updated_at,
    "policy_timestamp": last_policy_ts,
    "macro": get_rss_news(QUERIES["macro"]),
    "agri": get_rss_news(QUERIES["agri"]),
    "textile": get_rss_news(QUERIES["textile"]),
    "machinery": get_rss_news(QUERIES["machinery"]),
    "policies": policies
}

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
