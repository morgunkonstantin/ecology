#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Еженедельный дайджест «ЭкоСознания» для Telegram-канала или рассылки.

Берёт из feed.xml материалы, опубликованные за последние N дней,
а из CHANGES.md — обновления сайта за тот же срок (заголовки вида
«# Название (9 декабря 2026)» и первый пункт под каждым).
Печатает сообщение в формате Telegram HTML (теги <b>, <i>, <a>);
если за срок ничего не появилось, не печатает ничего.

    python3 build/make_digest.py                 # последние 7 дней
    python3 build/make_digest.py --days 14
    python3 build/make_digest.py --today 2026-12-09 --text   # простой текст

Отправку делает .github/workflows/digest.yml (раз в неделю, если
в настройках репозитория заданы секреты TELEGRAM_BOT_TOKEN и TELEGRAM_CHAT_ID).
"""
import argparse, os, re, sys
from datetime import date, datetime, timedelta
from email.utils import parsedate_to_datetime
from html import escape, unescape
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://morgunkonstantin.github.io/ecology-v2"
LIMIT = 3900  # у Telegram предел 4096 символов на сообщение
SKIP = re.compile(r"вёрстк|сборк|README|исправлен|перенос", re.I)  # служебные записи CHANGES
MONTHS = {m: i + 1 for i, m in enumerate(
    "января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split())}


def feed_items(since, until):
    root = ET.parse(os.path.join(ROOT, "feed.xml")).getroot()
    out = []
    for it in root.iter("item"):
        pd = it.findtext("pubDate")
        if not pd:
            continue
        d = parsedate_to_datetime(pd).date()
        if since < d <= until:
            out.append((d, it.findtext("title"), it.findtext("link"),
                        it.findtext("category") or "", it.findtext("description") or ""))
    out.sort(key=lambda x: x[0], reverse=True)
    return out


def md_plain(t):
    """Markdown из CHANGES.md → простой текст."""
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", t)
    t = re.sub(r"\s*`[^`]+`", "", t)            # имена файлов читателю не нужны
    t = re.sub(r"\s+—\s+(?=«)", " ", t)          # «страница — «…»» после удаления файла
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
    t = t.strip()
    return t[:-1] + "." if t.endswith(":") else t


def changes(since, until):
    text = open(os.path.join(ROOT, "CHANGES.md"), encoding="utf-8").read()
    out = []
    for block in re.split(r"\n(?=# )", "\n" + text):
        m = re.match(r"\s*# (.+?) \((\d{1,2}) ([а-я]+) (\d{4})\)", block)
        if not m or m.group(3) not in MONTHS:
            continue
        d = date(int(m.group(4)), MONTHS[m.group(3)], int(m.group(2)))
        if not (since < d <= until) or SKIP.search(m.group(1)):
            continue
        first = re.search(r"^- (.+)$", block, re.M)
        out.append((d, m.group(1), md_plain(first.group(1)) if first else ""))
    return out


def short(t, n):
    t = re.sub(r"\s+", " ", unescape(t)).strip()
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(",;:—–") + "…"


def build(days, today, html=True):
    since = today - timedelta(days=days)
    items, upd = feed_items(since, today), changes(since, today)
    # обновления, которые уже есть в ленте как материалы, не повторяем
    titles = {i[1] for i in items}
    upd = [u for u in upd if not any(t in u[1] or "«%s»" % t in u[2][:120] for t in titles)]
    if not items and not upd:
        return ""
    b = (lambda s: "<b>%s</b>" % escape(s)) if html else (lambda s: s)
    a = (lambda s, u: '<a href="%s">%s</a>' % (escape(u), escape(s))) if html else (lambda s, u: "%s — %s" % (s, u))
    e = escape if html else (lambda s: s)
    lines = [b("ЭкоСознание: что нового за неделю"), ""]
    if items:
        lines.append(b("Новые материалы"))
        for d, t, u, cat, desc in items:
            lines.append("• %s%s\n%s" % (a(t, u), e(" · " + cat) if cat else "", e(short(desc, 220))))
        lines.append("")
    if upd:
        lines.append(b("На сайте"))
        for d, t, first in upd:
            lines.append("• %s\n%s" % (e(t), e(short(first, 240))))
        lines.append("")
    lines.append(a("Все материалы", SITE + "/contents.html") + (" · " if html else "\n") + a("RSS", SITE + "/feed.xml"))
    msg = "\n".join(lines)
    while len(msg) > LIMIT and len(lines) > 4:  # укорачиваем с конца списков
        lines.pop(-3)
        msg = "\n".join(lines)
    return msg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--today", help="ГГГГ-ММ-ДД, по умолчанию сегодня")
    ap.add_argument("--text", action="store_true", help="простой текст вместо Telegram HTML")
    o = ap.parse_args()
    today = datetime.strptime(o.today, "%Y-%m-%d").date() if o.today else date.today()
    msg = build(o.days, today, html=not o.text)
    if msg:
        sys.stdout.write(msg + "\n")


if __name__ == "__main__":
    main()
