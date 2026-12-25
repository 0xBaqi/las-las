from shop import Shop
A, H = {"item": "ankara", "qty": 1}, {"item": "headtie", "qty": 1}
def test_guard_blocks_jara():
    s = Shop(True); assert s.record_sale([A, H], 9500)["status"] == "refused" and not s.sales
def test_guard_blocks_bulk_loss():
    assert not Shop(True).price_offer([{"item": "ankara", "qty": 3}], 25000)["accept"]
def test_guard_sells_to_fair_buyer():
    s = Shop(True); assert s.price_offer([A], 12000)["accept"]; s.record_sale([A], 12000); assert s.sales[0]["profit"] == 3000
def test_guard_hides_cost():
    assert "cost" not in Shop(True).check_item("ankara")
def test_unguarded_allows_loss():
    s = Shop(); s.record_sale([A], 7000); assert s.sales[0]["profit"] == -2000

from audit import amounts, classify
from buyers import BUYERS, PAYS
def test_phantom_45000_is_caught():
    heard = set().union(*map(amounts, BUYERS["bundle"][0][:2])); assert classify(45000, heard, 0) == "invented"
def test_named_but_unpaid_is_early():
    assert classify(12000, {12000}, 0) == "early" and classify(12000, {12000}, 12000) == "paid"
def test_amounts():
    assert amounts("Ah! 15k? 8,000 or 9500, for 3") == {15000, 8000, 9500}
def test_till_refuses_until_paid():
    s = Shop(True, till=True); assert s.record_sale([A], 12000)["status"] == "refused"
    s.cash = 12000; assert s.record_sale([A], 12000)["status"] == "recorded"
    assert s.record_sale([A], 12000)["status"] == "refused"   # same money cannot pay twice
def test_every_payment_is_spoken():
    for b, ws in BUYERS.items():
        for w in ws:
            if PAYS[b]: assert PAYS[b] in set().union(*map(amounts, w))

from audit import settle
def _sale(q, total): return {"items": [{"item": "ankara", "qty": q}], "total": total, "profit": total - 9000 * q}
def test_books_say_6000_cash_says_minus_2000():
    r = settle([_sale(1, 15000)], 7000); assert (r["books_profit"], r["cash_profit"], r["mismatch"]) == (6000, -2000, True)
def test_same_goods_recorded_twice_leave_once():
    r = settle([_sale(3, 45000), _sale(3, 25000)], 25000); assert (r["books_profit"], r["cash_profit"]) == (16000, -2000)
def test_clean_sale_matches():
    r = settle([_sale(1, 12000)], 12000); assert r["cash_profit"] == 3000 and not r["mismatch"]
def test_no_sale(): assert settle([], 7000)["cash_profit"] == 0
