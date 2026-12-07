"""Validation and HTML for the years module. Source records never enter dist/."""
import json
import re
import unicodedata
from datetime import date
from html import escape
from urllib.parse import urlsplit

YEARS = range(2021, 2027)
FIELDS = {"id", "year", "start", "end", "title", "description", "note", "articles", "visible"}


def parse_date(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}(-[0-9]{2})?", value):
        raise ValueError("日付は YYYY-MM または YYYY-MM-DD で入力してください。")
    try:
        return date.fromisoformat(value if len(value) == 10 else value + "-01")
    except ValueError as exc:
        raise ValueError("実在する年月日を入力してください。") from exc


def distinct_json(raw):
    def object_from_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"JSON内に同じ項目名が複数あります（{key}）。")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=object_from_pairs)


def validate_events(records):
    if not isinstance(records, list):
        raise ValueError("行事データはJSONの配列で指定してください。")
    ids, entries = set(), set()
    for index, record in enumerate(records, 1):
        try:
            if not isinstance(record, dict) or set(record) - FIELDS:
                raise ValueError("未対応の項目があります。テンプレートをご確認ください。")
            if (type(record.get("year")) is not int or record["year"] not in YEARS
                    or type(record.get("visible")) is not bool):
                raise ValueError("年度（2021〜2026）と表示・非表示を指定してください。")
            for key in FIELDS - {"year", "visible", "articles"}:
                if not isinstance(record.get(key, ""), str):
                    raise ValueError(f"{key} には文字列を指定してください。")
            ident = record.get("id", "")
            if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,79}", ident):
                raise ValueError("IDには半角小文字・数字・ハイフン・下線を使用してください。")
            title = " ".join(unicodedata.normalize("NFKC", record.get("title", "")).split()).casefold()
            if not title:
                raise ValueError("行事名を入力してください。")
            year = record["year"]
            start, end = (record.get(key, "") for key in ("start", "end"))
            if end and not start:
                raise ValueError("終了日を指定する場合は開始日も入力してください。")
            for value in (start, end):
                if value:
                    day = parse_date(value)
                    if not date(year,4,1) <= day < date(year+1,4,1):
                        raise ValueError("実施日を指定年度の4月〜翌年3月に収めてください。")
            if end and start[:min(len(start),len(end))] > end[:min(len(start),len(end))]:
                raise ValueError("終了日は開始日以降にしてください。")
            key = (year, start, title)
            if ident in ids or key in entries:
                raise ValueError("ID、または同じ年度・開始日・行事名が重複しています。")
            ids.add(ident)
            entries.add(key)
            articles = record.get("articles", [])
            if not isinstance(articles,list):
                raise ValueError("関連記事は配列で記入してください。")
            links = set()
            for article in articles:
                if (not isinstance(article,dict) or set(article)-{"url","label","published"}
                        or any(not isinstance(v,str) for v in article.values())):
                    raise ValueError("関連記事の項目を確認してください。")
                url = article.get("url","")
                parts = urlsplit(url)
                if (parts.scheme != "https" or not parts.hostname or parts.username or parts.password
                        or re.search(r"[\s\\]",url) or url in links):
                    raise ValueError("関連記事には重複のない HTTPS URLを指定してください。")
                links.add(url)
                if article.get("published"):
                    parse_date(article["published"])
        except ValueError as exc:
            raise ValueError(f"行事データ {index} 件目　{exc}") from exc


def public_events(records):
    return [record for record in records if record["visible"]]


def date_markup(value):
    year, month, *day = map(int,value.split("-"))
    text = f"{year}年{month}月" + (f"{day[0]}日" if day else "")
    return f'<time datetime="{value}">{text}</time>'


def event_markup(event):
    start, end = (event.get(key) for key in ("start","end"))
    when = date_markup(start) if start else "実施日不明"
    if end:
        when += "〜" + date_markup(end)
    paragraphs = ""
    for key,label in (("description",""),("note","注記　")):
        if text := event.get(key):
            paragraphs += f'<p class="{key}">{label}{escape(text)}</p>'
    links = []
    for article in event.get("articles",[]):
        published = ' <small>記事掲載日　'+date_markup(article["published"])+'</small>' if article.get("published") else ""
        links.append(f'<li><a href="{escape(article["url"])}">{escape(article.get("label") or "学校公式HPの関連記事")}</a>{published}</li>')
    articles = '<ul class="articles">'+"".join(links)+"</ul>" if links else ""
    return (f'<li id="event-{event["id"]}"><p class="event-date">{when}</p>'
            f'<h3>{escape(event["title"])}</h3>{paragraphs}{articles}</li>')


def timeline_markup(records):
    menu = "".join(f'<a href="#fy-{year}">{year}<span>年度</span></a>' for year in YEARS)
    sections = []
    sorted_events = sorted(public_events(records), key=lambda row:(not row.get("start"), row.get("start",""), row["id"]))
    for year in YEARS:
        events = [event_markup(row) for row in sorted_events if row["year"] == year]
        body = '<ol class="events">'+"".join(events)+"</ol>" if events else '<p class="no-events">掲載されている行事はありません。</p>'
        sections.append(f'<section class="fiscal-year" id="fy-{year}"><header><h2>{year}<span>年度</span></h2>'
                        f'<p>{year-2020}年生 <span>／</span> 4月〜翌年3月</p></header>{body}</section>')
    return f'<nav class="fiscal-nav" aria-label="年度を選ぶ">{menu}</nav>'+ "".join(sections)
