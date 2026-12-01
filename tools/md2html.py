"""재검토 보고서(Markdown) → 회사 디자인 기준 HTML. 사용: python md2html.py <입력.md> <출력.html>"""
import sys, re, html
import markdown
sys.path.insert(0, "C:/Users/PC/Desktop/Smarttax-Wiki/automation")
from board_skin import 글꼴링크

src, out = sys.argv[1], sys.argv[2]
md = open(src, encoding="utf-8").read()
제목 = re.search(r"^#\s+(.+)$", md, re.M)
제목 = 제목.group(1).strip() if 제목 else "상담 재검토"
body = markdown.markdown(md, extensions=["tables", "sane_lists"])

# h1 과 그 아래 첫 문단은 머리 띠로 옮긴다
h1 = re.search(r"<h1>(.*?)</h1>\s*(<p>.*?</p>)?", body, re.S)
머리글 = h1.group(1) if h1 else html.escape(제목)
부제 = re.sub(r"</?p>", "", h1.group(2)) if h1 and h1.group(2) else ""
if h1: body = body[h1.end():]

# h2 마다 절 카드로 감싼다
조각 = re.split(r"(?=<h2>)", body)
절 = []
for c in 조각:
    if not c.strip(): continue
    cls = "sec"
    if "<h2>핵심 요약" in c: cls += " summary"
    절.append(f"<section class='{cls}'>{c}</section>")
body = "".join(절)

# ④ 네 구분 꼬리표
꼬 = {"확인된 오류": "red", "오류 가능성": "amber", "개선 권장": "blue", "판단 불가": "gray"}
def h3(m):
    t = m.group(1)
    for k, v in 꼬.items():
        if t.strip().startswith(k) or re.match(r"^[A-D][\.\s]", t.strip()) and k in t:
            return f"<h3 class='kind {v}'>{t}</h3>"
    return m.group(0)
body = re.sub(r"<h3>(.*?)</h3>", h3, body)
# 짧은칸: 12자 이하의 칸은 한 줄을 지킨다
body = re.sub(r"<td>([^<]{1,12})</td>", lambda m: "<td class='nw'>" + m.group(1) + "</td>", body)
body = body.replace("<table>", "<div class='tw'><table>").replace("</table>", "</table></div>")

CSS = """*{box-sizing:border-box}
body{overflow-wrap:anywhere;font-family:'Pretendard Variable',Pretendard,'Malgun Gothic',sans-serif;font-size:15px;line-height:1.7;color:#222;margin:0;background:#f5f7fa}
header{background:#1f3b63;color:#fff;padding:24px 16px}
.wrap{max-width:920px;margin:0 auto;padding:0 16px 40px}header .wrap{padding-bottom:0}
h1{font-size:22px;margin:0 0 6px;word-break:keep-all}header p{margin:0;font-size:13px;color:#dfe7f2}
.sec{background:#fff;border-radius:10px;padding:18px 22px;margin-top:16px;box-shadow:0 1px 3px rgba(0,0,0,.08)}
.sec.summary{border-left:6px solid #2a78d6;background:#fbfdff}
h2{font-size:18px;color:#1f3b63;margin:0 0 10px;word-break:keep-all}
h3{font-size:15px;color:#1f3b63;margin:18px 0 6px;padding-bottom:4px;border-bottom:1px solid #e3e8ef}
h3.kind{border:none;display:inline-block;border-radius:6px;padding:2px 12px;margin-top:20px}
h3.red{background:#fdecec;color:#a12a2a}h3.amber{background:#fff4dc;color:#8a5a00}h3.blue{background:#eef3f9;color:#1c5cab}h3.gray{background:#eceff3;color:#3d4653}
ul,ol{padding-left:22px;margin:6px 0}li{margin:3px 0}p{margin:8px 0}
blockquote{margin:10px 0;background:#e8f5e8;border-left:4px solid #136c13;border-radius:6px;padding:8px 16px}blockquote p{margin:4px 0}
.tw{overflow-x:auto;margin:8px 0}table{width:100%;border-collapse:collapse;font-size:13px}
th{background:#eef3f9;color:#1f3b63;text-align:left;padding:8px;white-space:nowrap}td{border-top:1px solid #e3e8ef;padding:8px;vertical-align:top}
td.nw{white-space:nowrap}strong{color:#1f3b63}a{color:#1c5cab}
.foot{font-size:13px;color:#555;margin-top:16px}
@media (max-width:640px){.sec{padding:14px}table,thead,tbody,tr,td{display:block;width:100%}thead,tr:first-child th{display:none}tr{border-top:1px solid #e3e8ef;padding:6px 0}td{border:none;padding:2px 0}th{white-space:normal}}"""

doc = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{글꼴링크}
<title>{html.escape(re.sub('<[^>]+>', '', 제목))}</title><style>{CSS}</style></head>
<body><header><div class="wrap"><h1>{머리글}</h1><p>{부제}</p></div></header>
<main class="wrap">{body}<p class="foot">이 보고서는 통화 전사, 카카오 대화, 회사 내부 자료를 읽기만 해서 만든 학습용 자료입니다. 통화 전사는 음성을 자동으로 글로 옮긴 것이라 «전사 오류 의심»으로 적은 곳은 녹음으로 확인해 주십시오.</p></main></body></html>"""
open(out, "w", encoding="utf-8").write(doc)
print("저장", out, len(doc))
