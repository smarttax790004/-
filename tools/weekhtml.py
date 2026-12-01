import json, sys, html
S = sys.argv[1]; e = html.escape
j = [json.loads(l) for l in open(S + "/wjudge.jsonl", encoding="utf-8") if l.strip()]
순 = {"추천": 0, "보류": 1, "제외": 2}; j.sort(key=lambda r: (순[r["추천"]], r["묶음"]))
def 카드(r):
    표시 = []
    if r.get("진행중일수있음"): 표시.append("진행 중일 수 있음")
    if r.get("화자불확실"): 표시.append("화자 불확실")
    if r["갈래"] == "준법·불이익 위험": 표시.append("준법·불이익 위험")
    배지 = "".join(f"<span class='b'>{x}</span>" for x in 표시)
    기간 = r["시작"] if r["시작"] == r["끝"] else f"{r['시작']} ~ {r['끝']}"
    체 = "" if r["추천"] == "제외" else f"<label class='pick'><input type='checkbox' data-n='{r['묶음']}'> 피드백 받기</label>"
    줄 = [f"<div class='card {r['추천']}'><div class='top'><b>묶음 {r['묶음']}</b> · {r['추천']} · {기간} · 통화 {r['통화수']} · 카카오 {r['카카오수']} · 상대 {e(r.get('상대',''))} {배지}{체}</div>",
          f"<div class='s'>{e(r['한줄요지'])}</div>", f"<div><small>{e(r['유형'])} · {e(r['세목'])} · {e(r['갈래'])}</small></div>",
          f"<p><b>판정 사유</b> {e(r['사유'])}</p>"]
    if r.get("근거문장"): 줄.append(f"<p><b>근거 문장</b> <q>{e(r['근거문장'])}</q></p>")
    if r.get("카카오가 바꾼 점"): 줄.append(f"<p><b>카카오가 바꾼 점</b> {e(r['카카오가 바꾼 점'])}</p>")
    if r.get("확인할점"): 줄.append(f"<p><b>확인할 점</b> {e(r['확인할점'])}</p>")
    if r.get("피드백에서 볼 것"): 줄.append(f"<p><b>피드백에서 볼 것</b> {e(r['피드백에서 볼 것'])}</p>")
    if r["추천"] != "제외": 줄.append(f"<input class='memo' data-n='{r['묶음']}' placeholder='궁금한 점이나 메모(선택)'>")
    return "".join(줄) + "</div>"
위 = "".join(카드(r) for r in j if r["추천"] != "제외")
아래 = "".join(카드(r) for r in j if r["추천"] == "제외")
n = {k: sum(1 for r in j if r["추천"] == k) for k in 순}
doc = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>주간 피드백 후보 2026-11-18~11-24</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;max-width:900px;margin:24px auto;padding:0 16px;color:#222;line-height:1.6}}
.card{{border:1px solid #ccd;border-radius:8px;padding:12px 16px;margin:12px 0}}.추천{{border-left:6px solid #2e8b57}}.보류{{border-left:6px solid #d9a400}}.제외{{border-left:6px solid #aaa;background:#fafafa}}
.top{{font-size:14px}}.s{{font-size:16px;margin:6px 0}}.b{{display:inline-block;background:#fde8e8;color:#a33;border-radius:4px;padding:0 6px;margin-left:4px;font-size:12px}}
.pick{{float:right;font-weight:bold;color:#1d4e89}}.memo{{width:100%;box-sizing:border-box;padding:6px;margin-top:4px}}p{{margin:6px 0}}q{{color:#444}}
#out{{width:100%;height:110px;box-sizing:border-box}}button{{padding:8px 14px;font-size:15px}}.bar{{position:sticky;bottom:0;background:#fff;border-top:2px solid #33475b;padding:10px 0}}</style></head><body>
<h2>주간 피드백 후보 — 2026년 11월 18일 ~ 11월 24일</h2>
<p>강민지 주임 본인의 지난주 통화와 카카오 상담을 거래처별로 묶어 AI가 판정했습니다. 상담 묶음 12개 가운데 추천 {n['추천']}개, 보류 {n['보류']}개, 제외 {n['제외']}개입니다.</p>
<p>피드백을 받고 싶은 묶음에 체크하고, 필요하면 메모를 적은 뒤 맨 아래 [선택 목록 만들기]를 누르십시오. 만들어진 글을 복사해서 Claude 터미널에 붙여 넣으시면 고르신 묶음만 상세 피드백을 드립니다.</p>
<p><small>AI 판정은 세법 정답을 확정한 것이 아닙니다. 통화는 화자 구분이 없어서 «화자 불확실» 표시가 있는 묶음은 누가 한 말인지 확인이 필요합니다. «진행 중일 수 있음»은 11월 23일 이후 연락이라 상담이 이어질 수 있다는 뜻입니다. 상호·이름·전화번호·금액은 ○○으로 가렸습니다.</small></p>
<h3>추천·보류</h3>{위}
<details><summary>제외된 묶음 {n['제외']}개 보기</summary>{아래}</details>
<div class="bar"><button onclick="mk()">선택 목록 만들기</button> <button onclick="cp()">복사</button><span id="msg" style="margin-left:8px;color:#1d4e89"></span><textarea id="out" readonly></textarea></div>
<script>
var NL = String.fromCharCode(10);
function mk(){{
  var s = Array.prototype.map.call(document.querySelectorAll('input[type=checkbox]:checked'), function(c){{return c.getAttribute('data-n');}});
  var t = '주간 피드백 요청 (2026-11-18~11-24)' + NL + '고른 묶음: ' + (s.length ? s.join(', ') : '없음');
  Array.prototype.forEach.call(document.querySelectorAll('.memo'), function(m){{ if (m.value.trim()) t += NL + '묶음 ' + m.getAttribute('data-n') + ' 메모: ' + m.value.trim(); }});
  document.getElementById('out').value = t;
  return t;
}}
function cp(){{
  var t = mk(); var o = document.getElementById('out'); o.focus(); o.select();
  var ok = false; try {{ ok = document.execCommand('copy'); }} catch (e) {{}}
  if (!ok && navigator.clipboard) {{ navigator.clipboard.writeText(t).then(function(){{ msg('복사했습니다. 터미널에 붙여 넣어 주십시오.'); }}, function(){{ msg('자동 복사가 막혔습니다. 아래 칸의 글을 직접 선택해 복사해 주십시오.'); }}); return; }}
  msg(ok ? '복사했습니다. 터미널에 붙여 넣어 주십시오.' : '자동 복사가 막혔습니다. 아래 칸의 글을 직접 선택해 복사해 주십시오.');
}}
function msg(x){{ document.getElementById('msg').textContent = x; }}
</script></body></html>"""
out = "//SmarttaxNAS/스마트세무법인 Network Storage/6. 임시 공유용/강민지/1-1. 테스트/주간피드백후보_20261118-1124.html"
open(out, "w", encoding="utf-8").write(doc); print("저장", n)
