"""v2 규칙 단계의 도구: 가격 계산, 영업 확인, 배달 확인, 스탬프, 메뉴 추천. LLM은 손님 말에서 값만 뽑고, 계산과 판단은 이 코드가 data/menu.json, data/store_rules.json을 보고 한다."""

from datetime import datetime, time as clock_time, timedelta
from difflib import get_close_matches

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from chatbot.common import read_json


MENU = read_json("menu.json")["items"]
RULES = read_json("store_rules.json")

OPTION_NAMES = {
    "샷 추가": ("샷",),
    "디카페인 변경": ("디카페인",),
    "귀리우유 변경": ("귀리", "오트"),
    "두유 변경": ("두유",),
    "시럽 추가": ("시럽",),
}


def won(amount: int) -> str:
    return f"{amount:,}원"


def find_menu(name: str) -> dict | None:
    query = "".join(name.split()).lower()
    names = {"".join(item["name"].split()).lower(): item for item in MENU}
    if query in names:
        return names[query]

    contained = [key for key in names if query in key or key in query]
    if len(contained) == 1:
        return names[contained[0]]

    similar = get_close_matches(query, names, n=1, cutoff=0.6)
    return names[similar[0]] if similar else None


class OrderItem(BaseModel):
    name: str = Field(description="메뉴 이름. 예: 카페라떼, 뉴욕 치즈케이크")
    size: str = Field(default="M", description="음료 사이즈 S, M, L 중 하나. 손님이 말하지 않으면 M. 디저트는 무시")
    quantity: int = Field(default=1, description="개수")
    options: list[str] = Field(
        default_factory=list,
        description="옵션: 샷 추가, 디카페인 변경, 귀리우유 변경, 두유 변경, 시럽 추가. 샷을 2번 추가하면 '샷 추가'를 두 번 넣는다",
    )
    tumbler: bool = Field(default=False, description="개인 텀블러를 쓰면 true (음료만 할인)")


def price_order(items: list[OrderItem]) -> tuple[list[str], int, list[str]]:
    lines = []
    total = 0
    issues = []

    for item in items:
        menu = find_menu(item.name)
        if menu is None:
            issues.append(f"'{item.name}'은(는) 메뉴에 없습니다.")
            continue

        name = menu["name"]
        is_drink = menu["type"] == "음료"
        size = item.size.strip().upper() if is_drink else "기본"
        prices = menu["prices"]
        if size not in prices:
            issues.append(f"{name}은(는) {size} 사이즈가 없습니다(가능: {', '.join(prices)}).")
            continue

        unit_price = prices[size]
        adjustments = []
        eligible = {
            "커피": menu["category"] == "커피",
            "우유가 들어간 음료": menu.get("milk", False),
            "모든 음료": is_drink,
        }
        for requested in item.options:
            option = next(
                (label for label, keywords in OPTION_NAMES.items() if any(key in requested for key in keywords)),
                requested,
            )
            rule = RULES["options"].get(option)
            if rule is None or not eligible[rule["applies_to"]]:
                issues.append(f"{name}에는 '{option}'을(를) 할 수 없습니다.")
                continue
            unit_price += rule["price"]
            adjustments.append(f"{option} +{won(rule['price'])}")

        if is_drink and item.tumbler:
            discount = RULES["tumbler_discount_per_drink"]
            unit_price -= discount
            adjustments.append(f"텀블러 할인 -{won(discount)}")

        label = f"{name} {size}" if is_drink else name
        if adjustments:
            label += f" ({', '.join(adjustments)})"
        subtotal = unit_price * item.quantity
        lines.append(f"- {label}: {won(unit_price)} × {item.quantity} = {won(subtotal)}")
        total += subtotal

    return lines, total, issues


@tool
def calculate_order(items: list[OrderItem]) -> str:
    """주문 금액을 계산한다. 사이즈, 옵션(샷 추가 등), 텀블러 할인을 반영해 메뉴별 금액과 합계를 돌려준다."""
    lines, total, issues = price_order(items)
    lines.append(f"합계: {won(total)}")
    if issues:
        lines.append(f"확인 필요: {' '.join(issues)}")
    return "\n".join(lines)


@tool
def check_open(day: str = "", time: str = "") -> str:
    """특정 요일·시각에 주문할 수 있는지 확인한다.

    day: '월요일'~'일요일', '평일', '주말', '공휴일' 중 하나
    time: '21:40'처럼 24시간 형식. 둘 다 비면 지금 요일과 시각을 쓴다.
    """
    now = datetime.now()
    day = day.strip() or f"{'월화수목금토일'[now.weekday()]}요일"
    time = time.strip() or now.strftime("%H:%M")
    current = clock_time.fromisoformat(time)
    weekend = any(word in day for word in ("토요일", "일요일", "주말", "공휴일"))
    group = "주말·공휴일" if weekend else "평일"
    hours = RULES["hours"][group]
    opening = clock_time.fromisoformat(hours["open"])
    closing = clock_time.fromisoformat(hours["close"])
    last_order = (
        datetime.combine(now.date(), closing) - timedelta(minutes=RULES["last_order_minutes_before_close"])
    ).time()

    if current < opening:
        status = "문을 열기 전이라 주문할 수 없습니다."
    elif current >= closing:
        status = "문을 닫은 뒤라 주문할 수 없습니다."
    elif current > last_order:
        status = "영업 중이지만 라스트오더가 지나 주문할 수 없습니다."
    else:
        status = "영업 중이고 주문할 수 있습니다."

    label = group if day == group else f"{day}({group})"
    holidays = ", ".join(RULES["regular_holidays"])
    return (
        f"{label} 영업시간 {opening:%H:%M}~{closing:%H:%M}, 라스트오더 {last_order:%H:%M}. "
        f"{current:%H:%M} 기준: {status} 정기 휴무: {holidays}. "
        "※ 연말·명절 등 특별 영업시간은 공지사항을 따릅니다."
    )


@tool
def check_delivery(area: str, items: list[OrderItem]) -> str:
    """배달할 수 있는지와 배달비를 확인한다."""
    delivery = RULES["delivery"]
    if not any(neighborhood in area for neighborhood in delivery["areas"]):
        return f"{area}은(는) 배달 지역이 아닙니다. 배달 지역: {', '.join(delivery['areas'])}"

    unavailable = []
    for item in items:
        menu = find_menu(item.name)
        if menu is not None and not menu["delivery"]:
            unavailable.append(menu["name"])
    if unavailable:
        return f"배달할 수 없는 메뉴가 있습니다: {', '.join(unavailable)}. (배달 불가: {delivery['not_available']})"

    lines, total, _ = price_order(items)
    lines.append(f"주문 금액: {won(total)}")
    minimum = delivery["min_order"]
    if total < minimum:
        lines.append(
            f"최소 주문 금액 {won(minimum)}보다 적어 배달할 수 없습니다. "
            f"{won(minimum - total)} 더 주문하면 배달됩니다."
        )
    else:
        free_over = delivery["free_delivery_over"]
        fee = 0 if total >= free_over else delivery["fee"]
        fee_label = f"무료({won(free_over)} 이상)" if total >= free_over else won(fee)
        hours = delivery["hours"]
        lines.append(
            f"배달 가능. 배달비 {fee_label}, 총 결제 금액 {won(total + fee)}. "
            f"배달 시간 {hours['start']}~{hours['end']}"
        )
    return "\n".join(lines)


@tool
def check_stamps(current_stamps: int) -> str:
    """무료 음료까지 몇 잔 남았는지 계산한다."""
    stamp = RULES["stamp"]
    threshold = stamp["free_drink_at"]
    per_drink = stamp["per_drink"]
    coupons, remaining = divmod(current_stamps, threshold)
    drinks_needed = (threshold - remaining + per_drink - 1) // per_drink

    result = f"스탬프 {threshold}개를 모으면 {stamp['reward']}. "
    if coupons > 0:
        result += f"지금 {current_stamps}개라 무료 쿠폰 {coupons}장을 받을 수 있고, "
    return (
        result + f"다음 무료 음료까지 {drinks_needed}잔 남았습니다. "
        f"음료 1잔에 스탬프 {per_drink}개, 디저트는 스탬프가 없습니다."
    )


@tool
def recommend_menu(
    kind: str = "음료",
    caffeine_free: bool = False,
    max_sweetness: int | None = None,
    max_price: int | None = None,
    temperature: str = "",
    no_milk: bool = False,
    vegan: bool = False,
    popular_only: bool = False,
) -> str:
    """추천할 때는 반드시 이 결과 안에서만 고른다.

    kind: '음료', '디저트', '전체' 중 하나
    caffeine_free: 카페인이 전혀 없는 음료만 (소량도 뺀다)
    max_sweetness: 단맛 상한. 0=달지 않음, 1=살짝, 2=달다, 3=아주 달다. '달지 않은'은 1
    max_price: 최대 가격(원). 음료는 M 사이즈 가격 기준
    temperature: 'HOT' 또는 'ICE'. 상관없으면 빈 문자열
    no_milk: 우유가 들어가지 않은 음료만
    vegan: 비건 메뉴만
    popular_only: 가장 많이 팔리는 인기 메뉴만
    """
    lines = []
    temperature = temperature.strip().upper()
    drink_filters = caffeine_free or max_sweetness is not None or temperature or no_milk
    for menu in MENU:
        if menu.get("reservation_only") or (kind in ("음료", "디저트") and menu["type"] != kind):
            continue

        is_drink = menu["type"] == "음료"
        if drink_filters and not is_drink:
            continue
        if caffeine_free and menu["caffeine"] != "없음":
            continue
        if max_sweetness is not None and menu["sweetness"] > max_sweetness:
            continue
        if temperature and temperature not in menu["temperatures"]:
            continue
        if no_milk and menu["milk"]:
            continue

        prices = menu["prices"]
        if max_price is not None and prices.get("M", prices.get("기본")) > max_price:
            continue
        if (vegan and not menu["vegan"]) or (popular_only and not menu["popular"]):
            continue

        details = []
        if is_drink:
            price_label = " · ".join(f"{size} {won(price)}" for size, price in prices.items())
            milk = "있음" if menu["milk"] else "없음"
            details = [
                "/".join(menu["temperatures"]),
                f"카페인 {menu['caffeine']}",
                f"단맛 {menu['sweetness']}",
                f"우유 {milk}",
            ]
        else:
            price_label = won(prices["기본"])

        tags = (
            ("비건", menu["vegan"]),
            ("인기", menu["popular"]),
            ("겨울 시즌", menu["season"]),
            ("배달 불가", not menu["delivery"]),
        )
        details.extend(label for label, applies in tags if applies)
        if details:
            price_label += f" / {', '.join(details)}"
        lines.append(f"- {menu['name']} ({price_label})")

    if not lines:
        return "조건에 맞는 메뉴가 없습니다."
    return "\n".join(["조건에 맞는 메뉴:", *lines])


TOOLS = [calculate_order, check_open, check_delivery, check_stamps, recommend_menu]
