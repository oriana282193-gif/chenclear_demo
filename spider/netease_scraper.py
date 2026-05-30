#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网易云音乐歌手数据采集脚本
==========================
采集歌手公开数据，用于商业价值评估报告。

目标歌手: 陈一豪Clear (歌手 ID: 32893629)
数据来源: https://music.163.com/artist/32893629

采集内容:
  Sheet 1 - 歌手信息 : 歌手名、粉丝数、专辑数、歌曲数、简介
  Sheet 2 - 热歌数据 : 前10首热歌的歌曲名、热度、播放量、收藏量、评论数
  Sheet 3 - 热门评论 : 指定歌曲的最热评论（昵称、内容、点赞数）
                          后续可用于高频词汇总结图 / 词云分析

免责声明:
  - 本脚本仅供学习研究使用，请遵守网易云音乐用户协议及相关法律法规。
  - 请合理控制请求频率，避免对服务造成压力。

=====================================================================
 [用户指南] 如何获取 Cookie
=====================================================================
 1. 使用 Chrome/Edge 浏览器打开 https://music.163.com 并登录你的账号
 2. 按 F12 打开开发者工具 → 切换到 "Network"(网络) 标签
 3. 刷新页面 (F5)
 4. 在 Network 列表中点击第一个请求 (通常是 music.163.com)
 5. 在右侧 "Request Headers"(请求标头) 中找到 "cookie:" 一行
 6. 右键 → "Copy value" → 将完整的 Cookie 值粘贴到下方 __COOKIE 变量中
 7. 注意: Cookie 有有效期，过期后需要重新获取

 提示: 采集播放量、收藏量等数据需要登录态 Cookie。
       如果没有 Cookie，脚本仍可运行，但播放量/收藏量字段会显示为 0。

=====================================================================

安装依赖:
   pip install requests openpyxl pycryptodome beautifulsoup4 lxml

作者: Claude (AI Assistant)
日期: 2026-05-30
"""

import requests
import json
import time
import random
import re
import os
import sys
import base64
from datetime import datetime

# 解决 Windows GBK 控制台输出 Unicode 问题
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except AttributeError:
    pass

# ================================================================
# pycryptodome 用于 AES 加密（weapi 需要）
# pycryptodome 安装: pip install pycryptodome
CRYPTO_AVAILABLE = False
for _crypto_module in ["Crypto.Cipher", "Cryptodome.Cipher"]:
    try:
        AES = __import__(_crypto_module, fromlist=["AES"]).AES
        CRYPTO_AVAILABLE = True
        break
    except ImportError:
        continue

if not CRYPTO_AVAILABLE:
    print("⚠️  未检测到 pycryptodome/cryptodome，如需完整功能请执行: pip install pycryptodome")

# openpyxl 用于 Excel 输出
try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    print("❌ 需要 openpyxl 库，请执行: pip install openpyxl")
    exit(1)

# BeautifulSoup 用于解析 HTML
try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False
    print("⚠️  未检测到 beautifulsoup4，部分 HTML 解析功能受限: pip install beautifulsoup4")

# ================================================================
# >>>  配置区域 - 修改这里来自定义采集行为  <<<
# ================================================================

# 歌手 ID（陈一豪Clear = 32893629）
ARTIST_ID = 32893629

# 🔑 你的网易云音乐登录 Cookie（必填！否则播放量等数据无法获取）
#    格式: "MUSIC_U=xxxxx; __csrf=xxxxx; ..."
#    【使用说明】从浏览器开发者工具中复制 Cookie 值填入下方引号内
__COOKIE = "_iuqxldmzr_=32; _ntes_nnid=9379005d1d40751885cdcd7cc732fa70,1780060316406; _ntes_nuid=9379005d1d40751885cdcd7cc732fa70; NMTID=00O1ur5r3l1t7szOUoXjIb2Bf-6PE8AAAGec9zd8Q; WEVNSM=1.0.0; WNMCID=uvojji.1780060322218.01.0; ntes_utid=tid._.FK4e6Iumm%252FdBVwVQBEfS7T8O4vHvu21J._.0; WM_NI=YRL4O1gz7%2Bl3phZrL29Q9wdG83bprKbBje7PDcoQHVnoIzL0KmJ6FmR12A5uNNdBAwH5NXske0OKJJkf4Dlb3YX5DWau4nalToFXH3mNGS5sW1Ar3jLMzTEkHaBIf5A8Z2w%3D; WM_NIKE=9ca17ae2e6ffcda170e2e6ee92d625b299bb97c5598b8e8fb2c54f978a8f83d67e98b1a090ae59e9affe89d92af0fea7c3b92a9b8e84d5ce3ba5a6f9ccef39b4b89693cf3afb8ff798e74dfcedae91f141a29ea686b65c88bda1b2cb5eaeb1879bcf3c89b386d7c56792effea2b87f8e92aca3c47d8ceb82b9f261a7f081acc942a9bafca5ef6af18798d6c75da3abfc8fe46898b18ab9cb39af9289b4b87995ef8f93b2629093b6b5c8618cbf8eaae53f83e896d3f637e2a3; WM_TID=5fjgAwKya91AFFFVQBaT6X9PprCrriwM; sDeviceId=YD-qFvPnv2nColFBhEQQEKSvS5Pt6Dury1J; __snaker__id=1kPIfPjtGujiObTX; __csrf=7e91b9c4e8ecc51f029fde960e457b60; MUSIC_U=00286210D4B55179148B5939A9933934E1138425DD677F4C6B4DC3E78F7F5012FB0B1766C483907E19F37ACA42C7BEAC11D5D5743146B4390BF7E8FBFF8A4B14086517BB59191F9F5C2946B906CC19DF598BA2469358A0D3DF254116388C64C1DCF3F1BD8A40228546954EB9C90368AB23896926FDA56A4FFE3FF0EFDF1A9D74C3C86D991A59873EC630AF6D962F4104CAEDD4158A1F2395F59CA868C3AB8AC87331E46415548C2F5FDC49014996A025A446959E07CDAD7BD6AB704EAB0438796B7E085E9390C13398717499FD1D743A81E5F852FF1F41F3EEF508D3262210764BB0F0FB847B0A8B0BBE17A01FFD50059EE76F0F295AA5A0871F47E6FDD3AD64D2FB623F65F9D32628D37C88429CDF8E8176D0B23C509E5F66404258329177D101A9B319D5D122B24AAFEC9EFD9DE5FE9A6C4614B8BC66D425059FAFA158FA8A8E230F3BC45675D6CC0FE58354EED3F01E7B31A208AD50CA3F0A9F833FD4381EDFC18AB12B4321B56EC22E3C506C39C8B84619BA8C11440560404140D13341A3DDFAFDA3A1D8038054ADC57C972911BFC338813BB946D0997CADE4490469D06B9; ntes_kaola_ad=1; csrfToken=wSIpJ-Dz5eSJpAay-c0CgXqg; gdxidpyhxdE=33%2FR3kkV6ka7v3Kg7YOPcWvffP7ASsi%2FJ6aWqXp%5Cm567PzgV0UywMGfR9j9gQNWfdj%5CZZo1JANBTPy64ast7qdjM%2FzXt%5Ce5ZadK7h9LSxZei%5CxArtT%5CLk2gshuUEtX%2BztCVB%5C5qAUj3ouepgaU7RTjNu16f5Lq4IVAUxSRo2PWyUC6IZ%3A1780062914201; JSESSIONID-WYYY=xdlr0darcBc%2FtCKBPQfrfliGtJJW1BrP7lVOgCUzhxuJ8VFUga%2Fo00Y30WrAR8TxXbKcBrerONN4ipwiGADg5fT92iSy0VHEgxY2UpiXq%2Bol%5CFv1ssMX0%2FWy%2Fc3rNwd9TIqCDc%2Fu0ViW2OCJOT3Hk3w6YUCOKj3sstZKasVqs6et5ehx%3A1780063857249"

# 热门歌曲取前 N 首
TOP_N = 10

# 热门评论取前 N 条
HOT_COMMENT_LIMIT = 30

# 请求延时范围（秒），避免请求过快被限制
REQUEST_DELAY_MIN = 1.0
REQUEST_DELAY_MAX = 2.0

# 请求超时（秒）
REQUEST_TIMEOUT = 15

# 输出 Excel 文件名
OUTPUT_FILE = "netease_artist_data.xlsx"

# 输出目录（相对于脚本路径，统一放在 spider-output/）
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "spider-output")

# ================================================================
# NetEase weapi 加密常量（通常不需要修改）
# ================================================================

# AES 固定密钥 (NONCE)
WEAPI_NONCE = "0CoJUm6Qyw8W8jud"

# AES IV
WEAPI_IV = b"0102030405060708"

# RSA 公钥指数 (十六进制)
WEAPI_PUB_KEY = "010001"

# RSA 模数 (十六进制)
WEAPI_MODULUS = (
    "00e0b509f6259df8642dbc35662901477df22677ec152b5ff68ace615bb7b"
    "725152b3ab17a876aea8a5aa76d2e417629ec4ee341f56135fccf6952801"
    "04e0312ecbda92557c93870114af6c9d05c4f7f0c3685b7a46bee2559325"
    "75cce10b424d813cfe4875d3e82047b97ddef52741d546b8e289dc6935b3"
    "ece0462db0a22b8e7"
)


# ================================================================
# 工具函数
# ================================================================

def random_ua() -> str:
    """生成随机的 User-Agent，降低被识别为爬虫的风险"""
    ua_list = [
        # Chrome on Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
        # Edge on Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36 Edg/125.0.0.0",
        # Firefox on Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:127.0) Gecko/20100101 Firefox/127.0",
    ]
    return random.choice(ua_list)


def build_headers(referer: str = "https://music.163.com/") -> dict:
    """构建请求头（不包含 Cookie，Cookie 通过 session 的 CookieJar 管理）"""
    headers = {
        "User-Agent": random_ua(),
        "Referer": referer,
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate",
        "Connection": "keep-alive",
        "X-Real-IP": f"{random.randint(100, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}",
    }
    return headers


def delay_request():
    """随机延时，避免触发反爬机制"""
    delay = random.uniform(REQUEST_DELAY_MIN, REQUEST_DELAY_MAX)
    time.sleep(delay)


def create_session() -> requests.Session:
    """创建带重试和连接池的 session，并将 Cookie 注入到 CookieJar"""
    session = requests.Session()
    session.headers.update(build_headers())

    # 将 Cookie 注入到 session 的 CookieJar（比只放在 headers 中更可靠）
    if __COOKIE:
        cookie_str = __COOKIE.strip()
        try:
            cookie_str.encode("latin-1")
        except UnicodeEncodeError:
            cleaned = ""
            for ch in cookie_str:
                try:
                    ch.encode("latin-1")
                    cleaned += ch
                except UnicodeEncodeError:
                    cleaned += " "
            cookie_str = cleaned

        for item in cookie_str.split(";"):
            item = item.strip()
            if "=" in item:
                key, value = item.split("=", 1)
                key, value = key.strip(), value.strip()
                if key and value:
                    session.cookies.set(key, value, domain=".music.163.com", path="/")

    adapter = requests.adapters.HTTPAdapter(
        max_retries=2,
        pool_connections=5,
        pool_maxsize=10,
    )
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def warmup_session(session: requests.Session):
    """
    预热 Session: 访问歌手页面确保 Cookie/CSRF 被服务器接收。
    网易云音乐 API 需要先访问页面建立会话状态。
    """
    if not __COOKIE:
        return

    print("🌐 正在预热 Session（访问歌手页面建立会话）...")
    try:
        headers = build_headers()
        headers["Accept"] = "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
        # 先访问首页
        resp = session.get(
            "https://music.163.com/",
            headers=headers,
            timeout=REQUEST_TIMEOUT,
        )
        # 再访问歌手页
        delay_request()
        resp = session.get(
            f"https://music.163.com/artist?id={ARTIST_ID}",
            headers=headers,
            timeout=REQUEST_TIMEOUT,
        )
        if resp.status_code == 200:
            print(f"✅ Session 预热完成（状态码: {resp.status_code}）")
        else:
            print(f"⚠️  页面访问返回 {resp.status_code}，API 可能受限")
    except Exception as e:
        print(f"⚠️  Session 预热异常: {e}")


# ================================================================
# weapi 加密实现
# ================================================================

def _create_secret_key(length: int = 16) -> str:
    """生成随机的 16 字符密钥"""
    chars = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    return "".join(random.choice(chars) for _ in range(length))


def _aes_encrypt(text: str, key: str) -> str:
    """
    AES-128-CBC 加密
    - key: 密钥字符串
    - IV: 固定值 0102030405060708
    - 填充: PKCS7
    - 输出: base64 字符串
    """
    if not CRYPTO_AVAILABLE:
        raise RuntimeError("pycryptodome 未安装，无法进行 weapi 加密")

    # PKCS7 填充
    pad_len = 16 - len(text) % 16
    text += chr(pad_len) * pad_len

    cipher = AES.new(
        key.encode("utf-8"),
        AES.MODE_CBC,
        WEAPI_IV,
    )
    encrypted = cipher.encrypt(text.encode("utf-8"))
    return base64.b64encode(encrypted).decode("utf-8")


def _rsa_encrypt(text: str) -> str:
    """
    NetEase 非标准 RSA 加密
    1. 反转字符串
    2. 每个字符转为 2 位十六进制
    3. 模幂运算 c = m^e mod n
    4. 填充至 256 个十六进制字符
    """
    # 反转
    reversed_text = text[::-1]
    # 转十六进制
    hex_str = "".join(f"{ord(c):02x}" for c in reversed_text)
    # 模幂运算
    e = int(WEAPI_PUB_KEY, 16)
    n = int(WEAPI_MODULUS, 16)
    m = int(hex_str, 16)
    encrypted = pow(m, e, n)
    # 填充至 256 十六进制字符
    result = format(encrypted, "x").zfill(256)
    return result


def weapi_encrypt(data: dict) -> tuple:
    """
    weapi 加密入口
    输入: 原始数据字典
    输出: (params, encSecKey) 元组
    """
    if not CRYPTO_AVAILABLE:
        raise RuntimeError("需要 pycryptodome 支持 weapi 加密")

    text = json.dumps(data, separators=(",", ":"))
    secret_key = _create_secret_key()
    # 第一层: 用 NONCE 加密
    first_pass = _aes_encrypt(text, WEAPI_NONCE)
    # 第二层: 用随机密钥加密
    params = _aes_encrypt(first_pass, secret_key)
    # RSA 加密随机密钥
    enc_sec_key = _rsa_encrypt(secret_key)
    return params, enc_sec_key


def weapi_post(session: requests.Session, url: str, data: dict) -> dict:
    """
    发送 weapi POST 请求
    自动进行参数加密
    """
    params, enc_sec_key = weapi_encrypt(data)
    form_data = {
        "params": params,
        "encSecKey": enc_sec_key,
    }
    headers = build_headers()
    try:
        resp = session.post(
            url,
            data=form_data,
            headers=headers,
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ weapi POST 请求失败: {e}")
        return {}
    except json.JSONDecodeError as e:
        print(f"❌ weapi 响应 JSON 解析失败: {e}")
        return {}


def safe_get(url: str, session: requests.Session = None) -> dict:
    """
    安全的 GET 请求，自动处理请求头和异常
    返回解析后的 JSON 字典
    """
    close_session = False
    if session is None:
        session = create_session()
        close_session = True

    try:
        headers = build_headers()
        resp = session.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        text = resp.text.strip()

        # 调试: 如果响应太短，可能有问题
        if len(text) < 10:
            print(f"  ⚠️  API 返回了空或过短的响应 (长度={len(text)}, 状态码={resp.status_code})")
            print(f"  ⚠️  响应内容: {text[:200]}")
            return {}

        # 检查是否被重定向到登录页
        if "登录" in text[:300] and ("login" in resp.url or "sign" in resp.url):
            print(f"  ⚠️  请求被重定向到登录页，Cookie 可能已过期")
            return {}

        # 尝试解析 JSON
        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            print(f"  ⚠️  JSON 解析失败: {e}")
            print(f"  ⚠️  响应前 300 字符: {text[:300]}")
            return {"_html": text}

    except requests.exceptions.RequestException as e:
        print(f"❌ GET 请求失败 [{url[:60]}...]: {e}")
        return {}
    finally:
        if close_session:
            session.close()


# ================================================================
# 数据采集函数
# ================================================================

def _extract_csrf(cookie_str: str) -> str:
    """从 Cookie 中提取 __csrf 值，用于 API 参数"""
    if not cookie_str:
        return ""
    match = re.search(r'(?:^|;)\s*__csrf\s*=\s*(\S+?)(?:;|$)', cookie_str)
    return match.group(1) if match else ""


def _try_api_endpoints(
    base_urls: list, session: requests.Session
) -> dict:
    """
    依次尝试多个 API 端点，返回第一个成功的结果。
    base_urls: [(url, call_kwargs), ...]
    """
    for item in base_urls:
        if isinstance(item, str):
            url, kwargs = item, {}
        else:
            url, kwargs = item

        delay_request()
        try:
            headers = build_headers()
            resp = session.get(url, headers=headers, timeout=REQUEST_TIMEOUT, **kwargs)
            resp.raise_for_status()
            text = resp.text.strip()

            if len(text) < 10:
                print(f"  ⚠️  [{url[:50]}...] 响应为空 (状态码 {resp.status_code})")
                continue

            # 检查 HTML 登录页
            if resp.status_code == 200 and ("登录" in text[:200] or "403" in text[:100]):
                print(f"  ⚠️  [{url[:50]}...] 返回了登录页/403，Cookie 可能过期")
                continue

            data = json.loads(text)
            if data.get("code") == 200 or data.get("artist") or data.get("hotSongs"):
                return data
            # 如果返回了有效 JSON 但 code 不是 200
            if isinstance(data, dict) and len(data) > 0:
                return data

        except json.JSONDecodeError as e:
            print(f"  ⚠️  [{url[:50]}...] JSON 解析失败: {e}")
            if text:
                print(f"     响应前 200 字符: {text[:200]}")
        except requests.exceptions.RequestException as e:
            print(f"  ⚠️  [{url[:50]}...] 请求失败: {e}")

    return {}


def get_artist_info(artist_id: int, session: requests.Session = None) -> dict:
    """
    获取歌手基本信息
    策略1: 从歌手页面 HTML 提取
    策略2: 从 API 端点获取（如果 HTML 提取失败）
    """
    own_session = False
    if session is None:
        session = create_session()
        own_session = True

    print(f"🔍 正在获取歌手基本信息...")
    info = {}

    try:
        # ===== 策略1: 从歌手页面 HTML 提取 =====
        page_url = f"https://music.163.com/artist?id={artist_id}"
        headers = build_headers(page_url)
        headers["Accept"] = "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"

        resp = session.get(page_url, headers=headers, timeout=REQUEST_TIMEOUT)
        if resp.status_code == 200:
            html_text = resp.text

            # 找 <textarea id="song-list-pre-data"> 中的 JSON 数据
            import html as html_module
            match = re.search(
                r'<textarea\s+id="song-list-pre-data"\s+style="display:none;">(.*?)</textarea>',
                html_text,
                re.DOTALL,
            )
            if match:
                json_str = html_module.unescape(match.group(1).strip())
                try:
                    song_data = json.loads(json_str)
                    if song_data and len(song_data) > 0:
                        first_song = song_data[0]
                        artists = first_song.get("artists", [])
                        if artists:
                            artist = artists[0]
                            info["歌手ID"] = artist.get("id", artist_id)
                            info["歌手名"] = artist.get("name", "")
                            info["别名"] = "、".join(artist.get("alias", [])) if isinstance(artist.get("alias"), list) else ""
                            info["专辑数"] = 0
                            info["歌曲数"] = len(song_data)
                            info["MV数"] = 0
                            info["简介"] = ""
                            info["账户ID"] = ""
                            print(f"✅ 从页面 HTML 提取到歌手信息: {info.get('歌手名', '')}")
                except json.JSONDecodeError:
                    pass

            # 尝试从页面提取 accountId
            acc_match = re.search(r'account[Ii]d["\']?\s*[:=]\s*["\']?(\d+)', html_text)
            if acc_match:
                info["账户ID"] = acc_match.group(1)

            # 尝试提取粉丝数
            fan_match = re.search(r'粉丝[：:]\s*([\d.]+[万wW]?)', html_text)
            if fan_match:
                info["粉丝数"] = fan_match.group(1)
            else:
                info["粉丝数"] = "未知"

        # 如果 HTML 提取失败，回退到 API
        if not info.get("歌手名"):
            print("⚠️  HTML 提取失败，尝试 API 端点...")
            csrf = _extract_csrf(__COOKIE)
            urls_to_try = [
                f"https://music.163.com/api/artist/{artist_id}",
                f"https://music.163.com/api/artist/{artist_id}?csrf_token={csrf}",
            ]
            data = _try_api_endpoints(urls_to_try, session)
            artist = data.get("artist", {})
            if artist and artist.get("name"):
                info = {
                    "歌手ID": artist.get("id", ""),
                    "歌手名": artist.get("name", ""),
                    "别名": "、".join(artist.get("alias", [])),
                    "专辑数": artist.get("albumSize", 0),
                    "歌曲数": artist.get("musicSize", 0),
                    "MV数": artist.get("mvSize", 0),
                    "简介": (artist.get("briefDesc", "") or "").strip(),
                    "账户ID": artist.get("accountId", ""),
                    "头像": artist.get("picUrl", ""),
                }

        # 尝试获取粉丝数（如果有账户 ID）
        if info.get("账户ID"):
            delay_request()
            print("🔍 正在获取粉丝数...")
            user_url = f"https://music.163.com/api/v1/user/detail/{info['账户ID']}"
            user_data = safe_get(user_url, session=session)
            profile = user_data.get("profile", {})
            info["粉丝数"] = profile.get("followeds", info.get("粉丝数", "未知"))
            info["性别"] = {0: "未知", 1: "男", 2: "女"}.get(profile.get("gender", 0), "未知")
            info["个人签名"] = (profile.get("signature", "") or "").strip()
            info["VIP类型"] = profile.get("vipType", 0)
            info["用户等级"] = user_data.get("level", 0)
            info["累计听歌数"] = user_data.get("listenSongs", 0)

    except Exception as e:
        print(f"❌ 获取歌手信息时出错: {e}")

    finally:
        if own_session:
            session.close()

    if not info.get("歌手名"):
        print("❌ 未能获取歌手信息，请检查：")
        print("   1. Cookie 是否已过期（需要重新从浏览器获取）")
        print("   2. 歌手 ID 是否正确")
        return {}

    print(f"✅ 歌手信息获取完成: {info.get('歌手名', '')} (粉丝: {info.get('粉丝数', '未知')})")
    return info


def get_hot_songs(artist_id: int, session: requests.Session = None) -> list:
    """
    获取歌手热门歌曲列表
    策略1: 从歌手页面 HTML 的 <textarea id="song-list-pre-data"> 提取
    策略2: 从 API 端点获取
    """
    own_session = False
    if session is None:
        session = create_session()
        own_session = True

    print(f"🔍 正在获取热门歌曲列表...")
    songs = []

    try:
        # ===== 策略1: 从页面 HTML 提取 =====
        page_url = f"https://music.163.com/artist?id={artist_id}"
        headers = build_headers(page_url)
        headers["Accept"] = "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"

        resp = session.get(page_url, headers=headers, timeout=REQUEST_TIMEOUT)
        if resp.status_code == 200:
            import html as html_module
            match = re.search(
                r'<textarea\s+id="song-list-pre-data"\s+style="display:none;">(.*?)</textarea>',
                resp.text,
                re.DOTALL,
            )
            if match:
                json_str = html_module.unescape(match.group(1).strip())
                raw_data = json.loads(json_str)
                if isinstance(raw_data, list) and len(raw_data) > 0:
                    print(f"✅ 从页面 HTML 提取到 {len(raw_data)} 首歌曲")
                    songs = raw_data
                    return songs

        # ===== 策略2: API 获取 =====
        print("⚠️  HTML 提取失败，尝试 API...")
        urls_to_try = [
            f"https://music.163.com/api/artist/{artist_id}",
            f"https://music.163.com/api/v1/artist/{artist_id}",
        ]
        data = _try_api_endpoints(urls_to_try, session)
        songs = data.get("hotSongs", [])

    except Exception as e:
        print(f"❌ 获取热门歌曲时出错: {e}")

    finally:
        if own_session:
            session.close()

    if songs:
        print(f"✅ 获取到 {len(songs)} 首热歌")
    else:
        print("❌ 未能获取热门歌曲列表")

    return songs


def get_song_detail_weapi(song_ids: list, session: requests.Session) -> dict:
    """
    通过 weapi 获取歌曲详情（含播放量/收藏量等）
    接口: POST /weapi/v3/song/detail
    """
    if not CRYPTO_AVAILABLE:
        print("⚠️  跳过 weapi 歌曲详情（pycryptodome 未安装）")
        return {}

    c_list = [{"id": sid} for sid in song_ids]
    payload = {
        "c": json.dumps(c_list, separators=(",", ":")),
        "ids": json.dumps(song_ids, separators=(",", ":")),
        "csrf_token": "",
    }

    url = "https://music.163.com/weapi/v3/song/detail"
    result = weapi_post(session, url, payload)
    return result


def augment_songs_with_play_data(
    songs: list, session: requests.Session
) -> list:
    """
    为歌曲列表补充热度数据。

    注意: NetEase 已不再通过 API 返回歌曲总播放量和总收藏量，
          playedNum 和 starredNum 返回的是当前登录用户的个人数据（通常为 0）。
          因此使用 popularity (0-100 热度值) 作为相对热度参考。
    """
    if not songs:
        return []

    song_ids = [s["id"] for s in songs]
    merged_data = {s["id"]: dict(s) for s in songs}

    # --- 通过 weapi 获取详情 ---
    if CRYPTO_AVAILABLE and __COOKIE:
        print("🔍 正在通过 weapi 获取歌曲详情 ...")
        delay_request()
        detail_result = get_song_detail_weapi(song_ids, session)
        weapi_songs = detail_result.get("songs", [])
        for ws in weapi_songs:
            sid = ws.get("id")
            if sid:
                merged_data[sid] = {**merged_data.get(sid, {}), **ws}
        print(f"✅ weapi 获取到 {len(weapi_songs)} 首歌曲详情")
    elif not __COOKIE:
        print("⚠️  未提供 Cookie，部分详情可能无法获取")
    elif not CRYPTO_AVAILABLE:
        print("⚠️  未安装 pycryptodome，跳过 weapi 获取")

    # --- 组装结果 ---
    enriched = []
    for idx, s in enumerate(songs):
        sid = s["id"]
        song_data = merged_data.get(sid, s)

        # 播放量/收藏量: NetEase API 只返回个人数据，总播放量已不对外开放
        # playedNum = 当前账号对该歌曲的播放次数（几乎为 0）
        # starredNum = 当前账号是否收藏（0/1）
        # 替代参考: popularity (0-100) 和 pop (0-100) 综合热度
        played_num = song_data.get("playedNum", 0) or 0
        starred_num = song_data.get("starredNum", 0) or 0
        popularity = song_data.get("popularity", 0) or 0
        pop_score = song_data.get("pop", 0) or 0
        score = song_data.get("score", 0) or 0

        enriched.append({
            "排名": idx + 1,
            "歌曲ID": sid,
            "歌曲名": s.get("name", ""),
            "时长(秒)": round((s.get("duration", 0) or 0) / 1000, 1),
            "个人播放次数": played_num,
            "是否收藏": "是" if starred_num else "否",
            "热度值(0-100)": round(max(popularity, pop_score), 1),
            "评分": score,
            "是否有MV": "是" if s.get("mvid", 0) else "否",
            "专辑": s.get("album", {}).get("name", ""),
        })

    return enriched


def get_song_comment_count(
    song_id: int, session: requests.Session
) -> int:
    """
    获取歌曲总评论数
    接口: GET /api/v1/resource/comments/R_SO_4_{songId}
    """
    url = (
        f"https://music.163.com/api/v1/resource/comments/"
        f"R_SO_4_{song_id}?limit=1&offset=0"
    )
    try:
        data = safe_get(url)
        total = data.get("total", 0)
        return total if isinstance(total, int) else 0
    except Exception as e:
        print(f"  ⚠️  获取评论数失败 (song={song_id}): {e}")
        return 0


def augment_songs_with_comment_counts(
    songs: list, session: requests.Session
) -> list:
    """
    为歌曲列表补充评论数
    """
    total = len(songs)
    for idx, s in enumerate(songs):
        delay_request()
        print(f"  💬 获取评论数 [{idx + 1}/{total}]: {s.get('歌曲名', '')}")
        comment_count = get_song_comment_count(s["歌曲ID"], session)
        s["评论数"] = comment_count
    return songs


def get_hot_comments(
    song_id: int,
    limit: int = 30,
    session: requests.Session = None,
) -> list:
    """
    获取歌曲热门评论
    接口: GET /api/v1/resource/comments/R_SO_4_{songId}

    返回数据可用于后续做高频词汇总结图 / 词云分析:
        "评论内容" 字段可直接进行中文分词和词频统计
    """
    own_session = False
    if session is None:
        session = create_session()
        own_session = True

    comments = []
    page_size = min(limit, 100)
    offset = 0

    try:
        while len(comments) < limit:
            url = (
                f"https://music.163.com/api/v1/resource/comments/"
                f"R_SO_4_{song_id}?limit={page_size}&offset={offset}"
            )
            data = safe_get(url)
            hot = data.get("hotComments", [])

            if not hot:
                break

            for c in hot:
                user = c.get("user", {})
                comments.append({
                    "昵称": user.get("nickname", ""),
                    "用户ID": user.get("userId", ""),
                    "评论内容": c.get("content", "").strip(),
                    "点赞数": c.get("likedCount", 0),
                    "评论时间": datetime.fromtimestamp(
                        c.get("time", 0) / 1000
                    ).strftime("%Y-%m-%d %H:%M"),
                    "IP属地": c.get("ipLocation", {}).get("location", ""),
                })

            total = data.get("total", 0)
            print(
                f"  📝 已获取 {len(comments)} 条评论 "
                f"(共 {total} 条评论，当前页码 {offset // page_size + 1})"
            )

            offset += page_size

            if len(comments) >= limit:
                comments = comments[:limit]
                break

            delay_request()

    except Exception as e:
        print(f"❌ 获取评论失败: {e}")

    finally:
        if own_session:
            session.close()

    print(f"✅ 共获取到 {len(comments)} 条热门评论")
    return comments


# ================================================================
# Excel 输出函数
# ================================================================

def _style_header(ws, row: int, max_col: int):
    """设置表头样式"""
    header_font = Font(name="微软雅黑", size=11, bold=True, color="FFFFFF")
    header_fill = PatternFill(
        start_color="4472C4", end_color="4472C4", fill_type="solid"
    )
    header_alignment = Alignment(
        horizontal="center", vertical="center", wrap_text=True
    )
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    for col in range(1, max_col + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border


def _auto_width(ws, max_col: int, max_row: int, min_width: int = 10, max_width: int = 60):
    """自动调整列宽"""
    for col in range(1, max_col + 1):
        col_letter = get_column_letter(col)
        max_len = min_width
        for row in range(1, max_row + 1):
            cell_value = ws.cell(row=row, column=col).value
            if cell_value is not None:
                length = sum(
                    2 if ord(c) > 127 else 1 for c in str(cell_value)
                )
                if length > max_len:
                    max_len = length
        ws.column_dimensions[col_letter].width = min(max_len + 2, max_width)


def save_to_excel(
    artist_info: dict,
    hot_songs: list,
    hot_comments: list,
    filename: str = "",
):
    """
    将所有数据保存到 Excel 文件
    不同 sheet 存储不同类型的数据
    """
    if not filename:
        filename = os.path.join(OUTPUT_DIR, OUTPUT_FILE)

    print(f"\n📝 正在写入 Excel 文件: {filename}")
    wb = Workbook()

    # ========== Sheet 1: 歌手信息 ==========
    ws1 = wb.active
    ws1.title = "歌手信息"
    ws1.sheet_properties.tabColor = "4472C4"

    ws1.cell(row=1, column=1, value="歌手信息报告")
    ws1.cell(row=1, column=1).font = Font(
        name="微软雅黑", size=14, bold=True, color="4472C4"
    )
    ws1.merge_cells("A1:B1")

    headers_1 = ["字段", "值"]
    for col, h in enumerate(headers_1, 1):
        ws1.cell(row=2, column=col, value=h)
    _style_header(ws1, 2, len(headers_1))

    info_fields = [
        "歌手名", "歌手ID", "别名", "粉丝数", "专辑数", "歌曲数",
        "MV数", "累计听歌数", "用户等级", "性别", "VIP类型",
        "个人签名", "简介",
    ]
    row_num = 3
    for field in info_fields:
        ws1.cell(row=row_num, column=1, value=field)
        ws1.cell(row=row_num, column=2, value=artist_info.get(field, ""))
        row_num += 1

    row_num += 1
    ws1.cell(row=row_num, column=1, value="数据采集时间")
    ws1.cell(
        row=row_num, column=2,
        value=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    _auto_width(ws1, 2, row_num)

    # ========== Sheet 2: 热歌数据 ==========
    ws2 = wb.create_sheet("热歌数据")
    ws2.sheet_properties.tabColor = "ED7D31"

    headers_2 = [
        "排名", "歌曲名", "歌曲ID", "时长(秒)", "个人播放次数",
        "是否收藏", "热度值(0-100)", "评论数", "评分", "是否有MV", "专辑",
    ]
    for col, h in enumerate(headers_2, 1):
        ws2.cell(row=1, column=col, value=h)
    _style_header(ws2, 1, len(headers_2))

    light_fill = PatternFill(
        start_color="FFF2CC", end_color="FFF2CC", fill_type="solid"
    )

    for idx, s in enumerate(hot_songs):
        row_num = idx + 2
        for col, key in enumerate(headers_2, 1):
            cell = ws2.cell(row=row_num, column=col, value=s.get(key, ""))
            cell.border = Border(
                left=Side(style="thin"), right=Side(style="thin"),
                top=Side(style="thin"), bottom=Side(style="thin"),
            )
            if idx % 2 == 1:
                cell.fill = light_fill

    _auto_width(ws2, len(headers_2), len(hot_songs) + 1)

    # ========== Sheet 3: 热门评论 ==========
    ws3 = wb.create_sheet("热门评论")
    ws3.sheet_properties.tabColor = "70AD47"

    headers_3 = [
        "序号", "歌曲名", "昵称", "用户ID", "评论内容", "点赞数",
        "评论时间", "IP属地",
    ]
    for col, h in enumerate(headers_3, 1):
        ws3.cell(row=1, column=col, value=h)
    _style_header(ws3, 1, len(headers_3))

    light_fill3 = PatternFill(
        start_color="E2EFDA", end_color="E2EFDA", fill_type="solid"
    )

    for idx, c in enumerate(hot_comments):
        row_num = idx + 2
        values = [
            idx + 1,
            c.get("歌曲名", ""),
            c.get("昵称", ""),
            c.get("用户ID", ""),
            c.get("评论内容", ""),
            c.get("点赞数", 0),
            c.get("评论时间", ""),
            c.get("IP属地", ""),
        ]
        for col, val in enumerate(values, 1):
            cell = ws3.cell(row=row_num, column=col, value=val)
            cell.border = Border(
                left=Side(style="thin"), right=Side(style="thin"),
                top=Side(style="thin"), bottom=Side(style="thin"),
            )
            cell.alignment = Alignment(wrap_text=True)
            if idx % 2 == 1:
                cell.fill = light_fill3

    _auto_width(ws3, len(headers_3), len(hot_comments) + 1)
    # 评论内容列加宽（方便后续词频分析）
    ws3.column_dimensions["D"].width = 60

    # ========== Sheet 4: 说明 ==========
    ws4 = wb.create_sheet("说明")
    ws4.sheet_properties.tabColor = "808080"

    notes = [
        ("字段说明", ""),
        ("", ""),
        ("【歌手信息】", ""),
        ("歌手ID", "网易云音乐内部数字标识"),
        ("粉丝数", "歌手账户的关注者数量（followeds），来自用户详情 API"),
        ("专辑数/歌曲数", "该歌手名下的专辑和歌曲总数"),
        ("累计听歌数", "歌手账户的个人累计听歌数"),
        ("热度值", "0-100 的标准化热度评分"),
        ("", ""),
        ("【热歌数据】", ""),
        ("播放量/收藏量", "⚠️ 网易云已不再通过 API 返回总播放量和总收藏量。playedNum/starredNum 返回的是当前登录用户的个人数据（通常为 0），改用热度值(0-100)作为相对热度参考"),
        ("热度值(0-100)", "0-100 的综合热度评分（来自 popularity + pop 字段），可作为歌曲热度的相对指标"),
        ("评论数", "歌曲的总评论数（来自评论 API）"),
        ("个人播放次数", "当前登录账号对该歌曲的播放次数"),
        ("", ""),
        ("【热门评论】", "包含 Top 10 歌曲各前 30 条热评，可用于后续做高频词汇总结图 / 词云分析"),
        ("歌曲名", "该评论所属的歌曲名称"),
        ("点赞数", "该评论获得的点赞数（likedCount）"),
        ("评论时间", "评论发表时间（北京时间）"),
        ("IP属地", "评论者的 IP 属地信息"),
        ("", ""),
        ("【数据来源】", ""),
        ("", "① 歌手 API: /api/artist/{id}"),
        ("", "② 用户详情 API: /api/v1/user/detail/{accountId}"),
        ("", "③ 评论 API: /api/v1/resource/comments/R_SO_4_{songId}"),
        ("", "④ weapi 加密: /weapi/v3/song/detail"),
        ("", "⑤ 歌手页面 HTML 提取: /artist?id={id}"),
        ("", ""),
        ("【注意事项】", ""),
        ("", "1. 网易云已不再通过 API 返回总播放量/总收藏量，改用热度值(0-100)作为相对参考"),
        ("", "2. playedNum（个人播放次数）和 starredNum（是否收藏）只反映当前 Cookie 账号的行为"),
        ("", "3. 请合理控制请求频率，避免对服务器造成压力"),
        ("", "4. 本数据仅供学习研究，请遵守网站用户协议"),
        ("", "5. 热门评论采集自 Top 10 歌曲，每首歌前 30 条，共 300 条"),
        ("", "6. 评论内容可用于后续做高频词汇总结图 / 词云分析（推荐 jieba 分词 + wordcloud）"),
        ("", f"7. 采集时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"),
    ]

    for idx, (field, desc) in enumerate(notes, 1):
        ws4.cell(row=idx, column=1, value=field)
        ws4.cell(row=idx, column=2, value=desc)

    ws4.column_dimensions["A"].width = 15
    ws4.column_dimensions["B"].width = 70

    # 保存
    for attempt in range(3):
        try:
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            wb.save(filename)
            break
        except PermissionError:
            if attempt < 2:
                base, ext = os.path.splitext(filename)
                filename = f"{base}_{datetime.now().strftime('%H%M%S')}{ext}"
                print(f"  ⚠️  原文件被占用，尝试保存为: {filename}")
            else:
                raise
    print(f"✅ 数据已保存到: {os.path.abspath(filename)}")


# ================================================================
# 主函数
# ================================================================

def main():
    """主流程"""
    print("=" * 60)
    print("  网易云音乐歌手数据采集工具")
    print("=" * 60)
    print(f"  歌手 ID: {ARTIST_ID}")
    print(f"  Cookie 状态: {'✅ 已提供' if __COOKIE else '❌ 未提供（数据受限）'}")
    print(f"  Crypto 状态: {'✅ 可用' if CRYPTO_AVAILABLE else '❌ 不可用'}")
    print(f"  输出目录: {OUTPUT_DIR}")
    print(f"  采集时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    session = create_session()

    try:
        # ---- Step 0: 预热 Session ----
        warmup_session(session)
        print()

        # ---- Step 1: 歌手基本信息 ----
        delay_request()
        artist_info = get_artist_info(ARTIST_ID, session=session)
        if not artist_info:
            print("❌ 无法获取歌手信息，终止采集")
            session.close()
            return

        print()

        # ---- Step 2: 热门歌曲 ----
        delay_request()
        raw_songs = get_hot_songs(ARTIST_ID, session=session)
        if not raw_songs:
            print("❌ 无法获取热门歌曲，终止采集")
            session.close()
            return

        raw_songs = raw_songs[:TOP_N]
        delay_request()
        hot_songs = augment_songs_with_play_data(raw_songs, session)

        print()

        # ---- Step 3: 评论数 ----
        print("📊 获取各歌曲评论数...")
        hot_songs = augment_songs_with_comment_counts(hot_songs, session)

        print()

        # ---- Step 4: 热门评论（遍历 Top 10 每首歌的前 30 条热评） ----
        all_hot_comments = []
        total_songs = len(hot_songs)
        print(f"💬 正在获取 Top {total_songs} 首歌的热门评论（每首前 {HOT_COMMENT_LIMIT} 条）...")
        for idx, song in enumerate(hot_songs):
            song_name = song.get("歌曲名", "")
            song_id = song.get("歌曲ID", "")
            print(f"\n  🎵 [{idx + 1}/{total_songs}] {song_name} (ID: {song_id})")
            delay_request()
            comments = get_hot_comments(
                song_id,
                limit=HOT_COMMENT_LIMIT,
                session=session,
            )
            # 为每条评论标记所属歌曲
            for c in comments:
                c["歌曲名"] = song_name
                c["歌曲ID"] = song_id
            all_hot_comments.extend(comments)

        print(f"\n✅ 共获取到 {len(all_hot_comments)} 条热门评论（来自 {total_songs} 首歌）")

        print()

        # ---- Step 5: 输出 Excel ----
        output_path = os.path.join(OUTPUT_DIR, OUTPUT_FILE)
        save_to_excel(artist_info, hot_songs, all_hot_comments, output_path)

        print()
        print("=" * 60)
        print("  ✅ 数据采集全部完成！")
        print(f"  📁 输出文件: {output_path}")
        print("=" * 60)

    except KeyboardInterrupt:
        print("\n⚠️  用户中断采集")
    except Exception as e:
        print(f"\n❌ 采集过程出错: {e}")
        import traceback
        traceback.print_exc()
    finally:
        session.close()


# ================================================================
# 入口
# ================================================================

if __name__ == "__main__":
    main()
