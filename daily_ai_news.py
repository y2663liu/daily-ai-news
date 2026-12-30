"""Prepare the daily AI industry digest from Google News RSS."""

import datetime as dt
import os

from news_utils import (
    Article, ReportError, collect, google_news_url, index_report, integer, log,
    options, report_title, run_job, save_report, should_upload, windows,
)
from report_writer import request_report

DEFAULT_QUERIES = [
    'AI company OR "artificial intelligence" company',
    'OpenAI OR Anthropic OR Google AI OR Microsoft AI OR Meta AI',
    'AI product launch OR AI model release OR AI model',
    'AI cloud infrastructure OR AI chip OR NVIDIA AI OR data center AI',
    'AI regulation OR AI lawsuit OR AI safety company',
    'AI funding OR AI acquisition OR AI startup',
    'AI agent enterprise OR AI copilot enterprise',
    'robotics AI OR physical AI OR humanoid AI',
]

SECTIONS = ["一句话总览", "今日核心新闻", "今日趋势信号", "值得继续追踪", "明日观察清单"]


def score(a: Article, now: dt.datetime) -> float:
    text = f"{a.title} {a.summary} {a.source}".lower()
    s = 0.0
    good = [
        "openai", "anthropic", "google", "microsoft", "meta", "amazon", "aws", "nvidia",
        "apple", "xai", "model", "launch", "release", "agent", "copilot", "enterprise",
        "cloud", "data center", "chip", "gpu", "inference", "robot", "humanoid",
        "regulation", "lawsuit", "safety", "security", "funding", "acquisition",
        "earnings", "revenue", "partnership", "defense", "pentagon", "government",
    ]
    bad = ["opinion", "how to", "tips", "what is", "explainer", "rumor", "could", "might"]
    for w in good:
        if w in text:
            s += 2
    for w in bad:
        if w in text:
            s -= 1.5
    src = (a.source or "").lower()
    reputable = ["reuters", "associated press", "ap news", "bloomberg", "financial times", "wall street journal", "wsj", "the information", "the verge", "techcrunch", "axios", "cnbc"]
    if any(r in src for r in reputable):
        s += 5
    age = a.age_hours(now)
    return s + max(0, 12 - age / 2)


def build_report(articles, title, hours):
    count = min(5, len(articles))
    instructions = f"""
从最近 {hours} 小时的候选新闻中，选择 {count} 条不同的 AI 商业、产品、公司或产业新闻。
优先考虑有实质进展的新闻，区分已经发生的事实与潜在影响。超过 24 小时的报道标注为补充。
严格使用以下 Markdown 二级标题和顺序，不添加其他章节。

## 一句话总览
用一句话概括今天最重要的变化。

## 今日核心新闻
每条新闻按以下模板，序号从 1 递增。N 替换为实际数字，来源编号采用 JSON 的 id。
### N. 中文标题
- 来源编号：N
- 事件摘要：
- 重要性评分：给出 1 到 10 分及理由
- 影响对象：
- 产业影响：
- 机会判断：
- 风险/不确定性：
- 关键词：

## 今日趋势信号
归纳有依据的趋势，并标出依据。
## 值得继续追踪
列出尚未确认的关键问题。
## 明日观察清单
列出可验证的后续动作。
"""
    return request_report(articles, title, instructions, SECTIONS, count, count)


def job():
    args = options("每日 AI 要闻")
    title = report_title("每日AI要闻")
    extra = [q.strip() for q in os.getenv("EXTRA_QUERIES", "").split(",") if q.strip()]
    urls = [google_news_url(q) for q in DEFAULT_QUERIES + extra]
    limit = integer("MAX_ARTICLES_TO_ANALYZE", 25, 100)
    articles, hours = collect(urls, *windows(), 8, limit, score)

    body = None
    if not args.preview and os.getenv("OPENAI_API_KEY", "").strip():
        try:
            body = build_report(articles, title, hours)
        except ReportError as exc:
            log.warning("%s 改为生成新闻索引。", exc)
    if not body:
        # A preview or a failed model call must not overwrite a full digest.
        title += "_预览" if args.preview else "_索引"
        body = index_report(title, articles[:5])
    save_report(title, body, upload=should_upload(args), folder="AI Daily News")


if __name__ == "__main__":
    raise SystemExit(run_job(job))
