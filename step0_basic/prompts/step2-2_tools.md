# 2단계-2: 계산·추천 도구 만들기 (chatbot/cafe_tools.py)

가격 계산, 영업 확인, 배달 확인, 스탬프, 메뉴 추천을 LLM 대신 코드가 정확하게 처리하도록 `chatbot/cafe_tools.py`를 새로 만들어 줘. 이 파일 하나만 만든다.

## 공통
- 맨 위 설명(docstring): "v2 규칙 단계의 도구: 가격 계산, 영업 확인, 배달 확인, 스탬프, 메뉴 추천. LLM은 손님 말에서 값만 뽑고, 계산과 판단은 이 코드가 data/menu.json, data/store_rules.json을 보고 한다."
- 데이터는 `chatbot.common`의 `read_json`으로 읽는다: `MENU = read_json("menu.json")["items"]`, `RULES = read_json("store_rules.json")`. 가격, 시간, 금액 숫자를 코드에 직접 적지 않는다.
- 도구는 `langchain_core.tools`의 `@tool`로 만들고, 사람이 읽을 한국어 문자열을 돌려준다.
- 금액은 `won(amount)` 함수로 `4,500원`처럼 쓴다.
- 파일 끝: `TOOLS = [calculate_order, check_open, check_delivery, check_stamps, recommend_menu]`

## 메뉴 찾기: `find_menu(name) -> dict | None`
비교할 때는 공백을 모두 지우고 소문자로 바꾼다. 아래 순서로 찾는다.
1. 이름이 같은 메뉴
2. 한쪽 이름이 다른 쪽에 들어 있는 메뉴가 딱 하나면 그 메뉴 (예: "아이스 카페라떼" → 카페라떼)
3. `difflib.get_close_matches(..., n=1, cutoff=0.6)`로 가장 비슷한 메뉴
4. 그래도 없으면 None

## 주문 항목: `OrderItem` (pydantic BaseModel)
각 필드에 `Field(description=...)`로 아래 설명을 한국어로 단다.
- `name: str` — 메뉴 이름. 예: 카페라떼, 뉴욕 치즈케이크
- `size: str = "M"` — 음료 사이즈 S, M, L 중 하나. 손님이 말하지 않으면 M. 디저트는 무시
- `quantity: int = 1` — 개수
- `options: list[str] = []` — 옵션: 샷 추가, 디카페인 변경, 귀리우유 변경, 두유 변경, 시럽 추가. 샷을 2번 추가하면 '샷 추가'를 두 번 넣는다
- `tumbler: bool = False` — 개인 텀블러를 쓰면 true (음료만 할인)

## 금액 계산: `price_order(items) -> (줄 목록, 합계, 문제 목록)`
- 한 개 가격: 음료는 menu.json의 `prices[size]`, 디저트는 `prices["기본"]`. 사이즈는 앞뒤 공백을 지우고 대문자로 바꿔 쓴다.
- 메뉴에 없는 이름은 문제 목록에 `'{이름}'은(는) 메뉴에 없습니다.`를 넣고 건너뛴다.
- 없는 사이즈는 문제 목록에 `{메뉴}은(는) {사이즈} 사이즈가 없습니다(가능: M, L).`처럼 넣고 건너뛴다.
- 옵션 글자에 다음 말이 들어 있으면 그 옵션으로 본다: 샷 → 샷 추가, 디카페인 → 디카페인 변경, 귀리 또는 오트 → 귀리우유 변경, 두유 → 두유 변경, 시럽 → 시럽 추가.
- 옵션 가격은 store_rules.json의 `options`. `applies_to`가 "커피"면 category가 커피인 메뉴만, "우유가 들어간 음료"면 milk가 true인 메뉴만, "모든 음료"면 음료만 된다. 안 되는 옵션은 문제 목록에 `{메뉴}에는 '{옵션}'을(를) 할 수 없습니다.`를 넣고 가격에 더하지 않는다.
- 텀블러는 음료일 때만 한 잔마다 `tumbler_discount_per_drink`를 뺀다.
- 줄 형식: `- 카페라떼 L (샷 추가 +600원, 텀블러 할인 -400원): 5,300원 × 2 = 10,600원` (붙은 옵션·할인이 없으면 괄호를 쓰지 않고, 디저트는 사이즈 없이 이름만)

## 도구 5개
1. `calculate_order(items: list[OrderItem])` — 줄 목록과 마지막 줄 `합계: N원`. 문제가 있으면 끝에 `확인 필요: ...`를 붙인다.
   - 설명(docstring): "주문 금액을 계산한다. 사이즈, 옵션(샷 추가 등), 텀블러 할인을 반영해 메뉴별 금액과 합계를 돌려준다."
2. `check_open(day: str = "", time: str = "")` — 특정 요일·시각에 주문할 수 있는지 확인한다.
   - day: '월요일'~'일요일', '평일', '주말', '공휴일' 중 하나. time: '21:40'처럼 24시간 형식. 둘 다 비면 지금 요일과 시각을 쓴다.
   - day에 토요일, 일요일, 주말, 공휴일 중 하나가 들어 있으면 "주말·공휴일", 아니면 "평일" 영업시간(store_rules.json의 hours)을 쓴다.
   - 라스트오더 = 닫는 시각 − last_order_minutes_before_close
   - 상태 문장: 여는 시각 전이면 "문을 열기 전이라 주문할 수 없습니다.", 닫는 시각 이후면 "문을 닫은 뒤라 주문할 수 없습니다.", 라스트오더 이후면 "영업 중이지만 라스트오더가 지나 주문할 수 없습니다.", 그 밖에는 "영업 중이고 주문할 수 있습니다."
   - 돌려줄 글 형식: `평일 영업시간 07:30~22:00, 라스트오더 21:30. 21:40 기준: (상태 문장) 정기 휴무: (regular_holidays를 쉼표로). ※ 연말·명절 등 특별 영업시간은 공지사항을 따릅니다.` (day가 '평일'처럼 구분 이름 그대로면 괄호를 붙이지 않고, '토요일'이면 `토요일(주말·공휴일)`처럼 쓴다)
3. `check_delivery(area: str, items: list[OrderItem])` — 배달할 수 있는지와 배달비를 확인한다.
   - area에 delivery.areas의 동 이름이 들어 있지 않으면 `{area}은(는) 배달 지역이 아닙니다. 배달 지역: 모아동, 별빛동, 한빛동`
   - 주문에 menu.json의 delivery가 false인 메뉴가 있으면 `배달할 수 없는 메뉴가 있습니다: {메뉴들}. (배달 불가: {not_available})`
   - 그 밖에는 price_order로 금액을 계산해 줄 목록과 `주문 금액: N원`을 쓰고,
     - min_order보다 적으면 `최소 주문 금액 12,000원보다 적어 배달할 수 없습니다. N원 더 주문하면 배달됩니다.`
     - 아니면 `배달 가능. 배달비 3,000원, 총 결제 금액 N원. 배달 시간 10:00~21:00` (주문 금액이 free_delivery_over 이상이면 배달비를 `무료(25,000원 이상)`로 쓰고 총액에 더하지 않는다)
4. `check_stamps(current_stamps: int)` — 무료 음료까지 몇 잔 남았는지 계산한다. `스탬프 12개를 모으면 {reward}. ` 다음에, 쿠폰을 받을 수 있으면 `지금 N개라 무료 쿠폰 K장을 받을 수 있고, `를 넣고, 이어서 `다음 무료 음료까지 M잔 남았습니다. 음료 1잔에 스탬프 1개, 디저트는 스탬프가 없습니다.`
5. `recommend_menu(kind: str = "음료", caffeine_free: bool = False, max_sweetness: int | None = None, max_price: int | None = None, temperature: str = "", no_milk: bool = False, vegan: bool = False, popular_only: bool = False)` — 조건에 맞는 메뉴를 찾는다.
   - 설명(docstring)에 이 문장들을 넣는다: "추천할 때는 반드시 이 결과 안에서만 고른다." / "kind: '음료', '디저트', '전체' 중 하나" / "caffeine_free: 카페인이 전혀 없는 음료만 (소량도 뺀다)" / "max_sweetness: 단맛 상한. 0=달지 않음, 1=살짝, 2=달다, 3=아주 달다. '달지 않은'은 1" / "max_price: 최대 가격(원). 음료는 M 사이즈 가격 기준" / "temperature: 'HOT' 또는 'ICE'. 상관없으면 빈 문자열" / "no_milk: 우유가 들어가지 않은 음료만" / "vegan: 비건 메뉴만" / "popular_only: 가장 많이 팔리는 인기 메뉴만"
   - 거르는 기준: kind가 음료나 디저트면 그 type만. caffeine_free·max_sweetness·temperature·no_milk 중 하나라도 쓰면 디저트는 뺀다. caffeine_free는 caffeine이 "없음"인 것만, max_sweetness는 sweetness 이하, max_price는 M 가격(없으면 기본 가격) 이하, temperature는 temperatures에 들어 있는 것, no_milk는 milk가 false인 것, vegan·popular_only는 그 값이 true인 것만. reservation_only가 true인 메뉴는 늘 뺀다.
   - 결과: 첫 줄 `조건에 맞는 메뉴:` 다음에 메뉴마다 한 줄. 음료: `- 아메리카노 (S 3,500원 · M 4,000원 · L 4,600원 / HOT/ICE, 카페인 있음, 단맛 0, 우유 없음, 비건, 인기)`, 디저트: `- 비건 바나나 머핀 (4,200원 / 비건)`. 꼬리표는 해당할 때만 비건, 인기, 겨울 시즌, 배달 불가 순서로 붙인다.
   - 맞는 메뉴가 없으면 `조건에 맞는 메뉴가 없습니다.`

## 확인
아래 명령을 실행해 결과를 확인한다 (LLM을 부르지 않는다).
```
python -c "
from chatbot.cafe_tools import calculate_order, check_delivery, check_stamps, check_open, recommend_menu
print(calculate_order.invoke({'items':[{'name':'아이스 카페라떼','size':'L','quantity':2},{'name':'뉴욕 치즈케이크'}]}))
print(check_delivery.invoke({'area':'모아동','items':[{'name':'아메리카노','quantity':2}]}))
print(check_stamps.invoke({'current_stamps':9}))
print(check_open.invoke({'day':'평일','time':'21:40'}))
print(recommend_menu.invoke({'caffeine_free':True,'temperature':'HOT'}))
"
```
기대하는 결과: 합계 16,700원 / 4,000원 더 주문하면 배달 / 3잔 남음 / 라스트오더가 지나 주문할 수 없음 / 고구마 라떼, 캐모마일 티, 유자 캐모마일 티

## 끝나면
- 바꾸거나 만든 파일 이름과 확인 결과를 3줄 이내로 알려 줘.
- 요구사항에 없는 기능, 파일, 패키지는 추가하지 마. 모호한 점이 있으면 추측하지 말고 물어봐 줘.
