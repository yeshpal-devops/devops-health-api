const $ = id => document.getElementById(id);
let recordId = null;
const status = $("status");
function setStatus(text){ status.textContent = text; }
function list(id, items){ const el=$(id); el.replaceChildren(); items.forEach(text=>{ const li=document.createElement("li"); li.textContent=text; el.append(li); }); }
async function post(path, data){
  const res=await fetch(path,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)});
  const body=await res.json();
  if(!res.ok) throw new Error(body.error || "Request failed");
  return body;
}
fetch("/health").then(r=>r.json()).then(x=>{$("llmChoice").hidden=!x.llm_enabled;}).catch(()=>setStatus("Local service unavailable."));
$("triageForm").addEventListener("submit",async event=>{
  event.preventDefault(); $("submit").disabled=true; $("result").hidden=true; recordId=null; setStatus("Analyzing...");
  try{
    const data=await post("/api/triage",{description:$("description").value,use_llm:!$("llmChoice").hidden&&$("llm").checked});
    recordId=data.id;
    $("classification").textContent=data.classification;
    list("evidence",data.evidence.length?data.evidence.map(x=>x.id+" — "+x.title):["No confident match"]);
    list("steps",data.steps.map(x=>typeof x==="string"?x:"["+x.source+"] "+x.text));
    $("draftPanel").hidden=!data.model_draft;
    $("draft").textContent=data.model_draft||"";
    $("accept").disabled=false; $("reject").disabled=false; $("result").hidden=false;
    setStatus(data.model_warning||"Ready for operator review.");
  }catch(e){ setStatus(e.message); } finally{ $("submit").disabled=false; }
});
async function review(decision){
  if(!recordId) return;
  $("accept").disabled=true; $("reject").disabled=true;
  try{ await post("/api/review",{id:recordId,decision}); setStatus("Review recorded: "+decision+". No action executed."); }
  catch(e){ setStatus(e.message); $("accept").disabled=false; $("reject").disabled=false; }
}
$("accept").addEventListener("click",()=>review("accepted"));
$("reject").addEventListener("click",()=>review("rejected"));
