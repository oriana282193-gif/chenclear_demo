# 陈一豪Clear · 商业价值数据看板

基于网易云音乐和 Showstart 秀动数据，分析歌手陈一豪（陈一豪Clear）的商业价值与破圈路径。

## 项目结构

```
showstart_spider/
├── spider/            # 爬虫 — 网易云音乐 & Showstart 数据采集
│   ├── netease_scraper.py     # 网易云音乐爬虫
│   ├── showstart_scraper.py   # Showstart 秀动爬虫
│   └── requirements.txt
├── frontend/          # 前端 — 数据可视化看板
│   ├── chenyihoa_dashboard.html  # 🎯 单页数据看板（核心交付）
│   └── src/                   # React 原型（早期版本）
├── backend/           # 后端 — 预留
├── data/              # 采集的原始数据 + 设计文档
│   ├── netease_artist_data.xlsx
│   ├── showstart.xlsx
│   └── docs/                  # 设计文档 & AI prompt
└── .gitignore
```

## 快速开始

### 前端看板
直接双击打开 `frontend/chenyihoa_dashboard.html`，浏览器中即可查看全部 7 个分析模块。

需要 ECharts CDN 支持，请确保网络畅通。

### 爬虫
```bash
cd spider
pip install -r requirements.txt
python netease_scraper.py     # 采集网易云数据
python showstart_scraper.py   # 采集秀动数据
```

## 看板内容

| Part | 内容 | 说明 |
|------|------|------|
| Part 1 | 全景概览 | Hero KPI + 艺人雷达图 |
| Part 2 | 爆款路径追溯 | 时间线 + 评论爆发曲线 + 传播桑基图 |
| Part 3 | 平台热度分析 | 粉丝分布·热歌排行·五维雷达·散点矩阵 |
| Part 4 | 粉丝互动分析 | 中国地图叠加 + 关键词指纹 + 风格图谱 |
| Part 5 | 商业价值评估 | 巡演分布 + 票房预估 + 商业指标 |
| Part 6 | AI 挖掘洞察 | 歌词共鸣 + 破圈因子 + 潜力评估 |
| Part 7 | 同类型对比 | 陈一豪 vs 王齐铭 vs 马赫 |

## 数据来源

- 网易云音乐（歌手信息、热歌数据、热门评论）
- Showstart 秀动（演出信息、售票数据）
- 公开网络数据（对比艺人信息）
