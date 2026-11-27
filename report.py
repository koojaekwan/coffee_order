"""취합 결과를 복사용 텍스트로 만든다."""

from __future__ import annotations

from collections import OrderedDict
from datetime import datetime

from menu import won


def _option_text(options):
    return ", ".join(options) if options else ""


def build_text(orders):
    if not orders:
        return "아직 담긴 주문이 없습니다."

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    groups = OrderedDict()
    for order in orders:
        groups.setdefault(order["name"], []).append(order)

    total_qty = sum(o["qty"] for o in orders)
    total_price = sum(o["qty"] * o["unit_price"] for o in orders)

    lines = [
        "☕ CACHI 주문 취합",
        f"{now} 기준 · {len(groups)}명 · {total_qty}잔 · {won(total_price)}",
        "",
        "─ 주문자별 ─",
    ]

    for name, rows in groups.items():
        qty = sum(r["qty"] for r in rows)
        subtotal = sum(r["qty"] * r["unit_price"] for r in rows)
        lines.append(f"■ {name} ({qty}잔 · {won(subtotal)})")
        for i, r in enumerate(rows, 1):
            line = f"  {i}. {r['menu']} · {r['temp']} · {r['qty']}잔"
            if r["options"]:
                line += f" ({_option_text(r['options'])})"
            if r["note"]:
                line += f" [요청: {r['note']}]"
            line += f" - {won(r['qty'] * r['unit_price'])}"
            lines.append(line)
        lines.append("")

    lines.append("─ 메뉴별 집계 ─")
    aggregate = OrderedDict()
    for o in orders:
        key = (o["menu"], o["temp"], tuple(o["options"]), o["note"])
        aggregate[key] = aggregate.get(key, 0) + o["qty"]

    for (menu, temp, options, note), qty in sorted(
        aggregate.items(), key=lambda kv: (-kv[1], kv[0][0])
    ):
        line = f"  {menu} {temp} x{qty}"
        if options:
            line += f" ({_option_text(list(options))})"
        if note:
            line += f" [요청: {note}]"
        lines.append(line)

    lines += ["", f"합계: {total_qty}잔 · {won(total_price)}"]
    return "\n".join(lines)
