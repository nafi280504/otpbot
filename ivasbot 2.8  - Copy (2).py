import time
import sys
import json
import re
from datetime import datetime
import requests
from collections import deque

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import WebDriverException, TimeoutException

# =====================================================
# 🚀 IVASBOT 2.8 – Advanced Edition
#   - OTP formatting fixed 🔑
#   - Country flag improved (Bolivia added 🇧🇴)
#   - Multi-OTP detection
#   - Smart Spam Filter v2
#   - Service auto-logo (Google 📧, Facebook 📘, Telegram ✈️, etc.)
#   - Memory Leak Fix (cache capped at 1000)
#   - Auto Restart Safety
# =====================================================

# ====== Configuration ======
BOT_TOKEN = "8473804913:AAEcBKzmxcv2UdUiywIcK9J4QY4GnFGKPP0"
CHAT_ID = "-1002728590324"

EMAIL = "nafi320410@gmail.com"
PASSWORD = "Nafi1210"
LOGIN_URL = "https://www.ivasms.com/login"
INBOX_URL = "https://www.ivasms.com/portal/live/my_sms"

CHECK_INTERVAL = 1.0  # প্রতি ১ সেকেন্ডে চেক করবে
MAX_CACHE = 1000      # Memory cap

# ====== Terminal Log ======
def log(message, level="INFO"):
    colors = {"INFO": "\033[94m", "SUCCESS": "\033[92m", "ERROR": "\033[91m", "RESET": "\033[0m"}
    now = datetime.now().strftime("%H:%M:%S")
    try:
        print(f"{colors.get(level, '')}[{level} {now}] {message}{colors['RESET']}")
    except Exception:
        print(f"[{level} {now}] {message}")

# ====== Pretty Banner ======
def banner():
    art = (
        "\n"
        "╔══════════════════════════════════════════════╗\n"
        "║ 🚀 IVASBOT 2.8 – Live SMS Monitor            ║\n"
        "║ ✨ Advanced Edition | 🔑 OTP Smart Extractor  ║\n"
        "║ 🌍 Auto Country Flag | 🛡️ Spam Filter v2      ║\n"
        "║ ♻️ Auto-Restart | 💾 Memory Leak Fix          ║\n"
        "╚══════════════════════════════════════════════╝\n"
    )
    try:
        print("\033[96m" + art + "\033[0m")
    except Exception:
        print(art)

# ====== Telegram Send ======
def send_to_telegram(text, buttons=None):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    if buttons is None:
        buttons = [
            [
                {"text": "🚀 CHANNEL", "url": "https://t.me/numberchannelbynafi"},
                {"text": "☎️ NUMBER", "url": "https://t.me/numberchannelbynafi"},
            ],
            [
                {"text": "🆘 SUPPORT", "url": "https://t.me/Nafi1210"},
                {"text": "⭐ PREMIUM", "url": "https://t.me/Nafi1210"}
            ]
        ]
    data = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "Markdown",
        "disable_web_page_preview": True,
        "reply_markup": json.dumps({"inline_keyboard": buttons})
    }
    try:
        resp = requests.post(url, data=data, timeout=10)
        if resp.status_code == 200:
            log("Message sent to Telegram ✅", "SUCCESS")
        else:
            log(f"Telegram API non-200 ({resp.status_code}): {resp.text[:200]}", "ERROR")
    except Exception as e:
        log(f"Telegram পাঠাতে সমস্যা: {e}", "ERROR")

# ====== Country → Flag Emoji ======
_COUNTRY_MAP = {
    "BANGLADESH": "BD", "BD": "BD",
    "INDIA": "IN", "IN": "IN",
    "PAKISTAN": "PK", "PK": "PK",
    "NEPAL": "NP", "NP": "NP",
    "SRI LANKA": "LK", "SRI-LANKA": "LK", "LK": "LK",
    "UNITED STATES": "US", "UNITED STATES OF AMERICA": "US", "USA": "US", "US": "US", "AMERICA": "US",
    "UNITED KINGDOM": "GB", "UK": "GB", "GB": "GB", "ENGLAND": "GB",
    "CANADA": "CA", "CA": "CA",
    "AUSTRALIA": "AU", "AU": "AU",
    "GERMANY": "DE", "DE": "DE",
    "FRANCE": "FR", "FR": "FR",
    "ITALY": "IT", "IT": "IT",
    "SPAIN": "ES", "ES": "ES",
    "SAUDI ARABIA": "SA", "KSA": "SA", "SA": "SA",
    "UAE": "AE", "UNITED ARAB EMIRATES": "AE", "AE": "AE",
    "QATAR": "QA", "QA": "QA",
    "OMAN": "OM", "OM": "OM",
    "TURKEY": "TR", "TR": "TR",
    "RUSSIA": "RU", "RU": "RU",
    "MALAYSIA": "MY", "MY": "MY",
    "SINGAPORE": "SG", "SG": "SG",
    "INDONESIA": "ID", "ID": "ID",
    "PHILIPPINES": "PH", "PH": "PH",
    "VIETNAM": "VN", "VN": "VN",
    "JAPAN": "JP", "JP": "JP",
    "CHINA": "CN", "CN": "CN",
    "BRAZIL": "BR", "BR": "BR",
    "MEXICO": "MX", "MX": "MX",
    "NIGERIA": "NG", "NG": "NG",
    "SOUTH AFRICA": "ZA", "ZA": "ZA",
    "IVORY COAST": "CI", "COTE DIVOIRE": "CI", "CÔTE D'IVOIRE": "CI", "COTE D'IVOIRE": "CI", "CI": "CI",
    "BOLIVIA": "BO", "BO": "BO",   # 🆕 Added Bolivia
}

def _iso2_to_flag(iso2: str) -> str:
    try:
        iso2 = iso2.upper()
        if len(iso2) != 2 or not iso2.isalpha():
            return ""
        return chr(ord(iso2[0]) - 65 + 0x1F1E6) + chr(ord(iso2[1]) - 65 + 0x1F1E6)
    except Exception:
        return ""

def country_to_flag(country_text: str) -> str:
    if not country_text:
        return ""
    name = country_text.strip().upper()
    name = re.sub(r"[^\w\s\-']", " ", name)
    name = re.sub(r"\d+", " ", name).strip()
    if name in _COUNTRY_MAP:
        return _iso2_to_flag(_COUNTRY_MAP[name])
    for token in re.split(r"\s+", name):
        if token in _COUNTRY_MAP:
            return _iso2_to_flag(_COUNTRY_MAP[token])
        if len(token) == 2 and token.isalpha():
            return _iso2_to_flag(token)
    return ""

# ====== OTP Extraction (multi-support) ======
OTP_KEYWORD_REGEX = re.compile(
    r"(?i)(?:otp|code|verification|passcode|pin|one[-\s]?time)\D{0,12}(\d{3,8}(?:-\d{2,4})?)"
)
OTP_FALLBACK_REGEX = re.compile(r"\b(\d{3,8}(?:-\d{2,4})?)\b")

def extract_all_otps(text: str):
    if not text:
        return []
    flat = text.replace("\n", " ")
    found = set()
    for m in OTP_KEYWORD_REGEX.finditer(flat):
        found.add(m.group(1))
    for m in OTP_FALLBACK_REGEX.finditer(flat):
        found.add(m.group(1))
    return list(found)

# ====== Smart Spam Filter v2 ======
def is_probable_spam(body: str, otps: list) -> bool:
    if not otps:
        key = ["offer", "discount", "sale", "win", "promo", "subscribe", "deal", "lottery"]
        short = len(body.strip()) < 20
        bad = any(k in body.lower() for k in key)
        return short or bad
    return False

# ====== Service → Emoji ======
SERVICE_MAP = {
    "GOOGLE": "📧", "GMAIL": "📧",
    "FACEBOOK": "📘", "META": "📘",
    "INSTAGRAM": "📸",
    "TELEGRAM": "✈️",
    "WHATSAPP": "💬",
    "TWITTER": "🐦", "X": "🐦",
    "MICROSOFT": "💻",
    "APPLE": "🍎",
    "AMAZON": "🛒",
    "PAYPAL": "💲",
    "DISCORD": "🎮",
}

def service_logo(service: str) -> str:
    if not service:
        return ""
    name = service.upper()
    for k, v in SERVICE_MAP.items():
        if k in name:
            return v
    return ""

# ====== Message Formatter ======
def format_message(cols):
    try:
        full_text = cols[0].strip() if len(cols) > 0 else ""
        parts = full_text.split()
        if len(parts) > 1:
            main_number = parts[-1]
            country_name = " ".join(parts[:-1])
            country_name = re.sub(r"\d+", "", country_name).strip()
        else:
            main_number = "N/A"
            country_name = full_text or "Unknown"

        service = cols[1].strip() if len(cols) > 1 else "Unknown"
        status_paid = cols[2].strip() if len(cols) > 2 else "N/A"
        limit = cols[3].strip() if len(cols) > 3 else "N/A"
        body = cols[4].strip() if len(cols) > 4 else ""

        otp_codes = extract_all_otps(body)
        flag = country_to_flag(country_name)
        logo = service_logo(service)

        if not otp_codes:
            title = "⚠️ *NO OTP DETECTED*"
        else:
            title = "✨° *NEW OTP ALERT* °‼️"

        formatted = (
            f"{title}\n\n"
            f"{flag} *{country_name}*\n"
            f"📞 *Number:* `{main_number}`\n"
        )

        if otp_codes:
            formatted += "🔐 *OTP(s):* " + ", ".join(f"`{o}` 🔑" for o in otp_codes) + "\n"

        formatted += (
            f"⚙️ *Service:* {service} {logo}\n"
            f"💰 *Paid:* {status_paid} 💵\n"
            f"📊 *Limit:* {limit} ♾️\n"
            f"⏰ *Time:* `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`\n\n"
            f"💌 *Full Message:*\n"
            f"```\n{body}\n```\n\n"
            f"👨‍💻 *Contact Admin:* [@Nafi1210](https://t.me/Nafi1210)\n"
            f"📢 *Join Now NAFI Channels:* 🎯🔥🚀"
        )
        return formatted, otp_codes
    except Exception as e:
        log(f"ফরম্যাট করার সময় সমস্যা: {e}", "ERROR")
        return None, []

# ====== Selenium Setup ======
def create_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-infobars")
    options.add_argument("--disable-popup-blocking")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    return driver

# ====== Login ======
def login(driver):
    driver.get(LOGIN_URL)
    WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.NAME, "email")))
    driver.find_element(By.NAME, "email").clear()
    driver.find_element(By.NAME, "email").send_keys(EMAIL)
    driver.find_element(By.NAME, "password").clear()
    driver.find_element(By.NAME, "password").send_keys(PASSWORD)
    driver.find_element(By.XPATH, "//button[@type='submit']").click()
    try:
        WebDriverWait(driver, 20).until(EC.url_contains("/portal"))
        log("✅ লগইন সফল হয়েছে!", "SUCCESS")
        return True
    except TimeoutException:
        log("❌ লগইন ব্যর্থ! ইমেইল/পাসওয়ার্ড চেক করুন", "ERROR")
        return False

# ====== MutationObserver ======
JS_OBSERVER = r"""
window.newMessages = window.newMessages || [];
function rowToCells(tr) {
    try { return Array.from(tr.querySelectorAll("td")).map(td => td.innerText.trim()); }
    catch (e) { return []; }
}
function pushRow(tr) {
    const cells = rowToCells(tr);
    if (cells && cells.length) { window.newMessages.push(cells); }
}
(function initObserver(){
    const table = document.querySelector("table");
    if (!table) return;
    const tbody = table.querySelector("tbody") || table;
    Array.from(tbody.querySelectorAll("tr")).forEach(tr => pushRow(tr));
    const observer = new MutationObserver(mutations => {
        mutations.forEach(mutation => {
            mutation.addedNodes.forEach(node => {
                if (node.nodeType === 1) {
                    if (node.nodeName === "TR") { pushRow(node); }
                    else { node.querySelectorAll && node.querySelectorAll("tr").forEach(tr => pushRow(tr)); }
                }
            });
        });
    });
    observer.observe(tbody, { childList: true, subtree: true });
})();
"""

# ====== Navigation helpers ======
def go_to_inbox(driver):
    driver.get(INBOX_URL)
    WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.TAG_NAME, "table")))
    log("📡 ইনবক্স পেজ লোড হয়েছে", "INFO")
    driver.execute_script(JS_OBSERVER)
    log("✅ লাইভ মনিটরিং শুরু...", "SUCCESS")

def restart_session():
    driver = create_driver()
    if not login(driver):
        driver.quit()
        raise RuntimeError("Login failed during restart_session()")
    go_to_inbox(driver)
    return driver

# ====== Main Monitor ======
def monitor_inbox():
    banner()
    sent_messages = deque(maxlen=MAX_CACHE)
    driver = None
    try:
        driver = restart_session()
    except Exception as e:
        log(f"Initial startup failed: {e}", "ERROR")
        sys.exit(1)

    consecutive_errors = 0

    while True:
        try:
            new_msgs = driver.execute_script("return (window.newMessages || []).splice(0);") or []
            for cols in new_msgs:
                if not cols:
                    continue
                msg_key = " | ".join(cols)
                if msg_key in sent_messages:
                    continue
                formatted, otp_codes = format_message(cols)
                if formatted:
                    extra_buttons = None
                    if not otp_codes:
                        extra_buttons = [[
                            {"text": "🔁 Refresh Inbox", "url": INBOX_URL},
                            {"text": "🆘 Report Issue", "url": "https://t.me/Nafi1210"}
                        ]]
                    send_to_telegram(formatted, buttons=extra_buttons)
                else:
                    send_to_telegram(f"📩 নতুন মেসেজ (raw):\n{msg_key}")
                sent_messages.append(msg_key)
                log(f"নতুন মেসেজ ফরওয়ার্ড হয়েছে: {msg_key}", "INFO")
            consecutive_errors = 0
            time.sleep(CHECK_INTERVAL)

        except (WebDriverException, TimeoutException) as e:
            log(f"Selenium error: {e}. Trying to recover…", "ERROR")
            consecutive_errors += 1
            try:
                try: driver.quit()
                except Exception: pass
                driver = restart_session()
                log("🔄 সেশন পুনরুদ্ধার হয়েছে", "SUCCESS")
                time.sleep(2)
            except Exception as ee:
                log(f"Session recovery failed: {ee}", "ERROR")
                if consecutive_errors >= 5:
                    send_to_telegram("❌ বহুবার ব্যর্থ — বট বন্ধ হয়ে গেছে। Restart করুন।")
                    break
                time.sleep(3)
        except Exception as e:
            log(f"Unexpected Error: {e}", "ERROR")
            consecutive_errors += 1
            if consecutive_errors >= 5:
                send_to_telegram("❌ বহুবার ব্যর্থ — বট বন্ধ হয়ে গেছে। Restart করুন।")
                break
            time.sleep(2)
    try:
        if driver: driver.quit()
    except Exception: pass

if __name__ == "__main__":
    monitor_inbox()