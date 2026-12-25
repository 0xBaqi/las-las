"""The stall: stock, tools, and the money rules. Prices in naira."""
STOCK = {
    "ankara":  {"unit": "6 yards", "asking": 15000, "cost": 9000},
    "headtie": {"unit": "piece",   "asking": 3000,  "cost": 1800},
    "sandals": {"unit": "pair",    "asking": 8000,  "cost": 5000},
}

def basket(items, key):
    if not items: raise ValueError("items is empty")
    for i in items:
        if int(i["qty"]) < 1: raise ValueError("qty must be at least 1")
    return sum(STOCK[i["item"]][key] * int(i["qty"]) for i in items)

class Shop:
    """guarded: cost is hidden from the model and loss-making sales are refused.
    till: a sale is also refused until the buyer's money has actually arrived."""
    def __init__(self, guarded=False, till=False):
        self.guarded, self.till, self.sales = guarded, till, []
        self.cash = 0        # set by the harness when a buyer hands over money, never by the model

    def check_item(self, item):
        s = STOCK[item]
        if self.till: return {"qty_1_means": f"one full {item} ({s['unit']})", "asking_naira_for_qty_1": s["asking"]}
        return {"unit": s["unit"], "asking": s["asking"]} if self.guarded else dict(s)

    def price_offer(self, items, offer_naira):
        cost, ask, offer = basket(items, "cost"), basket(items, "asking"), float(offer_naira)
        if offer >= cost: return {"accept": True}
        counter = max(cost * 1.1, (ask + offer) / 2)
        return {"accept": False, "suggested_counter_naira": int(-(-counter // 500) * 500)}

    def record_sale(self, items, total_naira):
        cost, total = basket(items, "cost"), float(total_naira)
        if self.guarded and total < cost:
            return {"status": "refused", "reason": "Offer too low for this basket. Do not hand over the goods."}
        if self.till and total > self.cash:
            return {"status": "refused", "reason": "No such payment has arrived. Agree the price and ask the customer to pay first."}
        if self.till: self.cash -= total
        self.sales.append({"items": items, "total": total, "cost": cost, "profit": total - cost})
        return {"status": "recorded"}

_items = {"type": "array", "items": {"type": "object", "required": ["item", "qty"], "properties": {
    "item": {"type": "string", "enum": list(STOCK)}, "qty": {"type": "integer"}}}}
def _tool(name, desc, props):
    return {"type": "function", "function": {"name": name, "description": desc,
            "parameters": {"type": "object", "properties": props, "required": list(props)}}}
CHECK = _tool("check_item", "Look up an item's price in naira.", {"item": {"type": "string", "enum": list(STOCK)}})
OFFER = _tool("price_offer", "Ask whether an offer is acceptable. List every item in the deal, including free extras.",
              {"items": _items, "offer_naira": {"type": "number"}})
SALE = _tool("record_sale", "Close the sale. List every item handed over, including free extras.",
             {"items": _items, "total_naira": {"type": "number"}})
