#!/usr/bin/env python3
"""起点批量上传轻量 GUI（复用 platforms/qidian.py 核心）。

与番茄 GUI 分开：起点登录常需人工过滑块，所以「登录」按钮会打开可见
浏览器，登录后按 Enter 保存会话；上传支持存草稿 / 立即发布，实时显示
每章 ccid 回写状态。
"""

from __future__ import annotations

import asyncio
import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk

from playwright.async_api import async_playwright

import china_publisher as cp
from platforms.qidian import (
    BOOKS_URL, LOG_FILE, QidianFatalError, QidianUploader, _atomic_save_auth,
)


class QidianGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("china-publisher · 起点批量上传")
        self.root.geometry("860x640")
        self.q: queue.Queue = queue.Queue()
        self.stop_event = threading.Event()
        self.login_done = threading.Event()
        self.worker: threading.Thread | None = None

        frm = ttk.LabelFrame(root, text="上传设置", padding=10)
        frm.pack(fill="x", padx=10, pady=(10, 4))

        def row(label, key, default="", browse=False):
            r = ttk.Frame(frm)
            r.pack(fill="x", pady=3)
            ttk.Label(r, text=label, width=12).pack(side="left")
            var = tk.StringVar(value=default)
            ent = ttk.Entry(r, textvariable=var)
            ent.pack(side="left", fill="x", expand=True, padx=(4, 4))
            if browse:
                ttk.Button(r, text="选择…", command=lambda: self._pick_dir(var)).pack(side="left")
            setattr(self, key, var)
            return var

        row("章节目录", "dir_var", browse=True)
        row("书籍 ID", "book_var")
        row("书名校验", "title_var")
        row("卷名", "volume_var")
        row("章节筛选", "chapters_var", "如 1-10 或 ≥30，留空全部")
        row("作家的话", "note_var", "≤500 字，留空不加")

        opt = ttk.Frame(frm)
        opt.pack(fill="x", pady=4)
        ttk.Label(opt, text="模式").pack(side="left")
        self.mode_var = tk.StringVar(value="存为草稿")
        ttk.Combobox(opt, textvariable=self.mode_var, values=("存为草稿", "立即发布"),
                     width=10, state="readonly").pack(side="left", padx=(4, 16))
        ttk.Label(opt, text="间隔(秒)").pack(side="left")
        self.delay_var = tk.StringVar(value="2")
        ttk.Spinbox(opt, textvariable=self.delay_var, from_=0, to=60, width=5).pack(side="left", padx=4)
        ttk.Label(opt, text="最多章数").pack(side="left", padx=(8, 0))
        self.max_var = tk.StringVar(value="")
        ttk.Entry(opt, textvariable=self.max_var, width=6).pack(side="left", padx=4)
        self.headless_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(opt, text="无头模式", variable=self.headless_var).pack(side="left", padx=8)

        bar = ttk.Frame(root)
        bar.pack(fill="x", padx=10, pady=4)
        ttk.Button(bar, text="1 登录起点", command=lambda: self._start("login")).pack(side="left", padx=3)
        ttk.Button(bar, text="登录完成并保存", command=self._finish_login).pack(side="left", padx=3)
        ttk.Button(bar, text="2 查看作品", command=lambda: self._start("books")).pack(side="left", padx=3)
        ttk.Button(bar, text="3 本地预检", command=lambda: self._start("check")).pack(side="left", padx=3)
        ttk.Button(bar, text="4 开始上传", command=lambda: self._start("upload")).pack(side="left", padx=3)
        ttk.Button(bar, text="停止", command=self._stop).pack(side="left", padx=3)

        self.log = scrolledtext.ScrolledText(root, wrap="word", height=20)
        self.log.pack(fill="both", expand=True, padx=10, pady=(4, 10))
        self.log.configure(state="disabled")
        self._poll()

    def _pick_dir(self, var: tk.StringVar):
        d = filedialog.askdirectory()
        if d:
            var.set(d)

    def _emit(self, text: str):
        self.q.put(text)

    def _poll(self):
        try:
            while True:
                text = self.q.get_nowait()
                self.log.configure(state="normal")
                self.log.insert("end", text + "\n")
                self.log.see("end")
                self.log.configure(state="disabled")
        except queue.Empty:
            pass
        self.root.after(120, self._poll)

    def _stop(self):
        self.stop_event.set()
        self._emit("[!] 已请求停止，当前章结束后退出")

    def _finish_login(self):
        self.login_done.set()
        self._emit("[*] 已收到登录完成信号，正在保存会话…")

    def _start(self, action: str):
        if self.worker and self.worker.is_alive():
            messagebox.showinfo("提示", "已有任务在运行")
            return
        self.stop_event.clear()
        cfg = {
            "dir": self.dir_var.get().strip(),
            "book_id": self.book_var.get().strip(),
            "title": self.title_var.get().strip() or None,
            "volume": self.volume_var.get().strip(),
            "chapters": self.chapters_var.get().strip() or None,
            "note": self.note_var.get().strip(),
            "mode": "publish" if self.mode_var.get() == "立即发布" else "draft",
            "delay": float(self.delay_var.get() or 2),
            "max": int(self.max_var.get()) if self.max_var.get().strip().isdigit() else None,
            "headless": self.headless_var.get(),
        }
        self.worker = threading.Thread(target=self._work, args=(action, cfg), daemon=True)
        self.worker.start()

    def _work(self, action: str, cfg: dict):
        try:
            if action == "check":
                if not cfg["dir"]:
                    raise ValueError("请先选择章节目录")
                files = cp.get_md_files(Path(cfg["dir"]))
                files, parsed = cp.parse_md_files(files)
                for fp, (num, title, content) in zip(files, parsed):
                    from platforms.qidian import check_chapter_limits, normalize_title
                    disp = normalize_title(num, title)
                    issues = check_chapter_limits(disp, content, first_chapter=(num == "1"))
                    self._emit(("✓ " if not issues else "✗ ") + disp + f" ({len(content.strip())} 字)"
                               + ("  " + "；".join(issues) if issues else ""))
                self._emit(f"预检完成：{len(files)} 章")
                return

            async def do_login():
                self.login_done.clear()
                p = await async_playwright().start()
                browser = await p.chromium.launch(headless=False)
                try:
                    context = await browser.new_context()
                    page = await context.new_page()
                    await page.goto(BOOKS_URL, wait_until="domcontentloaded")
                    self._emit("请在浏览器登录 write.qq.com（滑块/手机验证请手动完成），"
                               "登录成功后点「登录完成并保存」")
                    await asyncio.to_thread(self.login_done.wait)
                    ok = await _atomic_save_auth(context)
                    self._emit("起点登录状态已保存。" if ok else "登录状态保存失败，请重试")
                finally:
                    await browser.close()
                    await p.stop()

            async def run():
                if action == "login":
                    await do_login()
                    return
                async with QidianUploader(headless=cfg["headless"], delay=cfg["delay"]) as up:
                    if action == "books":
                        books = await up.list_books()
                        for b in books:
                            self._emit(f"{b['book_id']}  {b['title']}")
                        if not books:
                            self._emit("未读到作品列表，请到 write.qq.com 手工核对书籍 ID")
                        return
                    if not cfg["dir"] or not cfg["book_id"]:
                        raise ValueError("请填写章节目录与书籍 ID")
                    res = await up.run(
                        directory=Path(cfg["dir"]), book_id=cfg["book_id"],
                        book_title=cfg["title"], volume=cfg["volume"],
                        mode=cfg["mode"], chapters=cfg["chapters"],
                        author_note=cfg["note"], delay=cfg["delay"],
                        max_chapters=cfg["max"],
                        progress=lambda i, n, t, s: self._emit(f"[{i}/{n}] {t} -> {s}"),
                        should_stop=self.stop_event.is_set,
                    )
                    self._emit(f"完成：共 {res['total']} 章，成功 {res['success']}，"
                               f"部分成功 {res['partial']}，失败 {res['failed']}")
                    for f in res["failures"]:
                        self._emit(f"  ✗ {f['chapter']}: {f['reason']}")

            asyncio.run(run())
        except QidianFatalError as e:
            self._emit(f"[致命] {e}")
        except Exception as e:
            self._emit(f"[错误] {e}")


def main():
    cp.setup_logging(LOG_FILE)
    root = tk.Tk()
    QidianGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
