"""检查交易员报告的 Markdown 结构。"""

import argparse
import re
from pathlib import Path


def has_connected_steps(lines: list[str]) -> bool:
    if any(re.search(r"\w[^→▶▼]*?(?:→|▶|->)\s*\w", line) for line in lines):
        return True

    steps = [line.strip() for line in lines if line.strip() and not re.fullmatch(r"[\s│|]+", line)]
    return any(
        re.search(r"\w", before) and re.fullmatch(r"[▼↓]", arrow) and re.search(r"\w", after)
        for before, arrow, after in zip(steps, steps[1:], steps[2:])
    )


def check_report(text: str) -> list[str]:
    sections: list[tuple[int, str, list[str]]] = []
    fence = None
    text_block: list[str] | None = None
    has_flow = False
    problems = []
    for line in text.splitlines():
        if fence:
            if re.fullmatch(rf"{re.escape(fence[0])}{{{len(fence)},}}\s*", line):
                fence = None
                if text_block is not None:
                    has_flow |= has_connected_steps(text_block)
                text_block = None
            elif text_block is not None:
                text_block.append(line)
            continue

        marker = re.fullmatch(r"(`{3,}|~{3,})(.*)", line)
        if marker:
            fence = marker[1]
            text_block = [] if marker[2].strip() == "text" else None
            continue

        heading = re.fullmatch(r"##\s+(\d+)｜(.+)", line)
        if heading:
            sections.append((int(heading[1]), heading[2].strip(), []))
        elif line.startswith("## "):
            problems.append(f"二级章节缺少编号：{line}")
        elif sections and re.search(r"\w", line) and not line.lstrip().startswith(("#", "<!--")):
            sections[-1][2].append(line)

    if fence:
        problems.append("代码围栏未闭合")
    if not has_flow:
        problems.append("缺少 text 流程图")
    if [number for number, _, _ in sections] != list(range(1, len(sections) + 1)):
        problems.append("章节编号须从 01 开始连续递增")
    titles = [title for _, title, _ in sections]
    for required in ("交易概览", "交易策略与纪律", "持仓复盘", "收益来源"):
        if not any(title == required or title.startswith(f"{required}：") for title in titles):
            problems.append(f"缺少「{required}」章节")
    for _, title, body in sections:
        if not body:
            problems.append(f"「{title}」缺少正文")
    if titles.count("可以借鉴学习什么") != 1:
        problems.append("需要一个「可以借鉴学习什么」章节")
    if titles.count("核心总结") != 1 or titles[-1] != "核心总结":
        problems.append("最后一章须为「核心总结」")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    path = parser.parse_args().report
    problems = check_report(path.read_text(encoding="utf-8"))
    for problem in problems:
        print(problem)
    if problems:
        return 1
    print(f"报告结构检查通过：{path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
