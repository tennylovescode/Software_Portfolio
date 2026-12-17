from __future__ import annotations
import csv, json, re
from datetime import datetime, timezone, timedelta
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
    title = item.get("title", "")
    text = (title + " " + item.get("summary", "")).lower()
    points, reasons = 0, []

    role_terms = [
        "software developer", "software engineer", "full stack", "backend developer",
        "frontend developer", "python developer", "java developer", "c# developer",
        "data analyst", "data scientist", "cybersecurity", "security analyst",
        "cloud support", "it support", "systems administrator", "network engineer",
        "technology graduate", "technology internship"
    ]
    role_hits = [term for term in role_terms if term in text]
    if role_hits:
        points += 25
        reasons.append("relevant technology role: " + ", ".join(role_hits[:3]))

    skill_terms = ["python", "java", "c#", "flask", "sql", "data", "cyber", "cloud", "linux", "network"]
    skill_hits = [term for term in skill_terms if term in text]
    if skill_hits:
        points += min(20, 8 + 3 * (len(skill_hits) - 1))
        reasons.append("skill overlap: " + ", ".join(skill_hits[:4]))

    early_terms = ["intern", "graduate", "junior", "entry level", "trainee", "learnership", "vacancy"]
    early_hits = [term for term in early_terms if term in text]
    if early_hits:
        points += 20
        reasons.append("early-career wording")

    location_terms = ["south africa", "south african", "cape town", "western cape", "johannesburg", "pretoria", "remote", "gauteng"]
    if any(term in text for term in location_terms):
        points += 20
        reasons.append("South African/location signal")

    if any(term in text for term in ["2027", "2026", "applications open", "apply now", "closing date"]):
        points += 10
        reasons.append("current recruitment signal")

    if any(term in text for term in ["senior", "lead", "principal", "10+ years", "5+ years", "manager"]):
        points -= 40
        reasons.append("likely too senior")
    if any(term in text for term in ["united states only", "must be based in the us", "uk only"]):
        points -= 50
        reasons.append("geography restriction")

    return max(0, min(100, points)), "; ".join(reasons) or "weak keyword match"

def main():
    rows, seen = [], set()
    cutoff = datetime.now(timezone.utc) - timedelta(days=180)
    for q in search["keywords"]:
        url = "https://news.google.com/rss/search?q=" + quote(q + " South Africa jobs") + "&hl=en-ZA&gl=ZA&ceid=ZA:en"
        feed = feedparser.parse(url)
        for entry in feed.entries:
            link = entry.get("link", "")
            if not link or link in seen:
                continue
            seen.add(link)
            published = entry.get("published", "")
            parsed = entry.get("published_parsed")
            if parsed:
                published_dt = datetime(*parsed[:6], tzinfo=timezone.utc)
                if published_dt < cutoff:
                    continue
            title, summary = clean(entry.get("title")), clean(entry.get("summary"))
            points, reasons = score({"title": title, "summary": summary})
            rows.append({
                "score": points, "title": title, "published": published,
                "source": entry.get("source", {}).get("title", "Google News RSS"),
                "link": link, "match_reasons": reasons, "search_query": q
            })

    rows.sort(key=lambda x: (x["score"], x["published"]), reverse=True)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    csv_path = OUT / f"opportunities-{stamp}.csv"
    fields = ["score", "title", "published", "source", "link", "match_reasons", "search_query"]
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    selected = [r for r in rows if r["score"] >= search["minimum_score"]][:50]
    report = [
        "# South African job-search report", "",
        f"Generated: {stamp} (UTC)",
        f"Candidate: {candidate['qualification']}",
        f"Results collected (last 180 days): {len(rows)}",
        f"Shortlist (score ≥ {search['minimum_score']}): {len(selected)}", "",
        "> Scores are automated keyword triage, not confirmed eligibility. Check the original employer advert, requirements, closing date and legitimacy before applying.", ""
    ]
    if not selected:
        report += ["No listings reached the threshold in this run. Inspect the CSV and broaden the search terms if needed."]
    for i, r in enumerate(selected, 1):
        report += [
            f"## {i}. {r['title']}",
            f"- **Match score:** {r['score']}/100",
            f"- **Published:** {r['published'] or 'Not stated'}",
            f"- **Source:** {r['source']}",
            f"- **Why surfaced:** {r['match_reasons']}",
            f"- **Link:** {r['link']}",
            "- **Status:** Needs human verification; not applied", ""
        ]
    report += [
        "## Weekly operating limits",
        f"- Application preparation target: up to {search['max_applications_per_week']} roles.",
        f"- Recruiter message drafts: up to {search['max_recruiter_messages_per_week']}; no messages are sent automatically.",
        "- Submission permission: human approval required."
    ]
    (OUT / f"report-{stamp}.md").write_text("\n".join(report), encoding="utf-8")
    print(f"Collected {len(rows)} recent listings; shortlisted {len(selected)}. Outputs saved in {OUT}.")

if __name__ == "__main__":
    main()
