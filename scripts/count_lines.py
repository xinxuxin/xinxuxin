"""Estimate lines shipped in the last 12 months and save them to data/lines.json.

Run locally (it needs a token that can see private work repos; the Actions token
cannot), then commit data/lines.json. The Shipping card reads the saved numbers.

Estimate = lines added in my merged pull requests, over every repository I can
see. PRs adding more than BULK lines are left out: they are dataset, fixture or
vendored-code imports (the largest add 0.3M-2.7M lines each). Lockfiles inside
ordinary PRs still count; direct pushes without a PR do not.
"""
import datetime as dt
import json
import os
import subprocess
import time

USER = "xinxuxin"
BULK = 10_000
QUERY = """query($q:String!,$after:String){search(query:$q,type:ISSUE,first:40,after:$after){
  issueCount pageInfo{hasNextPage endCursor}
  nodes{... on PullRequest{additions deletions repository{owner{login}}}}}}"""


def search(q):
    out, after = [], None
    while True:
        args = ["gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"q={q}"]
        if after:
            args += ["-f", f"after={after}"]
        for attempt in range(4):  # large diffs sometimes time out with a 502
            r = subprocess.run(args, capture_output=True, text=True)
            if r.returncode == 0:
                break
            time.sleep(5 * (attempt + 1))
        else:
            raise SystemExit(f"search failed: {q}: {r.stderr.strip()}")
        s = json.loads(r.stdout)["data"]["search"]
        if s["issueCount"] > 1000:
            return None  # over GitHub's 1,000-result cap: the caller splits the window
        out += s["nodes"]
        if not s["pageInfo"]["hasNextPage"]:
            return out
        after = s["pageInfo"]["endCursor"]


def main():
    end = dt.date.today()
    start = end - dt.timedelta(days=365)
    def window(a, b):  # a..b inclusive, halved until each search fits under the cap
        got = search(f"author:{USER} is:pr is:merged merged:{a}..{b}")
        if got is not None:
            return got
        mid = a + (b - a) // 2
        return window(a, mid) + window(mid + dt.timedelta(days=1), b)

    prs, d = [], start
    while d <= end:
        e = min(d + dt.timedelta(days=29), end)
        prs += window(d, e)
        d = e + dt.timedelta(days=1)
    kept = [p for p in prs if p["additions"] <= BULK]
    data = {"from": str(start), "to": str(end), "merged_prs": len(prs),
            "bulk_prs_left_out": len(prs) - len(kept), "bulk_threshold": BULK,
            "lines_added": sum(p["additions"] for p in kept),
            "lines_removed": sum(p["deletions"] for p in kept), "fetched": str(end)}
    path = os.path.join(os.path.dirname(__file__), "..", "data", "lines.json")
    json.dump(data, open(path, "w"), indent=1)
    print(data)


if __name__ == "__main__":
    main()
