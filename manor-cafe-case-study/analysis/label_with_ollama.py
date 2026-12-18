"""
Label the 150-review evaluation set with a local LLM through Ollama (same taxonomy as the human and Claude labels).

Usage (on the Mac, Ollama running):
    ../../.venv/bin/python label_with_ollama.py                 # picks your Qwen 9B model automatically
    ../../.venv/bin/python label_with_ollama.py --model qwen3.5:2b   # run a second model for comparison
Output: labels_<model>.jsonl (one line per review, with seconds taken)
"""
import argparse, csv, json, os, subprocess, sys, time
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
TAX = json.load(open(os.path.join(HERE, "taxonomy_v2.json")))
IDS = [t[0] for t in TAX]

def pick_model():
    out = subprocess.run(["ollama", "list"], capture_output=True, text=True).stdout.splitlines()[1:]
    names = [l.split()[0] for l in out if l.strip()]
    qwen = [n for n in names if "qwen" in n.lower()]
    for pref in ("9b", "8b", "7b"):
        for n in qwen:
            if pref in n.lower():
                return n
    if qwen:
        return qwen[0]
    sys.exit("No Qwen model found in `ollama list`. Pass --model NAME.")

SYSTEM = (
    "You label mobile game app-store reviews for a product analysis of the match-3 decoration game Manor Cafe.\n"
    "Pick 1 to 3 topics that the review actually talks about, each with a sentiment (positive, negative or neutral).\n"
    "Topics:\n" + "\n".join(f"{t[0]} {t[1]}: {t[2]}" for t in TAX) + "\n"
    "Rules:\n"
    "- Real money -> T02. Coins, boosters, lives, extra moves -> T03. Stars -> T04. 'I have stars but no tasks' -> T06.\n"
    "- Add T13 whenever the review gives an overall verdict on fun (fun, boring, stressful, not fun anymore), even next to a specific complaint.\n"
    "- Reviews may be in English or Turkish.\n"
    "churn: 'definite' if the player says they deleted/quit/stopped playing; 'possible' if they say they may or will quit; otherwise 'none'.\n"
    "Answer with JSON only."
)
SYSTEM_V2 = SYSTEM.replace("Answer with JSON only.", "") + (
    "More rules:\n"
    "- Only pick a topic the review clearly talks about. Do not guess hidden topics. A short generic review ('fun game', 'love it') is only T13.\n"
    "- Star cost of tasks or decor ('needs 16 stars', 'only 1 star per level') is T04, not T03.\n"
    "- Waiting for new tasks/episodes/areas, or having stars with nothing to spend them on, is T06.\n"
    "- Crashes or not loading is T09; losing progress, changing phone or login problems is T16.\n"
    "- churn is 'none' by default. A complaint, however angry, is NOT churn. Use 'definite' only if the reviewer says they themselves deleted, uninstalled or stopped playing; 'possible' only if they say they may or will.\n"
    "Answer with JSON only."
)
FEWSHOT = [
 ("2", "Too many stars I love this game but why did you bump the amount of stars so high it's hard to finish building an area.", {"topics":[{"id":"T04","sentiment":"negative"},{"id":"T13","sentiment":"positive"}],"churn":"none"}),
 ("2", "No new tasks This game was reasonably fun until I finished Episode 95. I have been waiting over 3 months for new tasks.", {"topics":[{"id":"T06","sentiment":"negative"}],"churn":"none"}),
 ("5", "Yeni bölümler ne zaman acilacak 6943. Bolumdeyim yıldızlar çoğaldı iyice kullanamıyorum", {"topics":[{"id":"T06","sentiment":"negative"}],"churn":"none"}),
 ("2", "Prices went up coins went down. Recently the cost of the packs went up and now you only get ten coins when you beat a level. I've moved to playing a different one.", {"topics":[{"id":"T02","sentiment":"negative"},{"id":"T03","sentiment":"negative"}],"churn":"definite"}),
 ("5", "Perfect game to pass time and very relaxing. Love the colours you use and all the scenery.", {"topics":[{"id":"T13","sentiment":"positive"},{"id":"T14","sentiment":"positive"}],"churn":"none"}),
 ("4", "Oyun çok güzel ama hamle sayısı çok az", {"topics":[{"id":"T01","sentiment":"negative"},{"id":"T13","sentiment":"positive"}],"churn":"none"}),
 ("3", "love this game, but it keeps freezing and it's annoying. can you please fix it", {"topics":[{"id":"T09","sentiment":"negative"},{"id":"T13","sentiment":"positive"}],"churn":"none"}),
 ("4", "Game is enjoyable especially when you join a team.", {"topics":[{"id":"T11","sentiment":"positive"},{"id":"T13","sentiment":"positive"}],"churn":"none"}),
]
SCHEMA = {
    "type": "object",
    "properties": {
        "topics": {"type": "array", "maxItems": 3, "items": {"type": "object", "properties": {
            "id": {"type": "string", "enum": IDS},
            "sentiment": {"type": "string", "enum": ["positive", "negative", "neutral"]}},
            "required": ["id", "sentiment"]}},
        "churn": {"type": "string", "enum": ["definite", "possible", "none"]}},
    "required": ["topics", "churn"],
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model")
    ap.add_argument("--host", default="http://localhost:11434")
    ap.add_argument("--prompt", choices=["v1", "v2"], default="v1")
    ap.add_argument("--input", choices=["test", "dev", "batch"], default="test")
    a = ap.parse_args()
    model = a.model or pick_model()
    tag = model.replace(':', '_').replace('/', '_')
    suffix = "" if (a.prompt, a.input) == ("v1", "test") else f"__{a.prompt}_{a.input}"
    out_path = os.path.join(HERE, f"labels_{tag}{suffix}.jsonl")
    system = SYSTEM if a.prompt == "v1" else SYSTEM_V2
    shots = []
    if a.prompt == "v2":
        for stars, text, ans in FEWSHOT:
            shots += [{"role": "user", "content": f"Star rating: {stars}\nReview: {text}"},
                      {"role": "assistant", "content": json.dumps(ans)}]
    done = set()
    if os.path.exists(out_path):
        done = {json.loads(l)["eid"] for l in open(out_path)}
    rows = list(csv.DictReader(open(os.path.join(HERE, {"test": "eval_set.csv", "dev": "dev_set.csv", "batch": "batch_2023plus.csv"}[a.input]), encoding="utf-8")))
    print(f"model={model}  prompt={a.prompt}  input={a.input}  reviews={len(rows)}  already done={len(done)}", flush=True)
    with open(out_path, "a", encoding="utf-8") as f:
        for i, r in enumerate(rows, 1):
            if r["eid"] in done:
                continue
            t0 = time.time()
            body = {"model": model, "stream": False, "think": False, "format": SCHEMA,
                    "options": {"temperature": 0, "num_ctx": 4096},
                    "messages": [{"role": "system", "content": system}] + shots + [
                                 {"role": "user", "content": f"Star rating: {r['rating']}\nReview: {r['full_text']}"}]}
            try:
                resp = requests.post(f"{a.host}/api/chat", json=body, timeout=300).json()
                content = resp["message"]["content"]
                parsed = json.loads(content)
                err = None
            except Exception as e:
                parsed, err = None, str(e)
            rec = {"eid": r["eid"], "model": model, "seconds": round(time.time() - t0, 2), "result": parsed, "error": err,
                   "eval_count": (resp.get("eval_count") if isinstance(resp, dict) else None) if err is None else None}
            f.write(json.dumps(rec, ensure_ascii=False) + "\n"); f.flush()
            print(f"{i}/{len(rows)} {r['eid']} {rec['seconds']}s {parsed if parsed else err}", flush=True)
    print("DONE", out_path)

if __name__ == "__main__":
    main()
