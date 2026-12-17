from __future__ import annotations
import csv, json, re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
import feedparser

ROOT = Path(__file__).resolve().parents[1]
PROFILE = json.loads((ROOT / "config/profile.json").read_text())
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)
search = PROFILE["search"]
candidate = PROFILE["candidate"]

def clean(s):
    return re.sub(r"\\s+", " ", re.sub(r"<[^>]+>", " ", s or "")).strip()

def score(item):
    text = (item.get("title","") + " " + item.get("summary","")).lower()
    points, reasons = 0, []
    terms = {
        "software development": ["software developer","software engineer","full stack","backend","frontend"],
        "data": ["data analyst","data science","python","pandas","analytics"],
        "cybersecurity": ["cybersecurity","security analyst","soc analyst","penetration testing"],
        "IT/cloud": ["cloud support","it support","systems administrator","network","aws","azure"]
    }
    for group, words in terms.items():
        hits = [w for w in words if w in text]
        if hits:
            points += min(22, 10 + 4 * (len(hits)-1))
            reasons.append(group + ": " + ", ".join(hits[:3]))
    if any(x in text for x in ["intern","graduate","junior","entry level","trainee"]):
        points += 18; reasons.append("early-career role")
    if any(x in text for x in ["south africa","cape town","western cape","remote"," johannesburg","pretoria"]):
        points += 15; reasons.append("location match")
    if any(x in text for x in ["senior","lead","principal","10+ years","5+ years"]):
        points -= 35; reasons.append("seniority may be too high")
    if any(x in text for x in ["united states only","must be based in the us","uk only"]):
        points -= 50; reasons.append("geography restriction")
    return max(0, min(100, points)), "; ".join(reasons) or "weak keyword match"

def main():
    queries = search["keywords"]
    rows, seen = [], set()
    for q in queries:
        url = "https://news.google.com/rss/search?q=" + quote(q + " South Africa jobs") + "&hl=en-ZA&gl=ZA&ceid=ZA:en"
        feed = feedparser.parse(url)
        for entry in feed.entries:
            link = entry.get("link","")
            if not link or link in seen: continue
            seen.add(link)
            title, summary = clean(entry.get("title")), clean(entry.get("summary"))
            points, reasons = score({"title":title,"summary":summary})
            rows.append({"score":points,"title":title,"published":entry.get("published",""),"source":entry.get("source",{}).get("title","Google News RSS"),"link":link,"match_reasons":reasons,"search_query":q})
    rows.sort(key=lambda x:(x["score"],x["published"]), reverse=True)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    csv_path = OUT / f"opportunities-{stamp}.csv"
    with csv_path.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0].keys()) if rows else ["score","title","published","source","link","match_reasons","search_query"])
        writer.writeheader(); writer.writerows(rows)
    selected=[r for r in rows if r["score"] >= search["minimum_score"]][:50]
    report=["# South African job-search report", "", f"Generated: {stamp} (UTC)", f"Candidate: {candidate['qualification']}", f"Results collected: {len(rows)}", f"Shortlist (score ≥ {search['minimum_score']}): {len(selected)}", "", "> Scores are keyword-based triage, not a judgement of eligibility. Verify the employer, closing date, requirements, location and legitimacy before applying.", ""]
    if not selected: report += ["No listings reached the threshold in this run. Try broadening the keywords or inspect the CSV for lower-scoring results."]
    for i,r in enumerate(selected,1):
        report += [f"## {i}. {r['title']}", f"- **Match score:** {r['score']}/100", f"- **Published:** {r['published'] or 'Not stated'}", f"- **Source:** {r['source']}", f"- **Why surfaced:** {r['match_reasons']}", f"- **Link:** {r['link']}", "- **Status:** Needs human verification; not applied", ""]
    report += ["## Weekly operating limits",f"- Application preparation target: up to {search['max_applications_per_week']} roles.","- Recruiter message drafts: up to "+str(search["max_recruiter_messages_per_week"])+"; no messages are sent automatically.","- Submission permission: human approval required."]
    (OUT / f"report-{stamp}.md").write_text("\n".join(report),encoding="utf-8")
    print(f"Collected {len(rows)} listings; shortlisted {len(selected)}. Outputs saved in {OUT}.")
if __name__ == "__main__": main()
