"""Build a self-contained HTML page to review draft test questions and answer intervals.

Open the page in Chrome/Edge from disk. Each question has a player that jumps to the proposed
interval, the transcript lines with timestamps (click to seek), and inputs to fix the question,
the interval and the evidence source. "Xuất" downloads queries_test.csv and queries_test_reviews.json.
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import os
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/query_annotation/test_draft"


def load_transcript(video_id: str) -> tuple[list[dict], str]:
    for folder, label in (("processed/transcripts_large", "Whisper large-v3"), ("processed/transcripts_medium", "Whisper medium"),("processed/transcripts", "Whisper small")):
        path = ROOT / folder / f"{video_id}.json"
        if path.exists():
            rows = json.loads(path.read_text(encoding="utf-8"))["segments"]
            return [{"s": round(r["start"], 1), "e": round(r["end"], 1), "t": r["text"].strip()} for r in rows], label
    return [], "chưa có"


def rel(path: Path, base: Path = OUT) -> str:
    return Path(os.path.relpath(path, base)).as_posix()


def youtube_ids() -> dict[str, str]:
    """video_id -> YouTube id, from the source lists kept with the data."""
    out = {}
    for name in ("data/pilots/additional_sources.json", "data/expansion/candidates.json"):
        path = ROOT / name
        if not path.exists():
            continue
        items = json.loads(path.read_text(encoding="utf-8"))
        items = items if isinstance(items, list) else items.get("candidates", [])
        for item in items:
            match = re.search(r"(?:youtu\.be/|[?&]v=)([\w-]{11})", item.get("video_url") or "")
            if match:
                out[item["video_id"]] = match.group(1)
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draft", type=Path, default=ROOT / "data/pilots/queries_test_draft.json")
    parser.add_argument("--intervals", type=Path, default=ROOT / "data/pilots/queries_test.csv")
    parser.add_argument("--bundle", type=Path, help="Write a portable copy here: review.html + slides/, "
                        "videos expected in <bundle>/videos/ (or opened on YouTube / picked from disk)")
    args = parser.parse_args()
    base = args.bundle.resolve() if args.bundle else OUT
    youtube = youtube_ids()
    draft = json.loads(args.draft.read_text(encoding="utf-8"))
    timeline = json.loads((OUT / "page_timeline.json").read_text(encoding="utf-8"))
    with args.intervals.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    intervals = {}
    for row in rows:
        intervals.setdefault(row["query_id"], []).append([float(row["start_seconds"]), float(row["end_seconds"])])
    videos = sorted({q["video_id"] for q in draft["queries"] if q["video_id"] in timeline["states"]})
    data = {"videos": {}, "queries": []}
    for video_id in videos:
        transcript, label = load_transcript(video_id)
        states = json.loads((ROOT / f"processed/frames/{video_id}/slide_states.json").read_text(encoding="utf-8"))["states"]
        if args.bundle:
            images = {}
            for state in states:
                target = base / "slides" / video_id / Path(state["image_path"]).name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / state["image_path"], target)
                images[state["state_id"]] = rel(target, base)
            src = f"videos/{video_id}.mp4"
        else:
            images = {s["state_id"]: rel(ROOT / s["image_path"]) for s in states}
            src = rel(ROOT / f"data/pilots/videos/{video_id}.mp4")
        data["videos"][video_id] = {"src": src, "youtube": youtube.get(video_id), "asr": label, "transcript": transcript,
                                    "states": [{**s, "img": images.get(s["state_id"])} for s in timeline["states"][video_id]]}
    for query in draft["queries"]:
        if query["video_id"] in data["videos"]:
            data["queries"].append({**query, "intervals": intervals.get(query["query_id"], [])})
    page = TEMPLATE.replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    base.mkdir(parents=True, exist_ok=True)
    (base / "review.html").write_text(page, encoding="utf-8")
    print(f"Wrote {base / 'review.html'}: {len(data['queries'])} questions, videos {videos}")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><title>Duyệt câu hỏi tập test</title>
<style>
body{font:15px/1.5 system-ui,sans-serif;margin:0;background:#f4f6f9;color:#1b2430}
header{position:sticky;top:0;z-index:5;background:#fff;border-bottom:1px solid #d6dce4;padding:12px 24px;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
header h1{font-size:18px;margin:0 16px 0 0}
main{max-width:1250px;margin:0 auto;padding:16px 24px}
.q{background:#fff;border:1px solid #d6dce4;border-radius:10px;padding:16px;margin:16px 0;display:grid;grid-template-columns:560px 1fr;gap:18px}
.q.done{border-color:#2e8b57;box-shadow:inset 4px 0 0 #2e8b57}
video{width:100%;background:#000;border-radius:6px}
.tr{height:230px;overflow:auto;border:1px solid #e1e5ea;border-radius:6px;padding:6px;font-size:13.5px;background:#fbfcfd}
.tr div{cursor:pointer;padding:1px 4px;border-radius:3px}.tr div:hover{background:#e8f0fb}.tr div.in{background:#fff3cd}
.tr b{color:#5a6b7d;font-weight:500;margin-right:6px}
label{display:block;margin:6px 0 2px;font-size:13px;color:#4a5868}
input[type=text],textarea,select{width:100%;box-sizing:border-box;padding:6px;font:inherit;border:1px solid #c3ccd6;border-radius:5px}
textarea{min-height:44px}
.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.iv{display:flex;gap:6px;align-items:center;margin:4px 0}.iv input{width:90px}
button{font:inherit;font-size:13px;padding:5px 10px;border:1px solid #9fb0c2;background:#fff;border-radius:5px;cursor:pointer}
button.primary{background:#1856a0;color:#fff;border-color:#1856a0}
.meta{color:#5a6b7d;font-size:13px}.thumbs{display:flex;gap:4px;overflow-x:auto;margin-top:6px}.thumbs img{height:60px;border-radius:3px;cursor:pointer}
</style></head><body>
<header><h1>Duyệt câu hỏi tập test</h1>
<span>Tên bạn <input id="me" type="text" style="width:110px" placeholder="Bảo / Poc"></span>
<span>Hiện <select id="filter" style="width:auto"><option value="">tất cả</option></select></span>
<span id="progress" class="meta"></span>
<button class="primary" onclick="exportAll()">Xuất 2 file</button>
<button onclick="importer.click()">Nhập file của bạn kia</button>
<input id="importer" type="file" multiple accept=".csv,.json" style="display:none">
<button onclick="saveLocal(true)">Lưu tạm</button></header>
<main><p class="meta"><b>Vòng 1:</b> điền tên, lọc phần video của mình, duyệt từng câu, tích ô rồi bấm “Xuất 2 file” và gửi cho bạn kia.
<b>Vòng 2:</b> bấm “Nhập file của bạn kia” (chọn cả file .csv và .json), lọc phần của bạn kia, xem nhanh từng câu và tích “Kiểm tra chéo”, rồi Xuất lại và gửi cho Claude.<br>Với mỗi câu: bấm khoảng đáp án để phát, nghe 30–60 giây. Sửa câu hỏi nếu chưa tự nhiên. Thu hẹp mốc bằng nút “đầu = lúc này”, “cuối = lúc này”. Tích “Đã kiểm tra” khi xong. Nội dung tự lưu trong trình duyệt; bấm Xuất để lấy file.
Nếu máy không có file video, trang mở YouTube đúng mốc giây; khi đó gõ mốc tay theo dạng phút:giây.</p>
<div id="list"></div></main>
<script>
const DATA = __DATA__;
const KEY = 'cs232_test_review_v1';
let state = JSON.parse(localStorage.getItem(KEY) || '{}');
const picked = {}, missing = {}, redraw = [];
const fmt = s => { s = Math.max(0, Math.round(s)); return Math.floor(s/60) + ':' + String(s%60).padStart(2,'0'); };
const parse = v => { v = String(v).trim(); if (v.includes(':')) { const [m, s] = v.split(':'); return (+m)*60 + (+s); } return +v; };
function cur(q){ const c = state[q.query_id] ||= {query:q.query, query_type:q.query_type, evidence_source:q.evidence_source,
  intervals:q.intervals.map(x=>[...x]), author:'', cross:'', note:'', drop:false};
  if (c.checked && !c.author) c.author = state._author || state._me || ''; delete c.checked;  // older saves
  c.cross ||= ''; c.author ||= ''; return c; }
const same = (a, b) => a.trim().toLowerCase() === b.trim().toLowerCase();
function saveLocal(show){ state._me = me.value; localStorage.setItem(KEY, JSON.stringify(state)); if(show) alert('Đã lưu trong trình duyệt');
  const qs = DATA.queries.map(cur);
  progress.textContent = `${qs.filter(c=>c.author).length}/${qs.length} đã duyệt chính · ${qs.filter(c=>c.cross).length}/${qs.length} đã kiểm tra chéo`; }
function applyFilter(){ const f = filter.value;
  document.querySelectorAll('section.q').forEach(el => { const c = state[el.dataset.qid];
    el.style.display = !f || el.dataset.vid === f || (f === 'todo' && !(c.author && c.cross)) ? '' : 'none'; }); }
function render(){
  me.value = state._me || state._author || '';
  if (filter.options.length === 1){ for (const v of Object.keys(DATA.videos)) filter.add(new Option(v, v)); filter.add(new Option('chưa xong', 'todo')); }
  filter.onchange = applyFilter; me.oninput = () => { saveLocal(); redraw.forEach(f => f()); };
  list.innerHTML = ''; redraw.length = 0;
  for (const q of DATA.queries){
    const v = DATA.videos[q.video_id], c = cur(q);
    const box = document.createElement('section'); box.className = 'q' + (c.author && c.cross ? ' done' : '');
    box.dataset.qid = q.query_id; box.dataset.vid = q.video_id;
    box.innerHTML = `<div><video preload="none" controls src="${picked[q.video_id] || v.src}"></video>
      <div class="row meta" style="margin-top:4px">${v.youtube ? `<a class="yt" href="#">Mở YouTube tại mốc đáp án ↗</a>` : ''}
      <label style="margin:0">· Không phát được? Chọn file ${q.video_id}.mp4 trên máy: <input type="file" accept="video/*" class="pick" style="width:auto"></label></div>
      <div class="thumbs"></div>
      <div class="meta">Lời giảng (${v.asr}) quanh khoảng đáp án, bấm để tua:</div><div class="tr"></div></div>
      <div><div class="meta">${q.query_id} · ${q.video_id} · trang slide ${q.pages.join(', ')}</div>
      ${q.label_note ? `<div class="meta" style="background:#eef4fb;padding:4px 8px;border-radius:5px;margin-top:4px">Claude đề xuất: ${q.label_note}</div>` : ''}
      <label>Câu hỏi</label><textarea class="qt"></textarea>
      <div class="row"><span><label>Kiểu câu</label><select class="ty"><option>keyword</option><option>paraphrase</option></select></span>
      <span><label>Nguồn bằng chứng</label><select class="ev"><option>both</option><option>speech</option><option>slide</option></select></span></div>
      <label>Khoảng đáp án (phút:giây)</label><div class="ivs"></div>
      <button class="add">+ Thêm khoảng</button>
      <label>Ghi chú</label><input type="text" class="nt">
      <div class="row" style="margin-top:8px"><label><input type="checkbox" class="ck"> <span class="ckl"></span></label>
      <label><input type="checkbox" class="dr"> Bỏ câu này</label></div></div>`;
    list.appendChild(box);
    const video = box.querySelector('video'), tr = box.querySelector('.tr'), ivs = box.querySelector('.ivs');
    box.querySelector('.qt').value = c.query; box.querySelector('.ty').value = c.query_type; box.querySelector('.ev').value = c.evidence_source;
    box.querySelector('.nt').value = c.note; box.querySelector('.dr').checked = c.drop;
    const ck = box.querySelector('.ck'), ckl = box.querySelector('.ckl');
    const crossMode = () => c.author && !same(c.author, me.value);
    const drawCk = () => { ck.checked = crossMode() ? !!c.cross : !!c.author;
      ckl.textContent = crossMode() ? `Kiểm tra chéo (câu do ${c.author} duyệt chính)` : 'Đã duyệt chính';
      if (c.cross && !crossMode()) ckl.textContent += ` · ${c.cross} đã kiểm tra chéo`;
      box.classList.toggle('done', !!(c.author && c.cross)); };
    drawCk(); redraw.push(drawCk);
    box.querySelector('.qt').oninput = e => { c.query = e.target.value; saveLocal(); };
    box.querySelector('.ty').onchange = e => { c.query_type = e.target.value; saveLocal(); };
    box.querySelector('.ev').onchange = e => { c.evidence_source = e.target.value; saveLocal(); };
    box.querySelector('.nt').oninput = e => { c.note = e.target.value; saveLocal(); };
    ck.onchange = e => { const name = me.value.trim();
      if (!name){ alert('Điền “Tên bạn” trước đã'); e.target.checked = !e.target.checked; return; }
      if (crossMode()) c.cross = e.target.checked ? name : '';
      else { c.author = e.target.checked ? name : ''; if (!c.author) c.cross = ''; }
      drawCk(); saveLocal(); };
    box.querySelector('.dr').onchange = e => { c.drop = e.target.checked; saveLocal(); };
    const yt = t => `https://www.youtube.com/watch?v=${v.youtube}&t=${Math.max(0, Math.floor(t))}s`;
    const seek = t => {
      if (missing[q.video_id] && v.youtube) { window.open(yt(t), 'yt_' + q.video_id); return; }
      video.currentTime = t;
      const p = video.play();
      if (p) p.catch(err => { if (err.name === 'NotSupportedError' && v.youtube) { missing[q.video_id] = true; window.open(yt(t), 'yt_' + q.video_id); } });
    };
    const ytLink = box.querySelector('.yt');
    if (ytLink) ytLink.onclick = e => { e.preventDefault(); window.open(yt(c.intervals.length ? c.intervals[0][0] : 0), 'yt_' + q.video_id); };
    box.querySelector('.pick').onchange = e => { const f = e.target.files[0]; if (!f) return;
      picked[q.video_id] = URL.createObjectURL(f); missing[q.video_id] = false;
      document.querySelectorAll(`video[data-vid="${q.video_id}"]`).forEach(el => { el.src = picked[q.video_id]; }); };
    video.dataset.vid = q.video_id;
    const lo = Math.min(...c.intervals.map(x=>x[0]), 1e9) - 30, hi = Math.max(...c.intervals.map(x=>x[1]), 0) + 30;
    for (const line of v.transcript.filter(l => l.e >= lo && l.s <= hi)){
      const d = document.createElement('div'); d.innerHTML = `<b>${fmt(line.s)}</b>${line.t.replace(/</g,'&lt;')}`;
      if (c.intervals.some(x => line.s < x[1] && line.e > x[0])) d.className = 'in';
      d.onclick = () => seek(line.s); tr.appendChild(d);
    }
    const thumbs = box.querySelector('.thumbs');
    for (const s of v.states.filter(s => q.pages.includes(s.page))){
      const img = document.createElement('img'); img.src = s.img; img.title = `trang ${s.page}, ${fmt(s.start)}–${fmt(s.end)}`;
      img.onclick = () => seek(s.start); thumbs.appendChild(img);
    }
    const drawIv = () => { ivs.innerHTML = '';
      c.intervals.forEach((x, i) => { const r = document.createElement('div'); r.className = 'iv';
        r.innerHTML = `<button>▶ ${fmt(x[0])}</button><input type="text" value="${fmt(x[0])}"> – <input type="text" value="${fmt(x[1])}">
          <button>đầu = lúc này</button><button>cuối = lúc này</button><button>✕</button>`;
        const [play, a, b, setA, setB, del] = r.querySelectorAll('button, input');
        play.onclick = () => seek(x[0]);
        a.onchange = () => { x[0] = parse(a.value); saveLocal(); }; b.onchange = () => { x[1] = parse(b.value); saveLocal(); };
        setA.onclick = () => { x[0] = Math.floor(video.currentTime); drawIv(); saveLocal(); };
        setB.onclick = () => { x[1] = Math.ceil(video.currentTime); drawIv(); saveLocal(); };
        del.onclick = () => { c.intervals.splice(i, 1); drawIv(); saveLocal(); };
        ivs.appendChild(r); }); };
    drawIv();
    box.querySelector('.add').onclick = () => { const t = Math.floor(video.currentTime); c.intervals.push([t, t + 30]); drawIv(); saveLocal(); };
  }
  saveLocal(); applyFilter();
}
function parseCsv(text){ const rows = []; let row = [], f = '', q = false;
  text = text.replace(/^\uFEFF/, '');
  for (let i = 0; i < text.length; i++){ const ch = text[i];
    if (q){ if (ch === '"' && text[i+1] === '"'){ f += '"'; i++; } else if (ch === '"') q = false; else f += ch; }
    else if (ch === '"') q = true; else if (ch === ','){ row.push(f); f = ''; }
    else if (ch === '\n' || ch === '\r'){ if (ch === '\r' && text[i+1] === '\n') i++; row.push(f); f = ''; if (row.some(x => x !== '')) rows.push(row); row = []; }
    else f += ch; }
  if (f !== '' || row.length){ row.push(f); rows.push(row); }
  const head = rows.shift(); return rows.map(r => Object.fromEntries(head.map((h, i) => [h, r[i]]))); }
importer.onchange = async e => {
  const files = [...e.target.files], csv = files.find(f => f.name.endsWith('.csv')), js = files.find(f => f.name.endsWith('.json'));
  if (!csv || !js){ alert('Chọn cùng lúc cả file .csv và file .json của bạn kia'); return; }
  const rows = parseCsv(await csv.text()), reviews = JSON.parse(await js.text()).reviews || {};
  const byId = {}; for (const r of rows) (byId[r.query_id] ||= []).push(r);
  let n = 0;
  for (const q of DATA.queries){ const rv = reviews[q.query_id]; if (!rv || !(rv.author || rv.dropped)) continue;
    const c = cur(q), r = byId[q.query_id] || [];
    if (r.length){ c.query = r[0].query; c.query_type = r[0].query_type; c.evidence_source = r[0].evidence_source;
      c.intervals = r.map(x => [+x.start_seconds, +x.end_seconds]); }
    c.author = rv.author; c.cross = rv.cross_reviewed ? rv.reviewer : (c.cross && !same(c.cross, rv.author) ? c.cross : '');
    c.note = rv.note || ''; c.drop = !!rv.dropped; n++; }
  saveLocal(); render(); alert(`Đã nhập ${n} câu đã được duyệt từ file của bạn kia.`); e.target.value = ''; };
function download(name, text){ const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(['﻿' + text], {type:'text/plain;charset=utf-8'})); a.download = name; a.click(); }
function exportAll(){
  saveLocal();
  const q = s => '"' + String(s).replace(/"/g, '""') + '"';
  const lines = ['query_id,query,video_id,start_seconds,end_seconds,query_type,evidence_source'], reviews = {};
  const name = me.value.trim(); if (!name){ alert('Điền “Tên bạn” trước khi xuất'); return; }
  for (const item of DATA.queries){ const c = cur(item);
    reviews[item.query_id] = {author: c.author, reviewer: c.cross, human_question_confirmed: !!c.author,
      source_video_verified: !!c.author, cross_reviewed: !!c.author && !!c.cross && !same(c.author, c.cross),
      drafted_by: 'Claude', note: c.note, dropped: c.drop};
    if (c.drop) continue;
    for (const [a, b] of c.intervals) lines.push([item.query_id, q(c.query), item.video_id, a, b, c.query_type, c.evidence_source].join(','));
  }
  const tag = name.replace(/[^\p{L}\p{N}_-]+/gu, '_');
  download(`queries_test_${tag}.csv`, lines.join('\n') + '\n');
  setTimeout(() => download(`queries_test_reviews_${tag}.json`, JSON.stringify({exported_by: name, exported_at: new Date().toISOString(), reviews}, null, 2)), 400);
}
render();
</script></body></html>
"""

if __name__ == "__main__":
    main()
