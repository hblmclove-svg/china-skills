"""起点中文网（阅文作家专区 write.qq.com）批量上传适配器。

与番茄适配器分开存放：复用 china_publisher 的本地章节解析 / 筛选 /
会话原子保存能力，但页面 URL、编辑器、按钮与分发记录完全独立，
避免番茄流程因起点页面改版而被波及。

页面事实来源：阅文官方帮助中心 write.qq.com/about/copyright.html、
版本说明 write.qq.com/portal/version，以及公开起点分发实现的经验沉淀。
起点无公开批量导入 API，本模块走「逐章自动化」并在每章保存后回读
章节 ID（#ccid=），支持断点续跑与修改模式。
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

from playwright.async_api import async_playwright, TimeoutError as PWTimeout

SCRIPT_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import china_publisher as cp  # noqa: E402  复用解析/筛选/日志

BASE_URL = "https://write.qq.com"
BOOKS_URL = f"{BASE_URL}/portal/dashboard/books"
EDITOR_URL_TPL = f"{BASE_URL}/portal/booknovels/chaptertmp/CBID/{{book_id}}/#ccid={{ccid}}"

AUTH_FILE = SCRIPT_DIR / ".auth_qidian.json"
RECORD_FILE = SCRIPT_DIR / ".qidian-distribute.json"
LOG_FILE = SCRIPT_DIR / "qidian_publisher_error.log"

MAX_BODY_CHARS = 20000       # 起点单章上限
MIN_FIRST_CHAPTER = 1000     # 新书正文分卷首章下限
MAX_AUTHOR_NOTE = 500        # “作家的话”上限

# 页面定位器按优先级回退；如起点改版，可在 config.json 的 qidian.selectors 覆盖
DEFAULT_SELECTORS = {
    "title": [
        'input[placeholder*="请输入章节号与章节名"]',
        'input[placeholder*="章节号"]',
        'input[placeholder*="章节名"]',
    ],
    "body": [
        'div.ProseMirror[contenteditable="true"]',
        '[contenteditable="true"]',
        'textarea[placeholder*="正文"]',
    ],
    "author_note": [
        'aside textarea[placeholder="请输入"]',
        'textarea[placeholder="请输入"]',
    ],
    "author_note_button": ["作家的话"],
    "author_note_close": ["收起"],
    "save_draft": ["存为草稿", "保存草稿", "保存"],
    "publish": ["立即发布", "发布章节", "发布"],
}

# 登录风控 / 安全验证必须人工处理，绝不绕过
_SECURITY_RE = re.compile(r"滑块|安全验证|验证码|手机验证|短信验证|实名认证")
_LOGIN_URL_RE = re.compile(r"passport\.qq\.com|/portal/login|/login")
_CCID_RE = re.compile(r"#ccid=(\d+)")


class QidianFatalError(RuntimeError):
    """致命错误：登录失效、作品不匹配、页面改版。必须立即停止整批。"""


class QidianChapterError(RuntimeError):
    """单章失败：可记录后继续下一章。"""


def load_selectors() -> dict:
    """合并默认定位器与 config.json 的 qidian.selectors 覆盖。"""
    selectors = {k: list(v) for k, v in DEFAULT_SELECTORS.items()}
    try:
        cfg = cp.load_config().get("qidian", {})
        for k, v in (cfg.get("selectors") or {}).items():
            if k in selectors and isinstance(v, list) and v:
                selectors[k] = [str(x) for x in v]
    except Exception:
        pass
    return selectors


def normalize_title(num: str | None, title: str) -> str:
    """起点标题规范：第{阿拉伯数字}章 {标题}，章号与标题间恰好一个空格。

    兼容「1.2.12 三分钟」这类三级编号（只取最后一段卷内章号），
    以及「第12章 夜半来客」这类已带章号的标题。
    """
    clean = re.sub(r"\s+", " ", title or "").strip()
    m = re.match(r"^\d+\.\d+\.(\d+)\s+(.+)$", clean)
    if m:
        num = num or m.group(1)
        clean = m.group(2).strip()
    if num is None:
        num = cp._extract_chapter_num(clean)
    clean = re.sub(r"^第\s*[0-9一二三四五六七八九十百千零〇两]+\s*[章回节话]\s*", "", clean).strip()
    if num is None:
        return clean
    num_str = str(int(num)) if str(num).isdigit() else str(num)
    return f"第{num_str}章 {clean}" if clean else f"第{num_str}章"


def check_chapter_limits(title: str, content: str, *, first_chapter: bool = False) -> list[str]:
    """返回提示/错误列表；含【错误】的章节不应提交。"""
    msgs: list[str] = []
    n = len(content.strip())
    if n < 1:
        msgs.append("【错误】正文为空")
    elif n > MAX_BODY_CHARS:
        msgs.append(f"【错误】正文 {n} 字，超过起点 {MAX_BODY_CHARS} 字上限")
    if first_chapter and n < MIN_FIRST_CHAPTER:
        msgs.append(f"【错误】新书正文分卷首章需满 {MIN_FIRST_CHAPTER} 字，当前 {n} 字")
    if not title.strip():
        msgs.append("【错误】标题为空")
    return msgs


def chapter_key(book_id: str, volume: str, num: str | None, title: str) -> str:
    """章节唯一键：避免多作品/多卷同章号冲突。"""
    return f"{book_id}|{volume or 'NA'}|{num or '0'}|{title}"


def load_record() -> dict:
    if not RECORD_FILE.exists():
        return {"version": 1, "chapters": {}}
    try:
        data = json.loads(RECORD_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("chapters"), dict):
            return data
    except (OSError, json.JSONDecodeError, ValueError):
        cp.logger.warning("起点分发记录损坏，按空记录处理（旧记录未删除）")
    return {"version": 1, "chapters": {}}


def save_record(record: dict) -> None:
    """原子写，避免中途退出留下半截 JSON。"""
    tmp = RECORD_FILE.with_suffix(".json.tmp")
    try:
        tmp.unlink(missing_ok=True)
        tmp.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(RECORD_FILE)
    except OSError as e:
        cp.logger.warning(f"起点分发记录写入失败: {e}")


def record_chapter(book_id: str, volume: str, num: str | None, title: str,
                   ccid: str, operation: str, note: str = "") -> None:
    rec = load_record()
    key = chapter_key(book_id, volume, num, title)
    rec["chapters"][key] = {
        "book_id": book_id,
        "volume": volume,
        "chapter_num": num,
        "title": title,
        "ccid": ccid,
        "operation": operation,
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "note": note,
    }
    save_record(rec)


def get_recorded_ccid(book_id: str, volume: str, num: str | None, title: str) -> str | None:
    rec = load_record()
    item = rec["chapters"].get(chapter_key(book_id, volume, num, title))
    return item.get("ccid") if item else None


async def _atomic_save_auth(context) -> bool:
    """沿用番茄工具的 0600 权限原子写，防止 cookie 泄露。"""
    tmp = AUTH_FILE.with_suffix(".json.tmp")
    try:
        state = await asyncio.wait_for(context.storage_state(), timeout=30)
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            os.chmod(tmp, 0o600)
        fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(json.dumps(state, ensure_ascii=False))
        os.chmod(tmp, 0o600)
        tmp.replace(AUTH_FILE)
        return True
    except (OSError, asyncio.TimeoutError) as e:
        cp.logger.warning(f"起点登录状态保存失败: {e}")
        return False


async def create_context(p, headless: bool = False):
    browser = await p.chromium.launch(headless=headless)
    try:
        if AUTH_FILE.exists():
            try:
                context = await browser.new_context(storage_state=str(AUTH_FILE))
            except Exception as e:
                cp.logger.warning(f"起点会话文件无法加载({e})，请重新运行 login")
                context = await browser.new_context()
        else:
            context = await browser.new_context()
        await context.grant_permissions(["clipboard-read", "clipboard-write"], origin=BASE_URL)
        return browser, context
    except Exception:
        await browser.close()
        raise


async def _find_locator(page, selectors: list[str], *, timeout: float = 1.0):
    """按优先级找第一个可见元素；找不到返回 None。"""
    for sel in selectors:
        try:
            loc = page.locator(sel).first
            if await loc.count() > 0 and await loc.is_visible(timeout=timeout * 1000):
                return loc
        except Exception:
            continue
    return None


async def _click_text(page, labels: list[str], *, timeout: float = 1.5) -> bool:
    for label in labels:
        try:
            btn = page.get_by_role("button", name=label).first
            if await btn.count() > 0 and await btn.is_visible(timeout=timeout * 1000):
                await btn.click(timeout=timeout * 1000)
                return True
        except Exception:
            pass
        try:
            loc = page.get_by_text(label, exact=True).first
            if await loc.count() > 0 and await loc.is_visible(timeout=timeout * 1000):
                await loc.click(timeout=timeout * 1000)
                return True
        except Exception:
            pass
    return False


async def _dismiss_noise(page, selectors: dict) -> None:
    """关闭须知/引导类非阻断弹窗；安全验证交给调用方判定为致命错误。"""
    try:
        body = (await page.locator("body").inner_text(timeout=2000))[:4000]
    except Exception:
        return
    if _SECURITY_RE.search(body):
        raise QidianFatalError("检测到登录/安全验证（滑块/验证码/实名），请在浏览器中人工完成并重新 login")
    if "作家创作须知" in body:
        try:
            cb = page.locator('input[type="checkbox"]').first
            if await cb.count() > 0 and not await cb.is_checked():
                await cb.check(timeout=2000)
        except Exception:
            pass
        await _click_text(page, ["同意", "我已阅读并同意"])
    # 只关非错误提示的引导层
    for label in ("跳过", "关闭", "下一步"):
        if await _click_text(page, [label], timeout=0.5):
            break


async def _check_login(page) -> None:
    if _LOGIN_URL_RE.search(page.url):
        raise QidianFatalError("起点登录态失效，请运行 qidian_publisher.py login")
    try:
        body = (await page.locator("body").inner_text(timeout=2000))[:2000]
    except Exception:
        return
    if _SECURITY_RE.search(body):
        raise QidianFatalError("检测到安全验证，请在浏览器中人工完成并重新 login")
    if "请登录" in body and "作家专区" in body:
        raise QidianFatalError("未登录起点作家专区，请运行 qidian_publisher.py login")


async def _extract_ccid(page, chapter_title: str) -> str | None:
    """按优先级反查章节 ID：URL hash → 左侧列表属性 → 点击左侧项后读 hash。"""
    m = _CCID_RE.search(page.url)
    if m:
        return m.group(1)

    # 左侧章节树里的 data-* 属性或 href
    try:
        info = await page.evaluate("""(title) => {
            const nodes = Array.from(document.querySelectorAll('[data-ccid],[data-chapterid],[data-id],a[href*="ccid="]'));
            for (const el of nodes) {
                const txt = (el.innerText || '').trim();
                const attrs = Array.from(el.attributes).map(a => a.value).join(' ');
                if (txt.includes(title)) {
                    const m = attrs.match(/ccid[=\\s:]*(\\d+)/i) || attrs.match(/\\b(\\d{6,})\\b/);
                    if (m) return m[1];
                }
            }
            return null;
        }""", chapter_title)
        if info:
            return str(info)
    except Exception:
        pass

    # 点左侧同名章节项，重新读 hash
    try:
        item = page.get_by_text(chapter_title, exact=False).first
        if await item.count() > 0 and await item.is_visible(timeout=1500):
            await item.click(timeout=2000)
            await page.wait_for_timeout(800)
            m = _CCID_RE.search(page.url)
            if m:
                return m.group(1)
    except Exception:
        pass
    return None


async def _fill_body(page, loc, content: str) -> None:
    """正文写入：优先 fill，失败用剪贴板粘贴；写完回读校验。"""
    tag = (await loc.evaluate("el => el.tagName")).lower()
    try:
        if tag == "textarea":
            await loc.fill(content)
        else:
            await loc.click()
            await page.keyboard.press("ControlOrMeta+A")
            await page.keyboard.insert_text(content)
    except Exception:
        await loc.click()
        await page.evaluate("text => navigator.clipboard.writeText(text)", content)
        await page.keyboard.press("ControlOrMeta+V")

    await page.wait_for_timeout(300)
    actual = await loc.evaluate("el => el.value || el.innerText || ''")
    if len(actual.strip()) < min(50, len(content.strip()) // 2):
        raise QidianChapterError("正文未成功写入编辑器（回读为空或过短），请检查页面编辑器是否改版")


async def _fill_author_note(page, selectors: dict, note: str) -> None:
    if not note:
        return
    if len(note) > MAX_AUTHOR_NOTE:
        raise QidianChapterError(f"作家的话 {len(note)} 字，超过 {MAX_AUTHOR_NOTE} 字上限")
    labels = selectors["author_note_button"]
    if not await _click_text(page, labels):
        raise QidianChapterError('未找到「作家的话」入口，请检查 config.json 的 qidian.selectors')
    note_box = await _find_locator(page, selectors["author_note"], timeout=2)
    if not note_box:
        raise QidianChapterError("未找到「作家的话」输入框")
    await note_box.fill("")
    await note_box.fill(note)
    await _click_text(page, selectors["author_note_close"])


class QidianUploader:
    """起点批量上传器：每章独立判定新建/修改，保存后回写 ccid 并支持断点续跑。"""

    def __init__(self, *, headless: bool = False, delay: float = 2.0, selectors: dict | None = None):
        self.headless = headless
        self.delay = delay
        self.selectors = selectors or load_selectors()
        self._context = None
        self._browser = None

    async def __aenter__(self):
        p = await async_playwright().start()
        self._pw = p
        self._browser, self._context = await create_context(p, self.headless)
        return self

    async def __aexit__(self, *exc):
        if self._context:
            await _atomic_save_auth(self._context)
        if self._browser:
            await self._browser.close()
        await self._pw.stop()

    async def login(self) -> bool:
        """打开浏览器让用户人工登录（含滑块），按 Enter 保存会话。"""
        page = await self._context.new_page()
        await page.goto(BOOKS_URL, wait_until="domcontentloaded")
        print("=" * 60)
        print(" 请在浏览器中登录起点 / 阅文作家专区（write.qq.com）")
        print(" 遇到滑块或手机验证请手动完成；登录成功后回到此处按 Enter 保存会话")
        print("=" * 60)
        await asyncio.get_running_loop().run_in_executor(None, input)
        ok = await _atomic_save_auth(self._context)
        await page.close()
        return ok

    async def list_books(self) -> list[dict]:
        """尽力从作品列表页提取书名与书籍 ID，供人工核对。"""
        page = await self._context.new_page()
        try:
            await page.goto(BOOKS_URL, wait_until="domcontentloaded")
            await page.wait_for_timeout(2500)
            await _check_login(page)
            await _dismiss_noise(page, self.selectors)
            return await page.evaluate("""() => {
                const out = [];
                const seen = new Set();
                document.querySelectorAll('a[href*="CBID/"], a[href*="bookId="], a[href*="book_id="]').forEach(a => {
                    const m = a.href.match(/CBID\\/(\\d+)/) || a.href.match(/bookId=(\\d+)/) || a.href.match(/book_id=(\\d+)/);
                    const title = (a.innerText || a.getAttribute('title') || '').trim().split('\\n')[0];
                    if (m && title && !seen.has(m[1])) { seen.add(m[1]); out.push({book_id: m[1], title}); }
                });
                return out;
            }""")
        finally:
            await page.close()

    async def _upload_one_impl(self, page, *, book_id: str, book_title: str | None,
                               volume: str, num: str | None, title: str,
                               display_title: str, content: str, mode: str,
                               author_note: str, dry_run: bool,
                               ccid: str | None) -> dict:
        result = {"title": display_title, "ccid": ccid, "mode": "modify" if ccid else "create",
                  "status": "dry_run" if dry_run else "failed"}
        if dry_run:
            return result

        url = EDITOR_URL_TPL.format(book_id=book_id, ccid=ccid or "-1")
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        except Exception as e:
            raise QidianChapterError(f"打开编辑页失败: {e}") from e
        await page.wait_for_timeout(1800)
        await _check_login(page)
        await _dismiss_noise(page, self.selectors)

        # 作品名校验（若页面可见且用户提供了书名）
        if book_title:
            try:
                body = (await page.locator("body").inner_text(timeout=2000))[:5000]
                if book_title not in body:
                    raise QidianFatalError(f"编辑页未出现目标书名「{book_title}」，请核对 --book-id 与 --title")
            except QidianFatalError:
                raise
            except Exception:
                pass
        if volume:
            try:
                body = (await page.locator("body").inner_text(timeout=2000))[:5000]
                if volume not in body:
                    cp.logger.warning(f"编辑页未直接看到卷名「{volume}」（可能在下拉框中），请留意分卷是否正确")
            except Exception:
                pass

        title_box = await _find_locator(page, self.selectors["title"], timeout=3)
        body_box = await _find_locator(page, self.selectors["body"], timeout=3)
        if not title_box or not body_box:
            raise QidianFatalError("未找到标题框或正文编辑器——起点页面可能改版，请在 config.json 的 qidian.selectors 更新定位器")

        try:
            await title_box.fill("")
            await title_box.fill(display_title)
        except Exception as e:
            raise QidianChapterError(f"填写标题失败: {e}") from e
        await _fill_body(page, body_box, content)
        await _fill_author_note(page, self.selectors, author_note)

        labels = self.selectors["publish"] if mode == "publish" else self.selectors["save_draft"]

        # 点击前记录页面文本行，避免把页面上的静态说明误判成保存失败弹窗
        try:
            before_lines = set((await page.locator("body").inner_text(timeout=1500)).splitlines())
        except Exception:
            before_lines = set()

        if not await _click_text(page, labels, timeout=2):
            raise QidianChapterError(f"未找到「{mode}」对应按钮，起点页面可能改版或当前状态不可操作")
        await page.wait_for_timeout(1800)
        await _dismiss_noise(page, self.selectors)

        # 保存失败弹窗一般含「保存失败」「请输入1~20000字」等新增提示
        try:
            new_lines = [ln.strip() for ln in (await page.locator("body").inner_text(timeout=1500)).splitlines()
                         if ln.strip() and ln.strip() not in before_lines]
            _ERR_RE = re.compile(r"保存失败|请输入1\s*~\s*20000|章节内容不能为空|字数超出")
            if any(_ERR_RE.search(ln) for ln in new_lines):
                await _click_text(page, ["我知道了"])
                raise QidianChapterError("起点提示保存失败（请检查字数/内容/审核限制）")
        except QidianChapterError:
            raise
        except Exception:
            pass

        new_ccid = await _extract_ccid(page, display_title)
        if not new_ccid:
            result["status"] = "partial"   # 已保存但未回读到 ccid，不静默算成功
            result["note"] = "已点击保存，但未反查到章节 ID；请人工核对后补录"
            return result

        record_chapter(book_id, volume, num, title, new_ccid, "新建" if ccid is None else "修改")
        result["ccid"] = new_ccid
        result["status"] = "success"
        return result

    async def run(self, *, directory: Path, book_id: str, book_title: str | None = None,
                  volume: str = "", mode: str = "draft", chapters: str | None = None,
                  modified_after: str | None = None, modified_before: str | None = None,
                  author_note: str = "", delay: float | None = None,
                  dry_run: bool = False,
                  max_chapters: int | None = None, progress=None,
                  should_stop=None) -> dict:
        """批量上传主流程，返回统计与失败清单。"""
        files = cp.get_md_files(directory)
        files, parsed = cp.parse_md_files(files)
        if not files:
            return {"total": 0, "success": 0, "partial": 0, "failed": 0, "skipped": 0, "failures": []}
        # 直接复用番茄工具的筛选器，行为与报错保持一致
        filtered = cp.apply_cli_filters(
            files, parsed,
            SimpleNamespace(chapters=chapters, modified_after=modified_after,
                            modified_before=modified_before),
        )
        if filtered is None:
            return {"total": 0, "success": 0, "partial": 0, "failed": 0, "skipped": 0, "failures": []}
        files, parsed = filtered
        pairs = list(zip(files, parsed))
        if max_chapters:
            pairs = pairs[:max_chapters]

        page = await self._context.new_page()
        results = {"total": len(pairs), "success": 0, "partial": 0, "failed": 0,
                   "skipped": 0, "failures": []}
        pause = self.delay if delay is None else delay
        try:
            for idx, (fp, (num, title, content)) in enumerate(pairs, 1):
                if should_stop and should_stop():
                    results["skipped"] = len(pairs) - idx + 1
                    break
                display_title = normalize_title(num, title)
                issues = check_chapter_limits(display_title, content,
                                              first_chapter=(idx == 1 and num == "1"))
                if any("【错误】" in m for m in issues):
                    results["failed"] += 1
                    results["failures"].append({"chapter": display_title, "reason": "；".join(issues)})
                    cp.logger.warning(f"跳过 {display_title}: {'；'.join(issues)}")
                    continue
                ccid = get_recorded_ccid(book_id, volume, num, display_title)
                try:
                    r = await self._upload_one_impl(
                        page, book_id=book_id, book_title=book_title, volume=volume,
                        num=num, title=title, display_title=display_title, content=content,
                        mode=mode, author_note=author_note,
                        dry_run=dry_run, ccid=ccid,
                    )
                    results[r["status"]] = results.get(r["status"], 0) + 1
                    if r["status"] in ("partial", "failed"):
                        results["failures"].append({"chapter": display_title, "reason": r.get("note", "失败")})
                    if progress:
                        progress(idx, len(pairs), display_title, r["status"])
                except QidianFatalError:
                    raise
                except QidianChapterError as e:
                    results["failed"] += 1
                    results["failures"].append({"chapter": display_title, "reason": str(e)})
                    cp.logger.warning(f"第 {idx} 章失败 {display_title}: {e}")
                    # 失败后页面可能残留弹窗，重开一页恢复
                    await page.close()
                    page = await self._context.new_page()
                except Exception as e:
                    results["failed"] += 1
                    results["failures"].append({"chapter": display_title, "reason": f"未预期异常: {e}"})
                    cp.logger.warning(f"第 {idx} 章异常 {display_title}: {e}")
                if idx < len(pairs) and pause > 0:
                    await asyncio.sleep(pause)
        finally:
            await page.close()
        return results
