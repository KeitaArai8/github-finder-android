#!/usr/bin/env python3
"""エミュレータの画面の要素を、文言で探して一覧・タップする。

使い方:
    ui.py <serial>          画面の文言を一覧にする
    ui.py <serial> <文言>   文言が完全に一致する要素の中央をタップする
"""

import re
import subprocess
import sys
import xml.etree.ElementTree as ET


def adb(serial, *args):
    return subprocess.run(
        ["adb", "-s", serial, *args], check=True, capture_output=True, text=True
    ).stdout


def main():
    serial, *target = sys.argv[1:]
    output = adb(serial, "exec-out", "uiautomator", "dump", "/dev/tty")
    if "</hierarchy>" not in output:
        sys.exit(f"画面を読み取れなかった: {output.strip()}")
    root = ET.fromstring(output[: output.rindex("</hierarchy>") + len("</hierarchy>")])

    elements = []
    for node in root.iter("node"):
        for label in dict.fromkeys((node.get("text"), node.get("content-desc"))):
            if label:
                left, top, right, bottom = map(int, re.findall(r"\d+", node.get("bounds")))
                elements.append((label, (left + right) // 2, (top + bottom) // 2))

    if not target:
        for label, x, y in elements:
            print(f"{x},{y}\t{label!r}")
        return

    matches = [(x, y) for label, x, y in elements if label == target[0]]
    if len(set(matches)) != 1:
        sys.exit(f"「{target[0]}」に一致する要素が {len(set(matches))} 件ある: {matches}")
    x, y = matches[0]
    adb(serial, "shell", "input", "tap", str(x), str(y))
    print(f"tapped {x},{y}")


main()
