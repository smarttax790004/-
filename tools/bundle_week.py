import os, re, json, sqlite3, collections, datetime as dt, sys
S = sys.argv[1]; 나 = "강민지"; 시작, 끝 = sys.argv[2], sys.argv[3]; 대상시작 = sys.argv[4]
N = "//SmarttaxNAS/스마트세무법인 Network Storage/12. 유플러스 통화 녹취/_상담원장"
번호거래처 = collections.defaultdict(collections.Counter); 방거래처 = {}
for 줄 in open(N + "/접점지도_미러/내용대장.jsonl", encoding="utf-8"):
    if not 줄.strip(): continue
    r = json.loads(줄)
    if not str(r.get("거래처코드") or "").strip(): continue
    for g in r.get("원본가리킴") or []:
        if g.startswith("call:"): 번호거래처[g[5:]][r["거래처코드"]] += 1
        elif g.startswith("kakao:"): 방거래처[g[6:]] = r["거래처코드"]
사건 = collections.defaultdict(list)   # 열쇠 -> [(시각, 종류, 화자, 글, 초)]
# 통화
밑 = N + "/전사"; p = os.path.join(밑, [d for d in os.listdir(밑) if d.endswith(나)][0])
못이은통화 = 0
for n in os.listdir(p):
    m = re.match(r"^\d+-(\d+)_(\d{14})", n)
    if not m: continue
    k = m.group(2); 때 = dt.datetime.strptime(k, "%Y%m%d%H%M%S")
    if not (시작 <= 때.date().isoformat() <= 끝): continue
    t = json.load(open(os.path.join(p, n), encoding="utf-8"))
    후 = 번호거래처.get(m.group(1))
    열쇠 = "업체:" + 후.most_common(1)[0][0] if 후 else "번호:" + m.group(1)[-4:]
    if not 후: 못이은통화 += 1
    사건[열쇠].append((때, "통화", "", t.get("text") or "", round(t.get("duration_sec") or 0)))
# 카카오: 기간 안에 내가 보낸 메시지가 있는 방
con = sqlite3.connect(f"file:{S}/kakao.db?mode=ro", uri=True)
방들 = [r[0] for r in con.execute("select distinct chat_id from message where manager_name in (?, ?) and send_date between ? and ?", (나, "강*지", 시작, 끝))]
for 방 in 방들:
    열쇠 = "업체:" + 방거래처[str(방)] if str(방) in 방거래처 else "방:" + str(방)[-4:]
    for send_at, out, mgr, ty, msg in con.execute("select send_at, is_outgoing, manager_name, type, message from message where chat_id=? and send_date between ? and ? and is_deleted=0 order by send_at", (방, 시작, 끝)):
        때 = dt.datetime.fromtimestamp(send_at / 1000)
        화자 = "고객" if not out else ("나" if mgr in (나, "강*지") else "다른 직원")
        글 = msg or ""
        if ty != 1: 글 = f"[첨부·종류{ty}] {글[:80]}"
        사건[열쇠].append((때, "카카오", 화자, 글, None, 방))
# 통화가 있는 업체의 카카오 방도 포함(내가 안 보냈어도)
업체방 = collections.defaultdict(set)
for 방, 코드 in 방거래처.items(): 업체방[코드].add(방)
for 열쇠 in list(사건):
    if not 열쇠.startswith("업체:"): continue
    for 방 in 업체방.get(열쇠[3:], ()):
        if int(방) in 방들: continue
        for send_at, out, mgr, ty, msg in con.execute("select send_at, is_outgoing, manager_name, type, message from message where chat_id=? and send_date between ? and ? and is_deleted=0 order by send_at", (방, 시작, 끝)):
            때 = dt.datetime.fromtimestamp(send_at / 1000)
            사건[열쇠].append((때, "카카오", "고객" if not out else ("나" if mgr in (나, "강*지") else "다른 직원"), msg if ty == 1 else f"[첨부·종류{ty}] {(msg or '')[:80]}", None, 방))
# 묶기: 2일 넘게 비면 나눔
묶음 = []
for 열쇠, ev in 사건.items():
    ev.sort(key=lambda x: x[0]); 현재 = []
    for e in ev:
        if 현재 and (e[0] - 현재[-1][0]).total_seconds() > 2 * 86400:
            묶음.append((열쇠, 현재)); 현재 = []
        현재.append(e)
    if 현재: 묶음.append((열쇠, 현재))
# 내가 참여한 묶음만(내 통화 또는 내 카카오), 그리고 1분 미만 통화만·짧은 인사만 있는 묶음 거르기
결과 = []; 통 = collections.Counter()
for 열쇠, ev in 묶음:
    if f"{ev[-1][0]:%Y-%m-%d}" < 대상시작: 통["지난주 이전에 끝남"] += 1; continue
    나참여 = any(e[1] == "통화" for e in ev) or any(e[2] == "나" for e in ev)
    if not 나참여: 통["내가 참여 안 함"] += 1; continue
    긴통화 = [e for e in ev if e[1] == "통화" and e[4] >= 60]
    카글 = sum(len(e[3]) for e in ev if e[1] == "카카오" and not e[3].startswith("[첨부"))
    if not 긴통화 and 카글 < 150: 통["짧은 것만(1분 미만 통화·카카오 150자 미만)"] += 1; continue
    줄 = []
    for e in ev:
        if e[1] == "통화":
            줄.append(f"[{e[0]:%m-%d %H:%M}] 통화 {e[4]}초" + (" (1분 미만 · 본문 생략)" if e[4] < 60 else f": {e[3]}"))
        else:
            줄.append(f"[{e[0]:%m-%d %H:%M}] 카카오·{e[2]}: {e[3]}")
    결과.append({"묶음": len(결과) + 1, "열쇠": 열쇠, "시작": f"{ev[0][0]:%Y-%m-%d}", "끝": f"{ev[-1][0]:%Y-%m-%d}",
               "통화수": sum(1 for e in ev if e[1] == "통화"), "카카오수": sum(1 for e in ev if e[1] == "카카오"), "카카오방수": len({e[5] for e in ev if e[1] == "카카오"}), "진행중일수있음": f"{ev[-1][0]:%Y-%m-%d}" >= "2026-11-23", "글": "\n".join(줄)})
    통["판정 대상"] += 1
json.dump(결과, open(S + "/bundles_week.json", "w", encoding="utf-8"), ensure_ascii=False)
print("묶음 전체", len(묶음), dict(통), "못 이은 통화", 못이은통화, "내 카카오 방", len(방들))
print("구성", collections.Counter(("통화+카카오" if b["통화수"] and b["카카오수"] else "통화만" if b["통화수"] else "카카오만") for b in 결과))
print("총 글자", sum(len(b["글"]) for b in 결과), "최장", max(len(b["글"]) for b in 결과))
