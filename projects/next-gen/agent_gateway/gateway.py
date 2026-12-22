"""Policy-enforced dispatch for synthetic read-only agent tools."""
from collections import defaultdict
from dataclasses import dataclass
from time import monotonic

@dataclass(frozen=True)
class Identity:
    tenant: str
    principal: str
    role: str

class Gateway:
    # Synthetic tenant data; never trust a tenant identifier from tool args.
    DATA={"tenant-a":{"health":"ok","runbook":"Review approved health-check evidence."},
          "tenant-b":{"health":"degraded","runbook":"Contact the service owner for validation."}}
    TOOLS={"service_status":"health","get_runbook":"runbook"}
    def __init__(self,limit=5,clock=monotonic):
        if not isinstance(limit,int) or limit<1:raise ValueError("Invalid limit")
        self.limit=limit;self.clock=clock;self.counters=defaultdict(list);self.audit=[]
    def call(self,identity,tool,args):
        def result(status,**extra):
            self.audit.append({"principal":identity.principal,"tenant":identity.tenant,"tool":tool if isinstance(tool,str) and tool in {*self.TOOLS,"propose_change"} else "unknown","decision":status})
            return {"decision":status,**extra}
        if identity.tenant not in self.DATA or not identity.principal or identity.role not in {"reader","operator"}:
            return result("denied")
        now=self.clock();key=(identity.tenant,identity.principal)
        self.counters[key]=[t for t in self.counters[key] if now-t<60]
        if len(self.counters[key])>=self.limit:return result("rate_limited")
        self.counters[key].append(now)
        if not isinstance(tool,str) or not isinstance(args,dict):return result("denied")
        if tool=="propose_change":
            if identity.role!="operator" or set(args)!={"summary"} or not isinstance(args["summary"],str) or not 1<=len(args["summary"])<=300:return result("denied")
            return result("review_required",executed=False)
        if tool not in self.TOOLS or args!={}:return result("denied")
        return result("allowed",data=self.DATA[identity.tenant][self.TOOLS[tool]])
