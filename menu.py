"""CACHI 메뉴 데이터와 가격 계산 헬퍼."""

# 메뉴판의 숫자는 천원 단위 (예: 3.8 -> 3,800원)
PRICE_UNIT = 1000
ADDON_PRICE = 0.5  # 디카페인 / 샷 추가 / 우유 변경 / 시럽 추가 각각 +500원

CATEGORIES = ["COFFEE", "NON-COFFEE / BLENDED", "TEA", "SMOOTHIE / BLENDED"]

CATEGORY_ICON = {
    "COFFEE": "☕",
    "NON-COFFEE / BLENDED": "🥤",
    "TEA": "🍵",
    "SMOOTHIE / BLENDED": "🍓",
}


def _item(category, name, price, temp="BOTH", coffee=False, milk=False, syrup=True, new=False):
    """메뉴 항목 하나를 만든다.

    temp: "BOTH" | "HOT" | "ICE"
    coffee: 디카페인/샷 추가 옵션 노출 여부
    milk: 우유 변경 옵션 노출 여부
    syrup: 시럽 추가 옵션 노출 여부
    """
    return {
        "category": category,
        "name": name,
        "price": price,
        "temp": temp,
        "coffee": coffee,
        "milk": milk,
        "syrup": syrup,
        "new": new,
    }


ITEMS = [
    # ── COFFEE ──────────────────────────────────────────────
    _item("COFFEE", "에스프레소", 3.0, temp="HOT", coffee=True, milk=False, syrup=False),
    _item("COFFEE", "아메리카노", 3.8, coffee=True, milk=False),
    _item("COFFEE", "카페 라떼", 4.2, coffee=True, milk=True),
    _item("COFFEE", "까치 라떼", 5.0, coffee=True, milk=True),
    _item("COFFEE", "바닐라 라떼", 4.7, coffee=True, milk=True),
    _item("COFFEE", "헤이즐넛 라떼", 4.7, coffee=True, milk=True),
    _item("COFFEE", "카라멜 라떼", 4.7, coffee=True, milk=True),
    _item("COFFEE", "카라멜 마끼아또", 4.9, coffee=True, milk=True),
    _item("COFFEE", "카푸치노", 4.5, temp="HOT", coffee=True, milk=True),
    _item("COFFEE", "다크 초콜릿 모카", 5.2, coffee=True, milk=True),
    _item("COFFEE", "콜드브루", 4.5, temp="ICE", coffee=True, milk=False),
    _item("COFFEE", "돌체 콜드브루", 5.4, temp="ICE", coffee=True, milk=False),
    _item("COFFEE", "바닐라 크림 콜드브루", 5.4, temp="ICE", coffee=True, milk=False),
    # ── NON-COFFEE / BLENDED ────────────────────────────────
    _item("NON-COFFEE / BLENDED", "딸기 라떼", 5.2, milk=True, syrup=False, new=True),
    _item("NON-COFFEE / BLENDED", "바그작 라떼", 4.7, milk=True, new=True),
    _item("NON-COFFEE / BLENDED", "쑥 라떼 설화", 4.4, milk=True, syrup=False),
    _item("NON-COFFEE / BLENDED", "초코 라떼", 4.7, milk=True),
    # ── TEA ─────────────────────────────────────────────────
    _item("TEA", "애플 자스민 릴렉서", 5.4, syrup=False),
    _item("TEA", "캐모마일 리치 릴렉서", 5.4, syrup=False),
    _item("TEA", "캐모마일 리치 에이드", 5.8, temp="ICE", syrup=False),
    _item("TEA", "자몽 허니 에이드", 5.8, temp="ICE", syrup=False),
    _item("TEA", "자몽 허니 히비스커스티", 5.8, syrup=False),
    _item("TEA", "복숭아 자스민 아이스티", 5.0, temp="ICE", syrup=False),
    _item("TEA", "유기농 말차 라떼", 4.9, milk=True),
    _item("TEA", "말차 크림 라떼", 5.2, milk=True),
    _item("TEA", "얼그레이 밀크티", 5.2, milk=True),
    _item("TEA", "로얄 머스캣 밀크티", 5.2, milk=True),
    _item("TEA", "자스민티", 3.9, syrup=False),
    _item("TEA", "캐모마일티", 3.9, syrup=False),
    _item("TEA", "히비스커스티", 3.9, syrup=False),
    _item("TEA", "얼그레이티", 3.9, syrup=False),
    # ── SMOOTHIE / BLENDED ──────────────────────────────────
    _item("SMOOTHIE / BLENDED", "흑시 요거트 스무디", 7.5, temp="ICE", syrup=False, new=True),
    _item("SMOOTHIE / BLENDED", "수박 화채 스무디", 7.5, temp="ICE", syrup=False),
    _item("SMOOTHIE / BLENDED", "아보카도 바나나 프로틴 스무디", 7.5, temp="ICE", syrup=False),
    _item("SMOOTHIE / BLENDED", "콜 토마토 배 스무디", 7.5, temp="ICE", syrup=False),
    _item("SMOOTHIE / BLENDED", "에스프레소/자바칩 블렌디드", 6.2, temp="ICE", syrup=False),
]


def won(price):
    """3.8 -> '3,800원'"""
    return f"{int(round(price * PRICE_UNIT)):,}원"


def item_price(item):
    return item["price"] * PRICE_UNIT


def label(item):
    """셀렉트박스에 표시할 메뉴 라벨."""
    icon = CATEGORY_ICON[item["category"]]
    badge = "  🆕" if item["new"] else ""
    return f"{icon} {item['name']}{badge}  ·  {won(item['price'])}"
