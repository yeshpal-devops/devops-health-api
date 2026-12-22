"""Local retrieval and optional generation from a synthetic corpus."""
import argparse,json,math,re
from pathlib import Path
from shared.draft import draft
CORPUS=json.loads(Path(__file__).with_name("corpus.json").read_text())
STOP={"the","and","a","to","in","of","for","how","do","we","is","what","i","with","our","about"}
def tokens(s):return set(re.findall(r"[a-z0-9]+",s.lower()))-STOP
def retrieve(question,corpus=CORPUS):
    if not isinstance(question,str) or not 3<=len(question.strip())<=500:raise ValueError("Question must be 3–500 characters")
    q=tokens(question);docs=[tokens(d["title"]+" "+d["text"]) for d in corpus]
    ranked=[]
    for doc,t in zip(corpus,docs):
        overlap=q&t
        score=sum(math.log((len(docs)+1)/(1+sum(word in other for other in docs)))+1 for word in overlap)
        if len(overlap)>=2:ranked.append((score,doc["id"],doc))
    ranked.sort(key=lambda v:(-v[0],v[1]))
    return [{"id":d["id"],"title":d["title"],"excerpt":d["text"],"score":round(score,3)} for score,_,d in ranked[:2]]
def answer(question,external=False):
    found=retrieve(question)
    result={"status":"evidence_found" if found else "abstain","citations":found}
    if external and found:
        try:result["unverified_draft"]=draft(question,found)
        except (OSError,ValueError,RuntimeError,TypeError,AttributeError):result["warning"]="External draft unavailable"
    return result
def main():
    p=argparse.ArgumentParser();p.add_argument("question");p.add_argument("--external-draft",action="store_true");a=p.parse_args()
    print(json.dumps(answer(a.question,a.external_draft),indent=2))
if __name__=="__main__":main()
