import os, re, json, sqlite3, collections, datetime as dt, sys
S = sys.argv[1]; 나 = ("강민지", "강*지"); 시작, 끝 = "2026-10-01", "2026-11-25"
N = "//SmarttaxNAS/스마트세무법인 Network Storage/12. 유플러스 통화 녹취/_상담원장"
번호거래처 = collections.defaultdict(collections.Counter); 업체방 = collections.defaultdict(set)
for 줄 in open(N + "/접점지도_미러/내용대장.jsonl", encoding="utf-8"):
    if not 줄.strip(): continue
    r = json.loads(줄); c = str(r.get("거래처코드") or "").strip()
    if not c: continue
    for g in r.get("원본가리킴") or []:
        if g.startswith("call:"): 번호거래처[g[5:]][c] += 1
        elif g.startswith("kakao:"): 업체방[c].add(g[6:])
밑 = N + "/전사"; p = os.path.join(밑, [d for d in os.listdir(밑) if d.endswith("강민지")][0])
통화 = []  # (때, 번호, 파일)
for n in os.listdir(p):
    m = re.match(r"^\d+-(\d+)_(\d{14})", n)
    if m:
        때 = dt.datetime.strptime(m.group(2), "%Y%m%d%H%M%S")
        if 시작 <= 때.date().isoformat() <= 끝: 통화.append((때, m.group(1), n))
때번호 = {f"{t:%m-%d %H:%M}": num for t, num, _ in 통화}
묶 = {x["묶음"]: x for x in json.load(open(S + "/bundles_week.json", encoding="utf-8"))}
con = sqlite3.connect(f"file:{S}/kakao.db?mode=ro", uri=True)
정본 = json.load(open("//SmarttaxNAS/스마트세무법인 Network Storage/거래처정본/거래처정본_v4.json", encoding="utf-8"))
모둠 = {"G1": [1, 5, 6], "G2": [2], "G3": [3], "G4": [4], "G5": [7], "G6": [8], "G7": [10]}
for g, ns in 모둠.items():
    코드, 번호 = set(), set()
    for n in ns:
        b = 묶[n]
        if b["열쇠"].startswith("업체:"): 코드.add(b["열쇠"][3:])
        for t in re.findall(r"\[(\d\d-\d\d \d\d:\d\d)\] 통화", b["글"]):
            if t in 때번호: 번호.add(때번호[t])
    for num in list(번호):
        cs = 번호거래처.get(num, {})
        if len(cs) <= 2: 코드.update(cs)
    대상번호 = set(번호) | {num for num, cs in 번호거래처.items() if len(cs) <= 2 and set(cs) & 코드}
    ev = []
    for t, num, fn in 통화:
        if num in 대상번호:
            d = json.load(open(os.path.join(p, fn), encoding="utf-8")); s = round(d.get("duration_sec") or 0)
            ev.append((t, f"[{t:%m-%d %H:%M}] 통화 {s}초" + (" (1분 미만 · 본문 생략)" if s < 60 else f": {d.get('text') or ''}")))
    방 = set().union(*[업체방.get(c, set()) for c in 코드]) if 코드 else set()
    for r in 방:
        for send_at, out, mgr, ty, msg in con.execute("select send_at, is_outgoing, manager_name, type, message from message where chat_id=? and send_date between ? and ? and is_deleted=0 order by send_at", (int(r), 시작, 끝)):
            t = dt.datetime.fromtimestamp(send_at / 1000); 화 = "고객" if not out else ("나" if mgr in 나 else "다른 직원")
            ev.append((t, f"[{t:%m-%d %H:%M}] 카카오·{화}: " + (msg if ty == 1 else f"[첨부·종류{ty}] {(msg or '')[:80]}")))
    ev.sort(key=lambda x: x[0])
    넓 = "\n".join(x[1] for x in ev)
    out = {"거래처": [{"코드": c, "상호": ((정본["거래처"].get(c) or {}).get("상호") or (정본["거래처"].get(c) or {}).get("이름") or "확인 못 함")} for c in sorted(코드)], "대상 묶음": [{"묶음": n, "글": 묶[n]["글"]} for n in ns], "넓힌 기록 범위": f"{시작}~{끝} · 같은 거래처(전화번호·카카오 방 기준) · 강민지 주임 통화 전체와 그 거래처 카카오 방 전체", "넓힌 기록": 넓}
    json.dump(out, open(f"{S}/fb2_in_{g}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(g, out["거래처"], "코드", len(코드), "번호", len(대상번호), "방", len(방), "기록 줄", len(ev), "글자", len(넓))
