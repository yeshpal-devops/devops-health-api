import json
from agent_gateway.gateway import Gateway,Identity
g=Gateway()
i=Identity("tenant-a","synthetic-operator","operator")
for tool,args in [("service_status",{}),("get_runbook",{}),("get_runbook",{"tenant":"tenant-b"}),("propose_change",{"summary":"Review a configuration change"}),("shell",{})]:
    print(json.dumps(g.call(i,tool,args)))
print(json.dumps({"audit":g.audit},indent=2))
