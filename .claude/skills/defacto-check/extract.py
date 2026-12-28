#!/usr/bin/env python3
"""標準入力の文書から、キーワードを含む項目を 1 行に 1 件ずつ出力する。

使い方: curl ... | python3 extract.py <キーワード>...

HTML と、テキスト (TOML、Kotlin など) を読む。
HTML では、本文の段落、箇条書き、表の行を項目とする。項目の上にある見出しと、
表の列名も照合の対象にし、出力に含める。
"""

import sys
from html.parser import HTMLParser

HEADINGS = ("h2", "h3", "h4")
BLOCKS = ("h1", "p", "li", "pre", "div", "aside", "ul", "ol", "dt", "dd", "table", "tr")
IGNORED = ("script", "style", "select", "button")


def is_article(tag, attrs):
    attrs = dict(attrs)
    return (
        "devsite-article-body" in (attrs.get("class") or "").split()
        or tag == "article"
        or attrs.get("role") == "main" and tag == "div"
    )


class ArticleParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.items = []
        self.article_tag = None
        self.depth = 0
        self.ignored = 0
        self.headings = {}
        self.columns = []
        self.cells = None
        self.text = ""

    def take_text(self):
        text = " ".join(self.text.split())
        self.text = ""
        return text

    def add_item(self, text):
        if text:
            self.items.append(" / ".join([*self.headings.values(), text]))

    def handle_starttag(self, tag, attrs):
        if self.article_tag is None:
            if is_article(tag, attrs):
                self.article_tag, self.depth = tag, 1
            return
        if tag == self.article_tag:
            self.depth += 1
        if tag in IGNORED:
            self.ignored += 1
        elif self.cells is None and tag in (*HEADINGS, *BLOCKS):
            self.add_item(self.take_text())
        elif tag == "br":
            self.text += " "
        if tag == "table":
            self.columns = []
        elif tag == "tr":
            # 閉じタグのない行がある
            self.add_row()
            self.cells = []

    def handle_endtag(self, tag):
        if self.article_tag is None:
            return
        if tag in IGNORED:
            self.ignored = max(0, self.ignored - 1)
        elif tag in ("td", "th") and self.cells is not None:
            self.cells.append((tag, self.take_text()))
        elif tag in ("tr", "table"):
            self.add_row()
        elif tag in HEADINGS:
            level = HEADINGS.index(tag)
            self.headings = {k: v for k, v in self.headings.items() if k < level}
            self.headings[level] = self.take_text()
        elif self.cells is None and tag in BLOCKS:
            self.add_item(self.take_text())
        elif self.cells is not None and tag in BLOCKS:
            self.text += " "
        if tag == self.article_tag:
            self.depth -= 1
            if self.depth == 0:
                self.article_tag = None

    def handle_data(self, data):
        if self.article_tag is not None and not self.ignored:
            self.text += data

    def add_row(self):
        cells, self.cells = self.cells, None
        if cells is None:
            return
        texts = [text for _, text in cells]
        if cells and all(tag == "th" for tag, _ in cells):
            self.columns = texts
            return
        columns = self.columns if len(self.columns) == len(texts) else [""] * len(texts)
        self.add_item(" | ".join(f"{c}: {t}" if c else t for c, t in zip(columns, texts)))


def main():
    source = sys.stdin.read().strip()
    keywords = [keyword.lower() for keyword in sys.argv[1:]]
    if "<html" in source[:3000].lower():
        parser = ArticleParser()
        parser.feed(source)
        items = parser.items
    else:
        items = [" ".join(line.split()) for line in source.splitlines()]

    matches = [item for item in items if any(keyword in item.lower() for keyword in keywords)]
    if not matches:
        sys.exit("一致する項目が 1 件もない。取得に失敗したか、ページの形式が変わっている")
    print(*matches, sep="\n")


main()
