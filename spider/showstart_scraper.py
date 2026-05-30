#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
秀动网 (showstart.com) 艺人演出信息采集脚本
===========================================
采集指定艺人在秀动网上的全部演出信息，包括在售演出和历史演出。

目标艺人: 陈一豪Clear (秀动艺人 ID: 14051395)
数据来源: https://www.showstart.com/artist/14051395

采集字段:
  - 演出全名 (title)
  - 演出地点 (siteName + cityName)
  - 演出票价 (price)
  - 票种是否售罄 (soldOut)
  - 演出时间 (showTime)
  - 参演艺人 (performers)
  - 在售/历史状态

输出:
  - showstart.xlsx (目录: ../spider-output/)
    Sheet 1 - 在售演出 : 未开始的演出
    Sheet 2 - 历史演出 : 已结束的演出
    Sheet 3 - 全部演出 : 完整列表

数据来源:
  数据嵌入在艺人页面 <script>window.__NUXT__ 中，通过 SSR 渲染返回。
  解析 JSON 比 HTML 解析更可靠，且包含 soldOut 等完整字段。

免责声明:
  - 本脚本仅供学习研究使用，请遵守秀动网用户协议及相关法律法规。
  - 请合理控制请求频率，避免对服务造成压力。

安装依赖:
   pip install requests openpyxl beautifulsoup4 lxml
"""

import requests
import json
import re
import time
import random
import os
import sys
from datetime import datetime

# 解决 Windows GBK 控制台输出 Unicode 问题
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except AttributeError:
    pass

# openpyxl 用于 Excel 输出
try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    print("❌ 需要 openpyxl 库，请执行: pip install openpyxl")
    exit(1)

# BeautifulSoup 用于解析 HTML（降级方案）
try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False
    print("⚠️  未检测到 beautifulsoup4，使用正则降级解析: pip install beautifulsoup4")


# ================================================================
# >>>  配置区域 - 修改这里来自定义采集行为  <<<
# ================================================================

# 秀动网艺人 ID（无需登录即可访问公开页面）
# 打开 https://www.showstart.com/artist/{ID} 即可查看
SHOWSTART_ARTIST_ID = 14051395

# 请求延时范围（秒）
REQUEST_DELAY_MIN = 0.5
REQUEST_DELAY_MAX = 1.5

# 请求超时（秒）
REQUEST_TIMEOUT = 15

# 输出文件名
OUTPUT_FILE = "showstart.xlsx"

# 输出目录（相对于脚本路径）
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "spider-output")


# ================================================================
# 工具函数
# ================================================================

def random_ua() -> str:
    """生成随机的 User-Agent"""
    ua_list = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:127.0) Gecko/20100101 Firefox/127.0",
    ]
    return random.choice(ua_list)


def delay_request():
    """随机延时，避免触发反爬机制"""
    delay = random.uniform(REQUEST_DELAY_MIN, REQUEST_DELAY_MAX)
    time.sleep(delay)


def fetch_page(url: str) -> str:
    """获取页面 HTML"""
    headers = {
        "User-Agent": random_ua(),
        "Referer": "https://www.showstart.com/",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }
    try:
        resp = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        resp.encoding = "utf-8"
        return resp.text
    except requests.exceptions.RequestException as e:
        print(f"❌ 页面请求失败 [{url}]: {e}")
        return ""


def fetch_event_detail(event_id: int) -> dict:
    """
    获取单个演出的详细票种信息（票价档位、票种名称、售罄状态）。
    从演出详情页 HTML 提取。

    注意:
      - 详情页 NUXT 中逐票种有 status 字段（0=在售, 1=售罄/停售）
      - 艺人主页 activities[i].soldOut 标记的是活动级整体售罄（可能比逐票种 status 更粗粒度）
      - endTime 为票种停售截止时间

    返回:
        {
            "ticket_types": [
                {"name": "早鸟票", "price": "180", "status": 0, "endTime": "2026/06/01 00:00"},
                {"name": "全价票", "price": "220", "status": 1, "endTime": "2026/05/28 00:00"},
                ...
            ],
        }
    """
    url = f"https://www.showstart.com/event/{event_id}"
    html = fetch_page(url)
    if not html:
        return {}

    detail = {"ticket_types": []}

    try:
        nuxt_data = parse_nuxt_json(html)
        if not nuxt_data:
            return detail

        # 演出详情页结构: __NUXT__ → data[0].detail.tickets
        page_data = nuxt_data.get("data", [{}])[0] if nuxt_data.get("data") else {}
        event_obj = page_data.get("detail", {}) or page_data

        tickets = event_obj.get("tickets", [])
        if not tickets or not isinstance(tickets, list):
            return detail

        for t in tickets:
            # status: 0=在售, 1=售罄/停售（详情页 NUXT 中有此字段）
            # endTime: 票种停售截止时间
            ticket_status = t.get("status", 0)
            # 兼容 int/str 类型的 status
            if isinstance(ticket_status, str):
                ticket_status = 1 if ticket_status.lower() in ("1", "true", "yes") else 0
            ticket = {
                "name": t.get("ticketName", t.get("name", "")),
                "price": str(t.get("sellPriceStr", t.get("originalPriceStr", t.get("price", "")))),
                "status": ticket_status,
                "endTime": t.get("endTime", ""),
            }
            detail["ticket_types"].append(ticket)

    except Exception as e:
        print(f"  ⚠️  解析演出详情 JSON 失败 (event={event_id}): {e}")

    return detail


# ================================================================
# 核心采集函数
# ================================================================

def _parse_iife_args(args_str: str) -> list:
    """
    解析 IIFE 调用参数列表为 Python 值列表。
    处理字符串、数字、null、布尔值、嵌套对象/数组。

    输入: '1,0,"陈一豪Clear","长沙",2,"¥158起",null,...'
    输出: [1, 0, "陈一豪Clear", "长沙", 2, "¥158起", None, ...]
    """
    if not args_str:
        return []
    args_str = args_str.strip()
    if args_str.startswith("(") and args_str.endswith(")"):
        args_str = args_str[1:-1]

    args = []
    i = 0
    depth_paren = 0
    depth_brace = 0
    depth_bracket = 0
    in_string = False
    string_char = None
    current = []

    while i < len(args_str):
        ch = args_str[i]

        if in_string:
            if ch == "\\":
                current.append(ch)
                if i + 1 < len(args_str):
                    i += 1
                    current.append(args_str[i])
            elif ch == string_char:
                in_string = False
                current.append(ch)
            else:
                current.append(ch)
        elif ch in ("'", '"'):
            in_string = True
            string_char = ch
            current.append(ch)
        elif ch == "(":
            depth_paren += 1
            current.append(ch)
        elif ch == ")":
            depth_paren -= 1
            current.append(ch)
        elif ch == "{":
            depth_brace += 1
            current.append(ch)
        elif ch == "}":
            depth_brace -= 1
            current.append(ch)
        elif ch == "[":
            depth_bracket += 1
            current.append(ch)
        elif ch == "]":
            depth_bracket -= 1
            current.append(ch)
        elif ch == "," and depth_paren == 0 and depth_brace == 0 and depth_bracket == 0:
            # 完成一个参数
            raw = "".join(current).strip()
            args.append(_parse_iife_value(raw))
            current = []
        else:
            current.append(ch)

        i += 1

    # 最后一个参数
    if current:
        raw = "".join(current).strip()
        if raw:
            args.append(_parse_iife_value(raw))

    return args


def _parse_iife_value(raw: str):
    """解析单个 IIFE 参数值为 Python 值"""
    raw = raw.strip()
    if not raw:
        return None
    if raw == "null" or raw == "undefined":
        return None
    if raw == "true":
        return True
    if raw == "false":
        return False
    # 字符串
    if (raw.startswith('"') and raw.endswith('"')) or \
       (raw.startswith("'") and raw.endswith("'")):
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return raw[1:-1]
    # 数字
    try:
        return int(raw)
    except ValueError:
        try:
            return float(raw)
        except ValueError:
            pass
    # 可能是数组或对象
    if raw.startswith("[") or raw.startswith("{"):
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            pass
    return raw


def _js_obj_to_json(js_str: str) -> str:
    """
    将 JavaScript 对象字面量转换为 JSON 字符串。

    处理:
      - 未引用的键 (name → "name")
      - 单引号字符串 → 双引号
      - undefined → null
      - 末尾逗号
      - 变量引用占位符 (单字母 a-z)
    """
    # 先标准化引号
    result = []
    i = 0
    in_string = False
    string_char = None

    while i < len(js_str):
        ch = js_str[i]

        if in_string:
            if ch == "\\":
                result.append(ch)
                if i + 1 < len(js_str):
                    i += 1
                    result.append(js_str[i])
            elif ch == string_char:
                in_string = False
                # 如果使用的是单引号，改为双引号
                if string_char == "'":
                    result.append('"')
                else:
                    result.append(ch)
            else:
                result.append(ch)
        else:
            if ch == "'":
                in_string = True
                string_char = "'"
                result.append('"')  # 立即转双引号
            elif ch == '"':
                in_string = True
                string_char = '"'
                result.append(ch)
            elif ch == "/" and i + 1 < len(js_str) and js_str[i + 1] == "/":
                # 跳过单行注释
                while i < len(js_str) and js_str[i] != "\n":
                    i += 1
                continue
            else:
                result.append(ch)
        i += 1

    cleaned = "".join(result)

    # 引用未引用的键 (key: 前是字母/数字/下划线)
    # 模式: 冒号前有 unquoted 标识符
    cleaned = re.sub(
        r'([{,]\s*)([a-zA-Z_$][a-zA-Z0-9_$]*)\s*:',
        r'\1"\2":',
        cleaned,
    )

    # undefined → null
    cleaned = re.sub(r'\bundefined\b', 'null', cleaned)

    # 移除末尾逗号 (在 } 或 ] 前)
    cleaned = re.sub(r',\s*([}\]])', r'\1', cleaned)

    return cleaned


def decompress_nuxt_iife(html: str) -> str:
    """
    解压缩 Nuxt.js IIFE 压缩格式并返回 JSON 字符串。

    格式: window.__NUXT__=(function(PARAMS){return {...OBJECT...}})(...ARGS...);

    算法:
      1. 提取参数列表 (a,b,c,...)
      2. 提取调用参数值 (val1,val2,...)
      3. 提取 return 对象字符串
      4. 将参数引用替换为实际值
      5. 转换为标准 JSON
    """
    # 定位 start
    marker = "window.__NUXT__="
    pos = html.find(marker)
    if pos == -1:
        return ""

    after = html[pos + len(marker):].strip()

    # 必须是 IIFE 格式
    if not after.startswith("(function"):
        # 可能是标准 JSON 格式
        if after.startswith("{"):
            depth = 0
            for i, ch in enumerate(after):
                if ch == "{": depth += 1
                elif ch == "}": depth -= 1
                if depth == 0:
                    return _js_obj_to_json(after[:i + 1])
        return ""

    # 提取函数参数 (a,b,c,...)
    func_match = re.match(r'\(function\s*\(([^)]*)\)\s*\{', after)
    if not func_match:
        return ""
    params_str = func_match.group(1)
    params = [p.strip() for p in params_str.split(",") if p.strip()]

    # 定位 return 对象
    return_pos = after.find("return ", func_match.end())
    if return_pos == -1:
        return ""

    obj_start = after.find("{", return_pos)
    if obj_start == -1:
        return ""

    # 用括号计数法提取 return 对象
    depth = 0
    obj_end = -1
    for i in range(obj_start, len(after)):
        ch = after[i]
        if ch == "{": depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                obj_end = i + 1
                break

    if obj_end == -1:
        return ""

    return_obj_str = after[obj_start:obj_end]

    # 提取调用参数值 — 在 } 后可能有 ) 和更多 }
    rest = after[obj_end:].strip()
    while rest and rest[0] in ")} ":
        rest = rest[1:].strip()

    if not rest.startswith("("):
        return ""

    # 用括号计数法提取参数列表
    depth = 0
    args_end = -1
    for i in range(len(rest)):
        ch = rest[i]
        if ch == "(":
            depth += 1
            if depth == 1 and i == 0:
                continue  # 跳过最外层 (
        elif ch == ")":
            depth -= 1
            if depth == 0:
                args_end = i
                break

    if args_end == -1:
        return ""

    args_str = rest[1:args_end]  # 去掉 ( 和 )
    args = _parse_iife_args(args_str)

    # 构建替换映射 (从最长到最短，避免部分替换)
    param_map = list(zip(params, args))
    param_map.sort(key=lambda x: -len(x[0]))

    # 在 return 对象中替换参数引用为实际值
    # 只在非字符串上下文中替换 (不在引号内)
    result = []
    i = 0
    in_str = False
    str_char = None

    while i < len(return_obj_str):
        ch = return_obj_str[i]

        if in_str:
            if ch == "\\":
                result.append(ch)
                if i + 1 < len(return_obj_str):
                    i += 1
                    result.append(return_obj_str[i])
            elif ch == str_char:
                in_str = False
                result.append(ch)
            else:
                result.append(ch)
        else:
            if ch in ("'", '"'):
                in_str = True
                str_char = ch
                result.append(ch)
            else:
                # 检查是否匹配某个参数名 (需要是独立标识符)
                matched = False
                for param, value in param_map:
                    # 检查当前位置是否匹配参数名
                    if return_obj_str[i:i + len(param)] == param:
                        # 确保是独立单词 (前后是分隔符)
                        before_ok = (i == 0 or return_obj_str[i - 1] in " ,{}=:([")
                        after_ok = (i + len(param) >= len(return_obj_str) or
                                    return_obj_str[i + len(param)] in " ,}]=:)]);")
                        if before_ok and after_ok:
                            result.append(json.dumps(value, ensure_ascii=False))
                            i += len(param) - 1  # loop does i+=1, total = len(param)
                            matched = True
                            break

                if not matched:
                    result.append(ch)

        i += 1

    substituted = "".join(result)

    # 转换为 JSON
    return _js_obj_to_json(substituted)


def parse_nuxt_json(html: str) -> dict:
    """
    从页面 HTML 中提取并解析 window.__NUXT__ JSON 数据。

    支持:
      - IIFE 压缩格式 (function(...){return {...}})(args...) ← 秀动网使用此格式
      - 标准 JSON 赋值格式

    返回解析后的字典，如未找到返回空字典。
    """
    json_str = decompress_nuxt_iife(html)
    if not json_str:
        print("❌ 未找到 __NUXT__ 数据（页面可能不是 Nuxt.js 渲染）")
        return {}

    try:
        data = json.loads(json_str)
        return data
    except json.JSONDecodeError as e:
        print(f"❌ __NUXT__ JSON 解析失败: {e}")
        print(f"   原始数据前 500 字符: {json_str[:500]}")
        return {}


def extract_artist_info(nuxt_data: dict) -> dict:
    """
    从 __NUXT__ 数据中提取艺人基本信息。
    """
    # 数据结构: data[0].data.{name, avatar, cityName, styles, content}
    page_data = nuxt_data.get("data", [{}])[0] if nuxt_data.get("data") else {}
    inner = page_data.get("data", {}) or page_data

    return {
        "name": inner.get("name", ""),
        "avatar": inner.get("avatar", ""),
        "city": inner.get("cityName", ""),
        "styles": inner.get("styles", ""),
        "bio": inner.get("content", ""),
    }


def extract_activities(nuxt_data: dict) -> list:
    """
    从 __NUXT__ 数据中提取所有演出活动列表。

    返回 list[dict]，每个 dict 包含:
        - id: 活动 ID
        - title: 演出全名
        - performers: 参演艺人
        - price: 票价
        - showTime: 演出时间 (字符串)
        - siteName: 场地名
        - cityName: 城市
        - soldOut: 是否售罄 (0/1)
        - isExclusive: 是否专属
    """
    page_data = nuxt_data.get("data", [{}])[0] if nuxt_data.get("data") else {}
    inner = page_data.get("data", {}) or page_data
    activities = inner.get("activities", [])

    if not activities:
        print("⚠️  __NUXT__ 中未找到 activities 数据")
        return []

    return activities


def classify_events(activities: list) -> tuple:
    """
    按演出时间将活动分为在售演出和历史演出。

    返回:
        (active_events, past_events, now)
    """
    now = datetime.now()
    active = []
    past = []

    for ev in activities:
        # 解析 showTime
        show_time_str = ev.get("showTime", "")
        try:
            # 格式: "2026/05/29 19:30"
            show_time = datetime.strptime(show_time_str.strip(), "%Y/%m/%d %H:%M")
            ev["_parsed_time"] = show_time
        except (ValueError, AttributeError):
            ev["_parsed_time"] = None
            # 无法解析的放到历史列表
            past.append(ev)
            continue

        if show_time >= now:
            active.append(ev)
        else:
            past.append(ev)

    return active, past, now


def enrich_events_with_detail(events: list) -> list:
    """
    为所有演出补充详细票种信息（逐个请求详情页）。

    注意: 秀动网详情页的 NUXT 数据中，逐票种有 status 字段：
          - status=0: 在售（未售罄）
          - status=1: 售罄/停售
          此外还有 endTime 字段记录各票种的停售截止时间。
          目前 status 的粒度有待验证（可能只区分"在售/售罄"两档）。
          活动级 soldOut（来自艺人页面）作为整体售罄的参考标记。
    """
    total = len(events)
    for idx, ev in enumerate(events):
        delay_request()
        print(f"  🎫 获取票种详情 [{idx + 1}/{total}]: {ev.get('title', '')[:35]}...")
        detail = fetch_event_detail(ev.get("id"))
        ev["_ticket_detail"] = detail

    return events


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


def _format_event_row(ev: dict, idx: int, with_ticket_detail: bool = False) -> list:
    """将一条演出数据格式化为 Excel 行"""
    # 判断是否售罄（来自艺人页面 activities[i].soldOut）
    sold_out = ev.get("soldOut", 0)
    sold_out_text = "是" if sold_out else "否"

    # 如果有详细票种信息，合并显示（如 "早鸟票 ¥180 ✓\n全价票 ¥220 ✗售罄"）
    ticket_detail_str = ""
    if with_ticket_detail and ev.get("_ticket_detail"):
        td = ev["_ticket_detail"]
        ticket_types = td.get("ticket_types", [])
        if ticket_types:
            parts = []
            for t in ticket_types:
                price = t.get("price", "")
                name = t.get("name", "")
                status = t.get("status", 0)
                status_mark = " ✗售罄" if status else " ✓"
                parts.append(f"{name} ¥{price}{status_mark}")
            ticket_detail_str = "\n".join(parts)

    row_data = [
        idx + 1,                              # 序号
        ev.get("title", ""),                   # 演出全名
        ev.get("siteName", ""),                # 场地
        ev.get("cityName", ""),                # 城市
        ev.get("price", ""),                   # 票价（艺人页面的起售价）
        sold_out_text,                         # 是否售罄（来自艺人页面）
        ev.get("showTime", ""),                # 演出时间
        ev.get("performers", ""),              # 参演艺人
        ticket_detail_str,                     # 票种详情（各档位票价明细）
        ev.get("id", ""),                      # 活动 ID
    ]
    return row_data


def save_to_excel(
    active_events: list,
    past_events: list,
    all_events: list,
    artist_info: dict,
    now: datetime,
    filename: str,
):
    """
    将演出数据保存到 Excel 文件。
    分为三个 Sheet: 在售演出、历史演出、全部演出。
    """
    print(f"\n📝 正在写入 Excel 文件: {filename}")
    wb = Workbook()

    # ========== 公共列定义 ==========
    headers = [
        "序号", "演出全名", "场地", "城市", "票价",
        "是否售罄", "演出时间", "参演艺人", "票种详情", "活动ID",
    ]
    has_ticket_detail = any(ev.get("_ticket_detail") for ev in all_events)

    # ========== Sheet 1: 在售演出 ==========
    ws1 = wb.active
    ws1.title = "在售演出"
    ws1.sheet_properties.tabColor = "70AD47"

    ws1.cell(row=1, column=1, value=f"🎵 在售演出 — {artist_info.get('name', '')}")
    ws1.cell(row=1, column=1).font = Font(
        name="微软雅黑", size=14, bold=True, color="70AD47"
    )
    ws1.merge_cells(f"A1:{get_column_letter(len(headers))}1")

    for col, h in enumerate(headers, 1):
        ws1.cell(row=2, column=col, value=h)
    _style_header(ws1, 2, len(headers))

    light_fill = PatternFill(
        start_color="E2EFDA", end_color="E2EFDA", fill_type="solid"
    )
    for idx, ev in enumerate(active_events):
        row_num = idx + 3
        row_data = _format_event_row(ev, idx, has_ticket_detail)
        for col, val in enumerate(row_data, 1):
            cell = ws1.cell(row=row_num, column=col, value=val)
            cell.border = Border(
                left=Side(style="thin"), right=Side(style="thin"),
                top=Side(style="thin"), bottom=Side(style="thin"),
            )
            if idx % 2 == 1:
                cell.fill = light_fill

    _auto_width(ws1, len(headers), len(active_events) + 2)

    # ========== Sheet 2: 历史演出 ==========
    ws2 = wb.create_sheet("历史演出")
    ws2.sheet_properties.tabColor = "C0C0C0"

    ws2.cell(row=1, column=1, value=f"📜 历史演出 — {artist_info.get('name', '')}")
    ws2.cell(row=1, column=1).font = Font(
        name="微软雅黑", size=14, bold=True, color="808080"
    )
    ws2.merge_cells(f"A1:{get_column_letter(len(headers))}1")

    for col, h in enumerate(headers, 1):
        ws2.cell(row=2, column=col, value=h)
    _style_header(ws2, 2, len(headers))

    light_fill2 = PatternFill(
        start_color="F2F2F2", end_color="F2F2F2", fill_type="solid"
    )
    for idx, ev in enumerate(past_events):
        row_num = idx + 3
        row_data = _format_event_row(ev, idx, has_ticket_detail)
        for col, val in enumerate(row_data, 1):
            cell = ws2.cell(row=row_num, column=col, value=val)
            cell.border = Border(
                left=Side(style="thin"), right=Side(style="thin"),
                top=Side(style="thin"), bottom=Side(style="thin"),
            )
            if idx % 2 == 1:
                cell.fill = light_fill2

    _auto_width(ws2, len(headers), len(past_events) + 2)

    # ========== Sheet 3: 全部演出 ==========
    ws3 = wb.create_sheet("全部演出")
    ws3.sheet_properties.tabColor = "4472C4"

    all_headers = ["状态"] + headers
    ws3.cell(row=1, column=1, value=f"📋 全部演出 — {artist_info.get('name', '')}")
    ws3.cell(row=1, column=1).font = Font(
        name="微软雅黑", size=14, bold=True, color="4472C4"
    )
    ws3.merge_cells(f"A1:{get_column_letter(len(all_headers))}1")

    for col, h in enumerate(all_headers, 1):
        ws3.cell(row=2, column=col, value=h)
    _style_header(ws3, 2, len(all_headers))

    light_fill3a = PatternFill(
        start_color="E2EFDA", end_color="E2EFDA", fill_type="solid"
    )
    light_fill3b = PatternFill(
        start_color="F2F2F2", end_color="F2F2F2", fill_type="solid"
    )

    for idx, ev in enumerate(all_events):
        row_num = idx + 3
        status = "✅ 在售" if ev.get("_parsed_time") and ev["_parsed_time"] >= now else "📅 历史"
        row_data = [status] + _format_event_row(ev, idx, has_ticket_detail)
        for col, val in enumerate(row_data, 1):
            cell = ws3.cell(row=row_num, column=col, value=val)
            cell.border = Border(
                left=Side(style="thin"), right=Side(style="thin"),
                top=Side(style="thin"), bottom=Side(style="thin"),
            )
            if ev.get("_parsed_time") and ev["_parsed_time"] >= now:
                if idx % 2 == 1:
                    cell.fill = light_fill3a
            else:
                cell.fill = light_fill3b

    _auto_width(ws3, len(all_headers), len(all_events) + 2)

    # ========== Sheet 4: 艺人信息 ==========
    ws4 = wb.create_sheet("艺人信息")
    ws4.sheet_properties.tabColor = "FFC000"

    info_items = [
        ("艺人名", artist_info.get("name", "")),
        ("地区", artist_info.get("city", "")),
        ("风格", artist_info.get("styles", "")),
        ("简介", artist_info.get("bio", "")),
        ("在售演出数", str(len(active_events))),
        ("历史演出数", str(len(past_events))),
        ("总计演出数", str(len(all_events))),
        ("数据来源", "showstart.com 艺人页面 __NUXT__"),
        ("采集时间", now.strftime("%Y-%m-%d %H:%M:%S")),
    ]

    ws4.cell(row=1, column=1, value="艺人信息")
    ws4.cell(row=1, column=1).font = Font(
        name="微软雅黑", size=14, bold=True, color="FFC000"
    )
    ws4.merge_cells("A1:B1")

    for col, h in enumerate(["字段", "值"], 1):
        ws4.cell(row=2, column=col, value=h)
    _style_header(ws4, 2, 2)

    for idx, (field, val) in enumerate(info_items):
        row_num = idx + 3
        ws4.cell(row=row_num, column=1, value=field)
        ws4.cell(row=row_num, column=2, value=val)

    ws4.column_dimensions["A"].width = 15
    ws4.column_dimensions["B"].width = 60

    # 保存
    for attempt in range(3):
        try:
            # 确保输出目录存在
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            wb.save(filename)
            print(f"✅ 数据已保存到: {os.path.abspath(filename)}")
            return
        except PermissionError:
            if attempt < 2:
                base, ext = os.path.splitext(filename)
                filename = f"{base}_{now.strftime('%H%M%S')}{ext}"
                print(f"  ⚠️  原文件被占用，尝试保存为: {filename}")
            else:
                print(f"❌ 无法保存文件: {filename}")
                raise


# ================================================================
# 主函数
# ================================================================

def main():
    """主流程"""
    print("=" * 60)
    print("  秀动网 (showstart.com) 演出信息采集工具")
    print("=" * 60)
    print(f"  艺人 ID: {SHOWSTART_ARTIST_ID}")
    print(f"  采集时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  输出目录: {OUTPUT_DIR}")
    print("=" * 60)

    # ---- Step 1: 获取页面 HTML ----
    url = f"https://www.showstart.com/artist/{SHOWSTART_ARTIST_ID}"
    print(f"\n🔍 正在获取艺人页面: {url}")
    html = fetch_page(url)
    if not html:
        print("❌ 无法获取页面，终止采集")
        return

    # ---- Step 2: 解析 __NUXT__ JSON ----
    print("📦 正在解析 __NUXT__ 数据...")
    nuxt_data = parse_nuxt_json(html)
    if not nuxt_data:
        print("❌ 无法解析 __NUXT__ 数据，终止采集")
        return

    # ---- Step 3: 提取艺人信息 ----
    artist_info = extract_artist_info(nuxt_data)
    print(f"✅ 艺人: {artist_info.get('name', '')} ({artist_info.get('city', '')} · {artist_info.get('styles', '')})")

    # ---- Step 4: 提取演出活动 ----
    print("📋 正在提取演出活动列表...")
    activities = extract_activities(nuxt_data)
    print(f"✅ 共找到 {len(activities)} 场演出")
    if not activities:
        print("❌ 未找到演出数据，终止采集")
        return

    # ---- Step 5: 分类 ----
    print("🏷️  正在按时间分类...")
    active_events, past_events, now = classify_events(activities)
    all_events = sorted(activities, key=lambda x: x.get("_parsed_time") or datetime.min, reverse=True)
    print(f"  ✅ 在售演出: {len(active_events)} 场")
    print(f"  📅 历史演出: {len(past_events)} 场")

    # ---- Step 6: 补充详细票种信息（全部演出） ----
    total_events = active_events + past_events
    print(f"\n🎫 正在获取全部 {len(total_events)} 场演出的票种信息（每场需请求详情页）...")
    total_events = enrich_events_with_detail(total_events)

    # 重新拆回（因为 enrich 修改了列表中的 dict 对象）
    active_events = [ev for ev in total_events if ev.get("_parsed_time") and ev["_parsed_time"] >= now]
    past_events = [ev for ev in total_events if ev not in active_events]
    all_events = sorted(total_events, key=lambda x: x.get("_parsed_time") or datetime.min, reverse=True)

    # ---- Step 7: 输出 Excel ----
    output_path = os.path.join(OUTPUT_DIR, OUTPUT_FILE)
    save_to_excel(active_events, past_events, all_events, artist_info, now, output_path)

    print()
    print("=" * 60)
    print("  ✅ 采集完成！")
    print(f"  📊 在售: {len(active_events)} 场  |  历史: {len(past_events)} 场  |  总计: {len(activities)} 场")
    print(f"  📁 输出: {output_path}")
    print("=" * 60)


# ================================================================
# 入口
# ================================================================

if __name__ == "__main__":
    main()
