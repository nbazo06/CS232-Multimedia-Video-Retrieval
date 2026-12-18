"""Blind listening page for the 20-second ASR review clips, and import of its export.

  build:  python src/build_listening_review.py            -> results/asr/listening.html
  import: python src/build_listening_review.py --import nghe_chep_A.csv nghe_chep_B.csv

The page never shows any ASR text, so the typed reference is not anchored to one model
(v01/v02 were reviewed by correcting Whisper small output, which favours small).
Import fills verified_text/reviewer/notes in results/asr/vXX_review.csv; status becomes
passed when the typed text equals asr_text after WER normalisation, otherwise has_errors.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import sys

from asr_wer import normalize

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "results/asr"
FIELDS = ["review_id", "video_id", "start_seconds", "end_seconds", "audio_path", "asr_text",
          "verified_text", "timestamp_ok", "status", "reviewer", "notes"]


def read(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def build() -> None:
    clips = []
    for path in sorted(FOLDER.glob("v[0-9][0-9]_review.csv")):
        for row in read(path):
            if row["status"] == "pending_listening" and (ROOT / row["audio_path"]).exists():
                clips.append({"id": row["review_id"], "video": row["video_id"], "start": float(row["start_seconds"]),
                              "src": Path(row["audio_path"]).relative_to("results/asr").as_posix()})
    page = TEMPLATE.replace("__DATA__", json.dumps(clips, ensure_ascii=False))
    (FOLDER / "listening.html").write_text(page, encoding="utf-8")
    print(f"Wrote {FOLDER / 'listening.html'}: {len(clips)} clips from {sorted({c['video'] for c in clips})}")


def import_exports(paths: list[Path]) -> None:
    typed = {}
    for path in paths:
        for row in read(path):
            if row["verified_text"].strip():
                typed[row["review_id"]] = row
    changed, found = 0, set()
    for path in sorted(FOLDER.glob("v[0-9][0-9]_review.csv")):
        rows = read(path)
        touched = False
        for row in rows:
            new = typed.get(row["review_id"])
            if not new:
                continue
            if row["status"] != "pending_listening":
                raise SystemExit(f"{row['review_id']} was already reviewed; refusing to overwrite")
            row["verified_text"] = new["verified_text"].strip()
            row["reviewer"] = new["reviewer"].strip()
            row["notes"] = ("nghe chép không xem chữ ASR. " + new.get("notes", "")).strip()
            row["status"] = "passed" if normalize(row["verified_text"]) == normalize(row["asr_text"]) else "has_errors"
            touched = True
            found.add(row["review_id"])
            changed += 1
        if touched:
            with path.open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=FIELDS)
                writer.writeheader()
                writer.writerows(rows)
    print(f"Imported {changed} clips; ids not found in review CSVs: {sorted(set(typed) - found) or 'none'}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--import", dest="imports", nargs="+", type=Path, help="CSV files exported by listening.html")
    args = parser.parse_args()
    import_exports(args.imports) if args.imports else build()


TEMPLATE = r"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><title>Nghe chép đoạn ASR</title>
<style>
body{font:15px/1.5 system-ui,sans-serif;margin:0;background:#f4f6f9;color:#1b2430}
header{position:sticky;top:0;background:#fff;border-bottom:1px solid #d6dce4;padding:12px 24px;display:flex;gap:14px;align-items:center;flex-wrap:wrap;z-index:2}
header h1{font-size:18px;margin:0 12px 0 0}
main{max-width:900px;margin:0 auto;padding:12px 24px}
section{background:#fff;border:1px solid #d6dce4;border-radius:10px;padding:14px 16px;margin:14px 0}
section.done{box-shadow:inset 4px 0 0 #2e8b57}
h2{font-size:15px;margin:0 0 8px}
audio{width:100%}
textarea{width:100%;box-sizing:border-box;min-height:90px;font:inherit;padding:8px;border:1px solid #c3ccd6;border-radius:6px;margin-top:8px}
input[type=text]{font:inherit;padding:5px;border:1px solid #c3ccd6;border-radius:5px}
button{font:inherit;font-size:13px;padding:5px 10px;border:1px solid #9fb0c2;background:#fff;border-radius:5px;cursor:pointer}
button.primary{background:#1856a0;color:#fff;border-color:#1856a0}
.meta{color:#5a6b7d;font-size:13px}
</style></head><body>
<header><h1>Nghe chép đoạn ASR</h1>
<span>Tên người nghe <input id="who" type="text" style="width:110px"></span>
<span>Bài <select id="pick"></select></span>
<span id="progress" class="meta"></span>
<button class="primary" onclick="exportCsv()">Xuất CSV</button></header>
<main>
<p class="meta">Nghe mỗi đoạn 20 giây và gõ lại <b>đúng những gì thầy nói</b>, kể cả từ đệm như "thì", "cái", "à". Từ tiếng Anh viết đúng chính tả tiếng Anh (multimedia, machine learning). Không cần dấu câu. Chỗ nghe không ra thì gõ <b>[?]</b>. Đoạn bị cắt giữa chừng thì chép cả từ dở nếu nghe được. Trang tự lưu trong trình duyệt; xong bấm "Xuất CSV" và gửi file đó cho Claude.</p>
<div id="list"></div></main>
<script>
const CLIPS = __DATA__;
const KEY = 'cs232_listening_v1';
let st = JSON.parse(localStorage.getItem(KEY) || '{}');
const save = () => { st._who = who.value; localStorage.setItem(KEY, JSON.stringify(st));
  progress.textContent = CLIPS.filter(c => (st[c.id]?.text || '').trim()).length + '/' + CLIPS.length + ' đoạn đã chép'; };
const videos = [...new Set(CLIPS.map(c => c.video))];
pick.innerHTML = '<option value="">Tất cả</option>' + videos.map(v => `<option>${v}</option>`).join('');
pick.onchange = render; who.value = st._who || ''; who.oninput = save;
function render(){
  list.innerHTML = '';
  for (const c of CLIPS.filter(c => !pick.value || c.video === pick.value)){
    const s = st[c.id] ||= {text:'', note:''};
    const m = Math.floor(c.start/60), sec = String(Math.round(c.start%60)).padStart(2,'0');
    const box = document.createElement('section'); if (s.text.trim()) box.className = 'done';
    box.innerHTML = `<h2>${c.id} <span class="meta">· ${c.video} · từ ${m}:${sec}</span></h2>
      <audio controls preload="none" src="${c.src}"></audio>
      <textarea placeholder="Gõ lại lời thầy nói trong đoạn này"></textarea>
      <div class="meta">Ghi chú <input type="text" style="width:70%" placeholder="ví dụ: tiếng ồn, nói nhanh"></div>`;
    const [ta, nt] = box.querySelectorAll('textarea, input');
    ta.value = s.text; nt.value = s.note;
    ta.oninput = () => { s.text = ta.value; box.className = s.text.trim() ? 'done' : ''; save(); };
    nt.oninput = () => { s.note = nt.value; save(); };
    list.appendChild(box);
  }
  save();
}
function exportCsv(){
  if (!who.value.trim()) { alert('Điền tên người nghe trước'); return; }
  const q = v => '"' + String(v).replace(/"/g, '""') + '"';
  const rows = ['review_id,verified_text,reviewer,notes'];
  for (const c of CLIPS){ const s = st[c.id]; if (s && s.text.trim()) rows.push([c.id, q(s.text.trim()), q(who.value.trim()), q(s.note)].join(',')); }
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob(['﻿' + rows.join('\n') + '\n'], {type:'text/csv;charset=utf-8'}));
  a.download = 'nghe_chep_' + who.value.trim().replace(/[^\p{L}\p{N}_-]+/gu, '_') + '.csv'; a.click();
}
render();
</script></body></html>
"""

if __name__ == "__main__":
    main()
