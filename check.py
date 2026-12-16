import os, json, time, requests

TEAM = os.environ["TEAM"]
TOPIC = os.environ["NTFY_TOPIC"]
URL = "https://www.tazkarti.com/data/matches-list-json.json"
STATE = "seen.json"


def notify(msg):
    requests.post(
        f"https://ntfy.sh/{TOPIC}",
        data=msg.encode("utf-8"),
        headers={"Title": "Tazkarti", "Priority": "5", "Tags": "rotating_light"},
        timeout=15,
    )


first_run = not os.path.exists(STATE)
seen = set() if first_run else set(json.load(open(STATE)))

r = requests.get(
    f"{URL}?_={int(time.time() * 1000)}",
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=20,
)
r.raise_for_status()
matches = r.json()

for m in matches:
    mid = str(m.get("matchId"))
    if mid in seen:
        continue
    seen.add(mid)
    if first_run:
        continue
    names = [m.get("teamName1"), m.get("teamNameAr1"), m.get("teamName2"), m.get("teamNameAr2")]
    if any(n and TEAM.lower() in n.lower() for n in names):
        notify(f"ماتش جديد: {m.get('teamNameAr1')} ضد {m.get('teamNameAr2')}\n{m.get('stadiumNameAr')}")

json.dump(sorted(seen), open(STATE, "w"))
print(f"checked {len(matches)} matches, first_run={first_run}")
