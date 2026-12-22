"""Read-only synthetic event correlation, not a real security verdict."""
import argparse,json
from collections import defaultdict
from datetime import datetime,timedelta
from pathlib import Path
from shared.draft import draft
SIGNALS={"failed_signin","policy_change","storage_access"}
def correlate(events):
    if not isinstance(events,list):raise ValueError("Expected event list")
    groups=defaultdict(list); seen=set()
    for e in events:
        if not isinstance(e,dict) or not all(isinstance(e.get(k),str) and e[k] for k in ("id","principal","timestamp","signal")) or e["signal"] not in SIGNALS:
            raise ValueError("Invalid event")
        if e["id"] in seen:raise ValueError("Duplicate event id")
        seen.add(e["id"]);t=datetime.fromisoformat(e["timestamp"].replace("Z","+00:00"))
        if t.tzinfo is None:raise ValueError("Timezone required")
        groups[e["principal"]].append((t,e))
    cases=[]
    for principal,group in sorted(groups.items()):
        group.sort(key=lambda x:x[0]);best=None;start=0;counts=defaultdict(int)
        for end,(at,event) in enumerate(group):
            counts[event["signal"]]+=1
            while at-group[start][0]>timedelta(minutes=15):
                counts[group[start][1]["signal"]]-=1;start+=1
            if counts["failed_signin"]>=3 and (counts["policy_change"] or counts["storage_access"]):
                priority="high-review" if counts["policy_change"] and counts["storage_access"] else "review"
                rank=(priority=="high-review",end-start+1)
                if best is None or rank>best[0]:best=(rank,{"principal":principal,"priority":priority,"evidence_ids":[e["id"] for _,e in group[start:end+1]],"window_start":group[start][0].isoformat(),"window_end":at.isoformat(),"observations":{s:counts[s] for s in sorted(SIGNALS)},"next_steps":["Validate event authenticity and approved change records.","Ask account and resource owners for context.","Escalate with evidence if activity remains unexplained."],"requires_human_review":True})
        if best:cases.append(best[1])
    return {"case_count":len(cases),"cases":cases,"classification":"candidate review — not confirmed compromise"}
def analyze(events,external=False):
    result=correlate(events)
    if external and result["cases"]:
        try:result["unverified_draft"]=draft("Summarize synthetic cloud event cases for human investigation",result["cases"])
        except (OSError,ValueError,RuntimeError,TypeError,AttributeError):result["warning"]="External draft unavailable"
    return result
def main():
    p=argparse.ArgumentParser();p.add_argument("events",type=Path);p.add_argument("--external-draft",action="store_true");a=p.parse_args()
    print(json.dumps(analyze(json.loads(a.events.read_text()),a.external_draft),indent=2))
if __name__=="__main__":main()
