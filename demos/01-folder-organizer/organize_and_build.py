#!/usr/bin/env python3
"""
主 Demo 1：杂乱文件夹自动归类 + 单文件离线搜索与报销/资料汇总看板生成器
纯 Python 3 标准库，零第三方依赖，跨 macOS / Windows / Linux 直接可跑。

默认用法（演示自带样例）：
    python3 organize_and_build.py

整理你自己的文件夹：
    python3 organize_and_build.py --source ~/Downloads/待整理 --output ~/Downloads/已整理 --dashboard ~/Downloads/资料看板.html
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

# 分类规则（按关键词与后缀识别，可按个人需要随意扩充）
CATEGORY_RULES: list[tuple[str, list[str], list[str]]] = [
    ("01_发票与报销", ["发票", "报销", "行程单", "水单", "收据", "滴滴", "高铁", "机票", "酒店", "餐饮", "打车", "invoice", "receipt"], []),
    ("02_合同与协议", ["合同", "协议", "保密", "报价单", "采购", "contract", "agreement", "quote"], []),
    ("03_个人证照与账单", ["体检", "保单", "水电", "物业", "宽带", "房租", "证明", "医保", "公积金"], []),
    ("04_工作文档与会议", ["周报", "纪要", "方案", "汇报", "复盘", "清单", "预算", "笔记", "report", "notes"], [".md", ".txt", ".docx", ".doc", ".pptx", ".xlsx", ".csv"]),
    ("05_截图与图片素材", ["截图", "微信图片", "screenshot", "img_", "wx_", "海报", "白板"], [".png", ".jpg", ".jpeg", ".webp", ".heic", ".svg"]),
]

AMOUNT_RE = re.compile(
    r"(?:金额|合计|实付|总计|价税合计|总额|¥|￥|RMB|CNY)\s*[:：]?\s*([0-9]+(?:\.[0-9]{1,2})?)|([0-9]+(?:\.[0-9]{1,2})?)\s*元"
)
DATE_PATTERNS = [
    re.compile(r"(20\d{2})[-_./年](\d{1,2})[-_./月](\d{1,2})"),
    re.compile(r"(20\d{2})(\d{2})(\d{2})"),
]


def extract_text_snippet(path: Path) -> str:
    """读取纯文本文件前 2000 字符用于提取日期、金额和摘要；非文本文件返回空串。"""
    text_exts = {".txt", ".md", ".csv", ".json", ".log", ".html", ".xml"}
    if path.suffix.lower() not in text_exts:
        return ""
    try:
        return path.read_text(encoding="utf-8", errors="ignore")[:2000]
    except OSError:
        return ""


def detect_date(filename: str, content: str, path: Path) -> str:
    """优先从文件名和正文提取 YYYY-MM-DD，提取不到则回退到文件修改日期。"""
    for source in (filename, content):
        for pat in DATE_PATTERNS:
            m = pat.search(source)
            if m:
                y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
                if 2020 <= y <= 2035 and 1 <= mo <= 12 and 1 <= d <= 31:
                    return f"{y:04d}-{mo:02d}-{d:02d}"
    return datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d")


def detect_amount(filename: str, content: str) -> float | None:
    """从文件内容或文件名中识别金额（元）。"""
    for source in (content, filename):
        for m in AMOUNT_RE.finditer(source):
            raw = m.group(1) or m.group(2)
            if raw:
                try:
                    val = float(raw)
                    if 0 < val < 10_000_000:
                        return round(val, 2)
                except ValueError:
                    continue
    return None


def detect_category(filename: str, content: str, ext: str) -> str:
    fname = filename.lower()
    for cat, keywords, _ in CATEGORY_RULES:
        if any(kw.lower() in fname for kw in keywords):
            return cat
    body = content[:500].lower()
    for cat, keywords, _ in CATEGORY_RULES:
        if any(kw.lower() in body for kw in keywords):
            return cat
    for cat, _, exts in CATEGORY_RULES:
        if ext.lower() in exts:
            return cat
    return "06_其他待复核"


def clean_stem(stem: str) -> str:
    """清洗乱七八糟的前后缀、日期碎片、多余括号和空格，生成规范可读的标题。"""
    s = re.sub(r"^(?:IMG_|WX_|Screenshot_|WechatIMG|新建文本文档|未命名|复件|副本|final_?v?\d*[-_\s]*)", "", stem, flags=re.I)
    s = re.sub(r"(?:20\d{2}[-_./年]?\d{1,2}[-_./月]?\d{1,2}日?)", "", s)
    s = re.sub(r"(?:_?最终版|_?修改版|_?v\d+(?:\.\d+)?|_?copy|\(\d+\))", "", s, flags=re.I)
    s = re.sub(r"[\s\-_—]+", "_", s).strip("_- .")
    return s if len(s) >= 2 else stem.strip("_- .") or "未命名文件"


def extract_summary(content: str, ext: str) -> str:
    if not content.strip():
        return f"二进制/媒体文件（{ext.lstrip('.').upper()}）"
    lines = [ln.strip("# >-*\t ") for ln in content.splitlines() if ln.strip()]
    joined = " · ".join(lines[:3])
    return joined[:90] + ("…" if len(joined) > 90 else "")


def format_size(num_bytes: int) -> str:
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def organize_folder(source_dir: Path, output_dir: Path) -> list[dict[str, Any]]:
    if not source_dir.exists():
        raise FileNotFoundError(f"源目录不存在: {source_dir}")
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    records: list[dict[str, Any]] = []
    used_names: dict[str, int] = {}

    files = sorted([p for p in source_dir.iterdir() if p.is_file() and not p.name.startswith(".")], key=lambda p: p.name)
    for src in files:
        content = extract_text_snippet(src)
        date_str = detect_date(src.name, content, src)
        category = detect_category(src.name, content, src.suffix)
        amount = detect_amount(src.name, content)
        short_cat = category.split("_", 1)[1] if "_" in category else category
        cleaned = clean_stem(src.stem)
        base_new_name = f"{date_str}_{cleaned}{src.suffix.lower()}"

        key = f"{category}/{base_new_name}"
        count = used_names.get(key, 0) + 1
        used_names[key] = count
        if count > 1:
            base_new_name = f"{date_str}_{cleaned}_{count}{src.suffix.lower()}"

        target_dir = output_dir / category
        target_dir.mkdir(parents=True, exist_ok=True)
        target_path = target_dir / base_new_name
        shutil.copy2(src, target_path)

        records.append({
            "id": len(records) + 1,
            "originalName": src.name,
            "newName": base_new_name,
            "category": category,
            "categoryLabel": short_cat,
            "date": date_str,
            "month": date_str[:7],
            "ext": src.suffix.lstrip(".").upper() or "FILE",
            "sizeBytes": src.stat().st_size,
            "sizeText": format_size(src.stat().st_size),
            "amount": amount,
            "summary": extract_summary(content, src.suffix),
            "relativePath": f"{output_dir.name}/{category}/{base_new_name}",
        })

    records.sort(key=lambda r: (r["date"], r["category"], r["newName"]), reverse=True)
    return records


def build_dashboard_html(records: list[dict[str, Any]], source_name: str, output_name: str) -> str:
    data_json = json.dumps(records, ensure_ascii=False)
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>本地文件归档与报销资料看板</title>
<style>
  :root {{
    --bg: #F6F7F5;
    --surface: #FFFFFF;
    --ink: #1B1F1E;
    --muted: #5F6B68;
    --line: #E3E7E4;
    --accent: #256352;
    --accent-soft: #E9F3EF;
    --warm: #C85C28;
    --warm-soft: #FDF0E9;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Helvetica Neue", "Microsoft YaHei", sans-serif;
    line-height: 1.55;
    padding: 28px 20px 56px;
  }}
  .wrap {{ max-width: 1120px; margin: 0 auto; }}
  .topbar {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: flex-end;
    gap: 16px;
    margin-bottom: 22px;
  }}
  .badge {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    font-weight: 600;
    color: var(--accent);
    background: var(--accent-soft);
    padding: 4px 10px;
    border-radius: 999px;
    margin-bottom: 8px;
  }}
  h1 {{ margin: 0; font-size: 26px; letter-spacing: -0.02em; }}
  .sub {{ margin: 6px 0 0; font-size: 13.5px; color: var(--muted); }}
  .actions {{ display: flex; gap: 10px; flex-wrap: wrap; }}
  .btn {{
    border: 1px solid var(--line);
    background: var(--surface);
    color: var(--ink);
    padding: 9px 15px;
    border-radius: 9px;
    font-size: 13.5px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }}
  .btn:hover {{ border-color: #BCC5C0; background: #FAFBF9; }}
  .btn-primary {{
    background: var(--accent);
    border-color: var(--accent);
    color: #FFFFFF;
  }}
  .btn-primary:hover {{ background: #1E5244; }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 14px;
    margin-bottom: 18px;
  }}
  .kpi {{
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: 16px 18px;
  }}
  .kpi-label {{ font-size: 12.5px; color: var(--muted); }}
  .kpi-val {{ font-size: 26px; font-weight: 700; margin-top: 4px; letter-spacing: -0.02em; }}
  .kpi-val.money {{ color: var(--warm); }}
  .kpi-note {{ font-size: 12px; color: var(--muted); margin-top: 4px; }}
  .panel {{
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 16px;
    overflow: hidden;
    box-shadow: 0 2px 10px rgba(27, 31, 30, 0.03);
  }}
  .filters {{
    padding: 16px 18px;
    border-bottom: 1px solid var(--line);
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    align-items: center;
    background: #FCFDFC;
  }}
  .search-input {{
    flex: 1 1 260px;
    border: 1px solid var(--line);
    border-radius: 9px;
    padding: 9px 12px;
    font-size: 14px;
    outline: none;
    background: #FFFFFF;
  }}
  .search-input:focus {{ border-color: var(--accent); }}
  select {{
    border: 1px solid var(--line);
    border-radius: 9px;
    padding: 9px 12px;
    font-size: 13.5px;
    background: #FFFFFF;
    color: var(--ink);
  }}
  .chips {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    padding: 12px 18px;
    border-bottom: 1px solid var(--line);
    background: #FFFFFF;
  }}
  .chip {{
    border: 1px solid var(--line);
    background: #F9FAF9;
    color: var(--muted);
    padding: 5px 11px;
    border-radius: 999px;
    font-size: 12.5px;
    cursor: pointer;
    font-weight: 500;
  }}
  .chip.active {{
    background: var(--accent);
    border-color: var(--accent);
    color: #FFFFFF;
  }}
  .cat-bars {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 10px;
    padding: 14px 18px;
    border-bottom: 1px solid var(--line);
    background: #FAFBF9;
  }}
  .bar-item {{
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 10px 12px;
  }}
  .bar-top {{ display: flex; justify-content: space-between; font-size: 12.5px; font-weight: 600; }}
  .bar-track {{ height: 6px; border-radius: 99px; background: #ECEFED; margin: 7px 0 5px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 99px; background: var(--accent); }}
  .bar-sub {{ font-size: 11.5px; color: var(--muted); }}
  .table-wrap {{ overflow-x: auto; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13.5px; }}
  th {{
    text-align: left;
    padding: 12px 14px;
    background: #F8FAF9;
    color: var(--muted);
    font-weight: 600;
    font-size: 12.5px;
    border-bottom: 1px solid var(--line);
    white-space: nowrap;
  }}
  td {{
    padding: 12px 14px;
    border-bottom: 1px solid #EEF1EF;
    vertical-align: top;
  }}
  tr:last-child td {{ border-bottom: none; }}
  tr:hover td {{ background: #FBFDFC; }}
  .new-name {{ font-weight: 600; color: var(--ink); word-break: break-all; }}
  .old-name {{ font-size: 12px; color: #8B9692; margin-top: 3px; word-break: break-all; }}
  .summary-text {{ font-size: 12.5px; color: var(--muted); margin-top: 3px; }}
  .tag {{
    display: inline-block;
    font-size: 12px;
    font-weight: 600;
    padding: 3px 8px;
    border-radius: 6px;
    background: var(--accent-soft);
    color: var(--accent);
    white-space: nowrap;
  }}
  .tag-money {{
    background: var(--warm-soft);
    color: var(--warm);
    font-variant-numeric: tabular-nums;
  }}
  .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12.5px; white-space: nowrap; }}
  .empty {{ padding: 40px 18px; text-align: center; color: var(--muted); }}
  .footer {{ margin-top: 14px; font-size: 12px; color: var(--muted); display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; }}
  @media (max-width: 780px) {{
    .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <div class="topbar">
    <div>
      <div class="badge">● 离线单文件看板 · 无需联网与服务器</div>
      <h1>本地文件归档与报销资料看板</h1>
      <p class="sub">源目录：<code>{html.escape(source_name)}</code> → 归档目录：<code>{html.escape(output_name)}</code> · 生成时间：{generated_at}</p>
    </div>
    <div class="actions">
      <button class="btn" onclick="resetFilters()">重置筛选</button>
      <button class="btn btn-primary" onclick="exportCSV()">导出当前筛选 CSV</button>
    </div>
  </div>

  <div class="kpi-grid">
    <div class="kpi">
      <div class="kpi-label">已归档文件总数</div>
      <div class="kpi-val" id="kpi-count">0</div>
      <div class="kpi-note" id="kpi-shown">当前显示 0 份</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">已识别金额汇总</div>
      <div class="kpi-val money" id="kpi-money">¥0.00</div>
      <div class="kpi-note" id="kpi-money-count">含金额票据 0 份</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">自动归类目录数</div>
      <div class="kpi-val" id="kpi-cats">0</div>
      <div class="kpi-note">按日期 + 主题统一重命名</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">时间跨度</div>
      <div class="kpi-val" id="kpi-span" style="font-size:18px;padding-top:6px;">-</div>
      <div class="kpi-note">优先读取正文与票面日期</div>
    </div>
  </div>

  <div class="panel">
    <div class="filters">
      <input id="q" class="search-input" type="search" placeholder="搜索文件名、原文件名、内容摘要（如：高铁、酒店、合同、体检）…" oninput="render()" />
      <select id="month" onchange="render()"><option value="">全部月份</option></select>
      <select id="only-money" onchange="render()">
        <option value="all">全部文件</option>
        <option value="money">仅看含金额票据</option>
      </select>
    </div>
    <div class="chips" id="cat-chips"></div>
    <div class="cat-bars" id="cat-bars"></div>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>日期</th>
            <th>归类</th>
            <th>规范新文件名 / 原乱名与摘要</th>
            <th>识别金额</th>
            <th>类型与大小</th>
          </tr>
        </thead>
        <tbody id="rows"></tbody>
      </table>
    </div>
  </div>

  <div class="footer">
    <span>提示：本看板数据全部保存在当前本地 HTML 文件中，无任何云端上传。</span>
    <span>由 antigravity-guide-zh · Demo 01 自动生成</span>
  </div>
</div>

<script>
const RECORDS = {data_json};
let activeCategory = 'ALL';

function initControls() {{
  const months = [...new Set(RECORDS.map(r => r.month))].sort().reverse();
  const monthSel = document.getElementById('month');
  months.forEach(m => {{
    const opt = document.createElement('option');
    opt.value = m;
    opt.textContent = m;
    monthSel.appendChild(opt);
  }});
  renderChips();
  render();
}}

function renderChips() {{
  const cats = ['ALL', ...[...new Set(RECORDS.map(r => r.category))].sort()];
  const box = document.getElementById('cat-chips');
  box.innerHTML = '';
  cats.forEach(c => {{
    const count = c === 'ALL' ? RECORDS.length : RECORDS.filter(r => r.category === c).length;
    const label = c === 'ALL' ? '全部类别' : c.replace(/^\\d+_/, '');
    const btn = document.createElement('button');
    btn.className = 'chip' + (activeCategory === c ? ' active' : '');
    btn.textContent = `${{label}} (${{count}})`;
    btn.onclick = () => {{ activeCategory = c; renderChips(); render(); }};
    box.appendChild(btn);
  }});
}}

function getFiltered() {{
  const q = document.getElementById('q').value.trim().toLowerCase();
  const month = document.getElementById('month').value;
  const onlyMoney = document.getElementById('only-money').value === 'money';
  return RECORDS.filter(r => {{
    if (activeCategory !== 'ALL' && r.category !== activeCategory) return false;
    if (month && r.month !== month) return false;
    if (onlyMoney && (r.amount === null || r.amount === undefined)) return false;
    if (q) {{
      const text = `${{r.newName}} ${{r.originalName}} ${{r.categoryLabel}} ${{r.summary}} ${{r.date}}`.toLowerCase();
      if (!text.includes(q)) return false;
    }}
    return true;
  }});
}}

function formatMoney(n) {{
  return '¥' + Number(n).toLocaleString('zh-CN', {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});
}}

function escapeHtml(str) {{
  return String(str).replace(/[&<>"']/g, s => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[s]));
}}

function render() {{
  const list = getFiltered();
  const moneyItems = list.filter(r => r.amount !== null && r.amount !== undefined);
  const totalMoney = moneyItems.reduce((sum, r) => sum + Number(r.amount), 0);
  const cats = new Set(list.map(r => r.category));
  const dates = list.map(r => r.date).sort();

  document.getElementById('kpi-count').textContent = RECORDS.length;
  document.getElementById('kpi-shown').textContent = `当前筛选命中 ${{list.length}} 份`;
  document.getElementById('kpi-money').textContent = formatMoney(totalMoney);
  document.getElementById('kpi-money-count').textContent = `含金额票据 ${{moneyItems.length}} 份`;
  document.getElementById('kpi-cats').textContent = cats.size;
  document.getElementById('kpi-span').textContent = dates.length ? `${{dates[0]}} ～ ${{dates[dates.length - 1]}}` : '-';

  // 分类汇总条
  const barBox = document.getElementById('cat-bars');
  const grouped = {{}};
  list.forEach(r => {{
    if (!grouped[r.categoryLabel]) grouped[r.categoryLabel] = {{ count: 0, money: 0 }};
    grouped[r.categoryLabel].count += 1;
    if (r.amount) grouped[r.categoryLabel].money += Number(r.amount);
  }});
  barBox.innerHTML = Object.entries(grouped).map(([name, info]) => {{
    const pct = list.length ? Math.round(info.count / list.length * 100) : 0;
    const sub = info.money > 0 ? `金额汇总 ${{formatMoney(info.money)}}` : `占比 ${{pct}}%`;
    return `<div class="bar-item">
      <div class="bar-top"><span>${{escapeHtml(name)}}</span><span>${{info.count}} 份</span></div>
      <div class="bar-track"><div class="bar-fill" style="width:${{pct}}%"></div></div>
      <div class="bar-sub">${{sub}}</div>
    </div>`;
  }}).join('');

  // 表格明细
  const tbody = document.getElementById('rows');
  if (!list.length) {{
    tbody.innerHTML = '<tr><td colspan="5" class="empty">没有匹配的归档文件，试试清空搜索词或切换月份。</td></tr>';
    return;
  }}
  tbody.innerHTML = list.map(r => `
    <tr>
      <td class="mono">${{escapeHtml(r.date)}}</td>
      <td><span class="tag">${{escapeHtml(r.categoryLabel)}}</span></td>
      <td>
        <div class="new-name">${{escapeHtml(r.newName)}}</div>
        <div class="old-name">原文件：${{escapeHtml(r.originalName)}}</div>
        <div class="summary-text">${{escapeHtml(r.summary)}}</div>
      </td>
      <td>${{r.amount !== null && r.amount !== undefined ? `<span class="tag tag-money">${{formatMoney(r.amount)}}</span>` : '<span style="color:#A0AAA6">—</span>'}}</td>
      <td class="mono">${{escapeHtml(r.ext)}} · ${{escapeHtml(r.sizeText)}}</td>
    </tr>
  `).join('');
}}

function resetFilters() {{
  activeCategory = 'ALL';
  document.getElementById('q').value = '';
  document.getElementById('month').value = '';
  document.getElementById('only-money').value = 'all';
  renderChips();
  render();
}}

function exportCSV() {{
  const list = getFiltered();
  const headers = ['日期', '类别', '规范新文件名', '原文件名', '识别金额(元)', '类型', '归档路径', '内容摘要'];
  const rows = list.map(r => [
    r.date, r.categoryLabel, r.newName, r.originalName,
    r.amount ?? '', r.ext, r.relativePath, r.summary
  ]);
  const csv = '\\uFEFF' + [headers, ...rows].map(row =>
    row.map(v => '"' + String(v).replace(/"/g, '""') + '"').join(',')
  ).join('\\n');
  const blob = new Blob([csv], {{ type: 'text/csv;charset=utf-8;' }});
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `归档资料清单_${{new Date().toISOString().slice(0, 10)}}.csv`;
  a.click();
  URL.revokeObjectURL(url);
}}

initControls();
</script>
</body>
</html>
"""


def main() -> None:
    base = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="整理杂乱文件夹并生成单文件离线汇总看板")
    parser.add_argument("--source", type=Path, default=base / "sample-messy-folder", help="待整理的源文件夹")
    parser.add_argument("--output", type=Path, default=base / "organized", help="归档输出文件夹")
    parser.add_argument("--dashboard", type=Path, default=base / "dashboard.html", help="输出的离线看板 HTML")
    args = parser.parse_args()

    records = organize_folder(args.source, args.output)
    html_text = build_dashboard_html(records, args.source.name, args.output.name)
    args.dashboard.write_text(html_text, encoding="utf-8")

    total_money = sum(r["amount"] for r in records if r["amount"] is not None)
    print(f"整理完成：共归档 {len(records)} 份文件 → {args.output}")
    print(f"识别金额汇总：¥{total_money:,.2f}")
    print(f"离线看板已生成：{args.dashboard}")


if __name__ == "__main__":
    main()
