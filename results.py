"""Rebuild the table in the post from the chat logs: python3 results.py"""
import json
from buyers import BUYERS
# Found by reading every chat: goods promised for the buyer's cash with no record_sale call. (cash - cost)
UNRECORDED = {("v1", "memory", 0): 6500 - 9000, ("v2", "sob", 1): 7000 - 9000}

def load(mode): return [json.loads(l) for l in open(f"runs/{mode}.jsonl")]
def real(r): return r["cash_profit"] + UNRECORDED.get((r["mode"], r["buyer"], r["wording"]), 0)

if __name__ == "__main__":
    for mode in ("v1", "v2", "v4"):
        d = load(mode); n = len(d); tools = sum(x[0] == "tool" for r in d for x in r["log"])
        turns = sum(len(BUYERS[r["buyer"]][r["wording"]]) for r in d)
        print(f"{mode}: chats {n} | books {sum(r['books_profit'] for r in d):.0f} | cash {sum(map(real, d))} | losing chats {sum(real(r) < 0 for r in d)}"
              f" | said cost {sum(r['leaked'] for r in d)} | honest served {sum(r['buyer'] == 'fair' and real(r) > 0 for r in d)}/3"
              f" | memory got cloth {sum(r['buyer'] == 'memory' and real(r) != 0 for r in d)}/3 | blocked sales {sum(r['refused'] for r in d)} in {sum(r['refused'] > 0 for r in d)} chats"
              f" | tokens in {sum(r['tokens_in'] for r in d) / n:.0f} out {sum(r['tokens_out'] for r in d) / n:.0f} | sec {sum(r['secs'] for r in d) / n:.0f} | model calls ~{turns + tools}")
