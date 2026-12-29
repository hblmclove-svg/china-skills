#!/usr/bin/env python3
"""起点中文网批量上传 CLI（china-publisher 的起点平台入口）。

与番茄工具共用本地章节解析与会话安全机制，但登录态、分发记录与页面
操作完全独立：
  python3 qidian_publisher.py login
  python3 qidian_publisher.py books
  python3 qidian_publisher.py check ./chapters
  python3 qidian_publisher.py upload ./chapters --book-id 123456 --title 我的书名 --volume 正文卷
  python3 qidian_publisher.py upload ./chapters --book-id 123456 --publish --chapters 1-10
  python3 qidian_publisher.py status
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

import china_publisher as cp
from platforms.qidian import (
    QidianFatalError, QidianUploader, LOG_FILE, check_chapter_limits,
    load_record, normalize_title,
)


def _read_author_note(raw: str | None) -> str:
    if not raw:
        return ""
    if raw.startswith("@"):
        p = Path(raw[1:])
        return p.read_text(encoding="utf-8-sig").strip() if p.exists() else ""
    return raw.strip()


def cmd_check(args) -> int:
    files = cp.get_md_files(args.directory)
    files, parsed = cp.parse_md_files(files)
    if not files:
        print("目录里没有 .md / .txt 章节文件")
        return 1
    errors = 0
    seen = {}
    for fp, (num, title, content) in zip(files, parsed):
        disp = normalize_title(num, title)
        issues = check_chapter_limits(disp, content, first_chapter=(num == "1"))
        tag = "✓" if not issues else "✗"
        print(f"{tag} {disp}  ({len(content.strip())} 字)")
        for m in issues:
            print(f"    {m}")
            if "【错误】" in m:
                errors += 1
        key = num or disp
        if key in seen:
            print(f"    【提示】章节号重复：与 {seen[key].name} 撞号")
        seen[key] = fp
    print(f"\n共 {len(files)} 章，错误 {errors} 项。")
    return 1 if errors else 0


def cmd_status(args) -> int:
    rec = load_record()
    chapters = rec.get("chapters", {})
    if not chapters:
        print("暂无起点分发记录（尚未上传过章节）")
        return 0
    by_book: dict[str, list] = {}
    for item in chapters.values():
        by_book.setdefault(str(item.get("book_id", "?")), []).append(item)
    for book_id, items in sorted(by_book.items()):
        print(f"作品 {book_id}: {len(items)} 章已记录 ccid")
        for it in sorted(items, key=lambda x: int(x.get("chapter_num") or 0))[:20]:
            print(f"  第{it.get('chapter_num')}章 {it.get('title')} -> ccid={it.get('ccid')} "
                  f"({it.get('operation')}, {it.get('updated_at')})")
        if len(items) > 20:
            print(f"  ... 其余 {len(items) - 20} 章略")
    return 0


async def _run_async(args) -> int:
    if args.command == "login":
        async with QidianUploader(headless=False) as up:
            ok = await up.login()
        print("起点登录状态已保存。" if ok else "登录状态未能保存，请重新运行 login")
        return 0 if ok else 1

    if args.command == "books":
        async with QidianUploader(headless=args.headless) as up:
            books = await up.list_books()
        if not books:
            print("未从作品列表读到书籍 ID（页面可能改版），请打开 write.qq.com 作品列表手工核对")
            return 1
        for b in books:
            print(f"{b['book_id']}  {b['title']}")
        return 0

    if args.command == "upload":
        if args.headless and not args.dry_run:
            print("提示：起点登录常触发滑块验证，首次上传建议先不带 --headless 运行 login")
        up = QidianUploader(headless=args.headless, delay=args.delay)
        async with up:
            res = await up.run(
                directory=args.directory,
                book_id=args.book_id,
                book_title=args.title,
                volume=args.volume,
                mode="publish" if args.publish else "draft",
                chapters=args.chapters,
                modified_after=args.modified_after,
                modified_before=args.modified_before,
                author_note=_read_author_note(args.author_note),
                delay=args.delay,
                dry_run=args.dry_run,
                max_chapters=args.max,
                progress=lambda i, n, title, state: print(f"[{i}/{n}] {title} -> {state}", flush=True),
            )
        if args.dry_run:
            print(f"\n预检完成：共 {res['total']} 章（未联网上传）")
            return 0
        print(f"\n完成：共 {res['total']} 章，成功 {res['success']}，"
              f"部分成功 {res['partial']}，失败 {res['failed']}")
        for f in res["failures"]:
            print(f"  ✗ {f['chapter']}: {f['reason']}")
        return 0 if res["failed"] == 0 and res["partial"] == 0 else 2
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="起点中文网（write.qq.com）批量上传工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
典型流程:
  python3 qidian_publisher.py login                      # 人工登录并保存会话（含滑块验证）
  python3 qidian_publisher.py books                      # 查看作品与书籍 ID
  python3 qidian_publisher.py check ./chapters           # 本地预检（不联网）
  python3 qidian_publisher.py upload ./chapters --book-id 123456 --title 书名 --volume 正文卷
  python3 qidian_publisher.py upload ./chapters --book-id 123456 --publish --chapters 1-10
  python3 qidian_publisher.py status                     # 查看已回写的章节 ID

注意:
  - 起点无公开批量导入 API，本工具逐章自动化，保存后回读 #ccid= 并写分发记录。
  - 默认存为草稿；--publish 直接发布。定时发布请用起点后台自带功能。
  - 登录遇滑块/手机验证会暂停，请人工完成；账号密码不写入任何文件。
""",
    )
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("login", help="打开浏览器人工登录并保存会话")
    sub.add_parser("books", help="列出作品与书籍 ID")
    sub.add_parser("status", help="查看分发记录中的章节 ID")
    ck = sub.add_parser("check", help="本地预检章节标题与字数（不联网）")
    ck.add_argument("directory", type=Path, help="章节目录")

    up = sub.add_parser("upload", help="批量上传章节到起点")
    up.add_argument("directory", type=Path, help="章节目录（.md / .txt）")
    up.add_argument("--book-id", required=True, help="起点书籍 ID（纯数字，从作品管理获取）")
    up.add_argument("--title", help="目标书名，用于防止传错作品（强烈建议填写）")
    up.add_argument("--volume", default="", help="目标卷名，用于分卷核对与分发记录键")
    up.add_argument("--publish", action="store_true", help="直接发布（默认存为草稿）")
    up.add_argument("--chapters", help="按章节号筛选，如 5-10 / 1,3,5-10 / ≥30")
    up.add_argument("--modified-after", help="只上传此时间后修改的文件，YYYY-MM-DD [HH:MM]")
    up.add_argument("--modified-before", help="只上传此时间前修改的文件，YYYY-MM-DD [HH:MM]")
    up.add_argument("--author-note", help="每章「作家的话」（≤500字；@文件路径 可从文件读取）")
    up.add_argument("--delay", type=float, default=2.0, help="章节间等待秒数（默认 2）")
    up.add_argument("--max", type=int, help="本次最多处理多少章（灰度试传很有用）")
    up.add_argument("--headless", action="store_true", help="无头模式（首次登录不建议）")
    up.add_argument("--dry-run", action="store_true", help="只按筛选列出要传的章节，不联网")

    args = parser.parse_args()
    cp.setup_logging(LOG_FILE)
    if args.command == "check":
        return cmd_check(args)
    if args.command == "status":
        return cmd_status(args)
    if not args.command:
        parser.print_help()
        return 0
    try:
        return asyncio.run(_run_async(args))
    except QidianFatalError as e:
        print(f"[致命] {e}", file=sys.stderr)
        return 3
    except KeyboardInterrupt:
        print("\n已中断（已上传章节的 ccid 均已回写，可直接续跑）")
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
