"""짧은 피드백(JSON) + 상세 검토(Markdown) → HTML. 사용: python fb4html.py <짧은.json> <상세.md> <출력.html>"""
import sys, re, json, html
import markdown
sys.path.insert(0, "C:/Users/PC/Desktop/Smarttax-Wiki/automation")
from board_skin import 글꼴링크
e = html.escape
j = json.load(open(sys.argv[1], encoding="utf-8"))
md = open(sys.argv[2], encoding="utf-8").read()

def b(s):  # **굵게** 만 살린다
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", e(s or ""))

def 절(제목):
    m = re.search(r"^(#{2,3}) " + re.escape(제목) + r".*?$", md, re.M)
    if not m: return ""
    lv = len(m.group(1)); rest = md[m.end():]
    n = re.search(r"^#{2,%d} " % lv, rest, re.M)
    return rest[: n.start()] if n else rest

# ⑥ 상세 검토 근거: 계산 과정은 상세 검토의 «적절했던 부분» 2번과 «판단 불가»에 있으므로 그것을 옮긴다
계산 = ""
m = re.search(r"2\. \*\*중간예납 미고지 사유가.*?(?=\n\d\. \*\*)", md, re.S)
if m: 계산 += "- " + m.group(0)[3:].strip() + "\n"
상세 = "### 신고서 대조와 계산\n" + 계산 + "\n### 확인하지 못한 것과 판단의 한계\n" + 절("판단 불가") + "\n" + 절("원문을 열지 못한 곳") \
     + "\n### 확인한 상담기록과 자료\n" + 절("① 확인한 상담기록과 자료") + "\n### 근거 법령·사내 지식 카드\n" + 절("⑦ 검토에 사용한 근거").split("### 원문을 열지 못한 곳")[0]
상세html = markdown.markdown(상세, extensions=["tables", "sane_lists"])
상세html = re.sub(r"<td>([^<]{1,12})</td>", lambda m: "<td class='nw'>" + m.group(1) + "</td>", 상세html)
상세html = 상세html.replace("<table>", "<div class='tw'><table>").replace("</table>", "</table></div>")

색 = {"확인된 오류": "red", "오류 가능성": "amber", "개선 권장": "blue"}
순 = {"확인된 오류": 0, "오류 가능성": 1, "개선 권장": 2}
개 = j.get("개선", [])
셈 = {k: sum(1 for x in 개 if x["구분"] == k) for k in 색}
항목 = "".join(f"""<div class='fix {색[x['구분']]}'><div class='fh'><span class='tag {색[x['구분']]}'>{e(x['구분'])}</span><b>{e(x['제목'])}</b></div>
<p class='was'><span class='lb'>기존 안내</span>{e(x['기존 안내'])}</p>
<p><span class='lb'>개선 내용</span>{b(x['개선 내용'])}</p>
<div class='say'><span class='lb'>권장 답변</span>«{e(x['권장 답변'])}»</div></div>""" for x in 개)
잘 = "".join(f"<li>{b(t)}</li>" for t in j.get("잘한 부분", [])[:3])
후 = "".join(f"<li class='{'urgent' if t.get('시급') else ''}'>{'<span class=\"tag red\">시급</span>' if t.get('시급') else ''}{b(t['일'])} <span class='due'>{e(t.get('기한',''))}</span></li>" for t in j.get("후속 조치", []))
요약칩 = "".join(f"<span class='tag {색[k]}'>{k} {셈[k]}건</span>" for k in 색 if 셈[k]) or "<span class='tag ok'>특별한 문제 없음</span>"

CSS = """*{box-sizing:border-box}
body{overflow-wrap:anywhere;font-family:'Pretendard Variable',Pretendard,'Malgun Gothic',sans-serif;font-size:15px;line-height:1.65;color:#222;margin:0;background:#f5f7fa}
header{background:#1f3b63;color:#fff;padding:20px 16px}.wrap{max-width:860px;margin:0 auto;padding:0 16px 40px}header .wrap{padding-bottom:0}
h1{font-size:22px;margin:0;word-break:keep-all}.meta{font-size:13px;color:#dfe7f2;margin-top:4px}.sum{margin:10px 0 0;font-size:15px;color:#fff}
.sec{background:#fff;border-radius:10px;padding:16px 20px;margin-top:14px;box-shadow:0 1px 3px rgba(0,0,0,.08)}
h2{font-size:18px;color:#1f3b63;margin:0 0 10px;word-break:keep-all}h2 .n{color:#2a78d6;margin-right:6px}
.verdict{font-size:15px;border-left:5px solid #2a78d6;padding:4px 0 4px 12px;margin:0}
.tag{display:inline-block;white-space:nowrap;font-size:13px;font-weight:700;border-radius:999px;padding:1px 10px;margin-right:6px}
.tag.red{background:#fdecec;color:#a12a2a}.tag.amber{background:#fff1e0;color:#9a4a00}.tag.blue{background:#eef3f9;color:#1c5cab}.tag.ok{background:#e8f5e8;color:#136c13}
.fix{border:1px solid #e3e8ef;border-left-width:6px;border-radius:8px;padding:12px 14px;margin:10px 0}
.fix.red{border-left-color:#c0392b}.fix.amber{border-left-color:#e07a00}.fix.blue{border-left-color:#2a78d6}
.fh{margin-bottom:6px}.fh b{font-size:15px}.lb{display:inline-block;font-size:13px;font-weight:700;color:#1f3b63;margin-right:8px;min-width:64px}
.was{color:#555;background:#f3f4f6;border-radius:6px;padding:6px 10px}.say{background:#e8f5e8;border-radius:6px;padding:8px 10px;margin-top:6px}
p{margin:6px 0}ul{margin:4px 0;padding-left:20px}li{margin:4px 0}strong{color:#1f3b63}
li.urgent{font-weight:600}.due{font-size:13px;color:#555;white-space:nowrap}
details.deep{background:#fff;border-radius:10px;padding:14px 20px;margin-top:14px;box-shadow:0 1px 3px rgba(0,0,0,.08)}
details.deep>summary{cursor:pointer;font-size:18px;font-weight:700;color:#1f3b63}details.deep h3{font-size:15px;color:#1f3b63;margin:16px 0 6px;border-bottom:1px solid #e3e8ef;padding-bottom:4px}
.deep{font-size:14px}.tw{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:13px}th{background:#eef3f9;color:#1f3b63;text-align:left;padding:6px 8px;white-space:nowrap}td{border-top:1px solid #e3e8ef;padding:6px 8px;vertical-align:top}td.nw{white-space:nowrap}
@media (max-width:640px){.sec,details.deep{padding:14px}.lb{display:block}table,tbody,tr,td{display:block;width:100%}tr:first-child{display:none}tr{border-top:1px solid #e3e8ef;padding:6px 0}td{border:none;padding:2px 0}td.nw{white-space:normal}}"""

doc = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{글꼴링크}<title>{e(j['거래처'])} 상담 피드백</title><style>{CSS}</style></head><body>
<header><div class="wrap"><h1>{e(j['거래처'])} 상담 피드백</h1><div class="meta">{e(j['상담일'])} · {e(j['주제'])}</div><p class="sum">{e(j['요약'])}</p></div></header>
<main class="wrap">
<section class="sec"><h2><span class="n">②</span>종합 평가</h2><p class="verdict">{b(j['종합 평가'])}</p><p>{요약칩}</p></section>
{f'<section class="sec"><h2><span class="n">③</span>개선할 부분</h2>{항목}</section>' if 개 else ''}
<section class="sec"><h2><span class="n">④</span>잘한 부분</h2><ul>{잘}</ul></section>
{f'<section class="sec"><h2><span class="n">⑤</span>후속 조치</h2><ul>{후}</ul></section>' if j.get('후속 조치') else ''}
<details class="deep"><summary>⑥ 상세 검토 근거 (눌러서 펼치기)</summary>{상세html}</details>
</main></body></html>"""
open(sys.argv[3], "w", encoding="utf-8").write(doc)
# 본문 글자 수(①~⑤, ⑥ 제외)
본문 = re.sub(r"<[^>]+>", "", doc.split("<details")[0].split("<body>")[1])
print("본문 글자", len(re.sub(r"\s+", " ", 본문)))
