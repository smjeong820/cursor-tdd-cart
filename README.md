# Cart Discount TDD Practice

## 목적

이 프로젝트는 **장바구니 할인 계산 로직**을 TDD(Test-Driven Development) 방식으로 구현하는 연습 프로젝트입니다.

모든 테스트와 구현은 **계약 ID**(`INV-*`, `E-*`)를 기준으로 추적합니다. 계약 ID는 테스트와 구현을 잇는 **「추적의 못」**이며, 사람 개발자와 AI 코딩 에이전트가 함께 참고하는 프로젝트 지도입니다.

**현재 단계: RED 준비 단계** — 계약별 실패 테스트를 작성하기 전·작성 중인 상태입니다. 구현 완료를 전제로 하지 않습니다.

## 핵심 원칙

1. **ID에 없는 동작은 만들지 않는다.** 계약 표에 명시된 규칙만 테스트하고 구현한다.
2. **테스트가 먼저다.** 구현보다 실패하는 테스트가 항상 앞선다.
3. **RED → GREEN → REFACTOR** 순서를 따른다.
   - RED: `tests/`만 수정. `src/`는 건드리지 않는다.
   - GREEN: 해당 계약 ID를 만족하는 최소 구현만 작성한다.
   - REFACTOR: 전부 통과한 뒤에만 구조를 개선한다.
4. **과잉 구현을 금지한다.** 요청·계약에 없는 기능, 예외, 정책을 추가하지 않는다.

## 계약 ID 목록

| ID    | 계약(불변식 / 에러)                                                 | 근거 레벨 | 계층        |
| ----- | ------------------------------------------------------------ | ----- | --------- |
| INV-1 | `subtotal(items) == Σ(price × qty)`                          | —     | Entity    |
| INV-2 | `amount ≥ 50000 → round(amount×0.9)` / `< 50000 → 그대로` 경계 포함 | L1    | Entity    |
| INV-3 | `final = 문턱할인 적용 후, VIP면 round(×0.95)`. 순서 문턱→VIP 고정         | L2    | Entity    |
| INV-4 | 모든 입력에서 `0 ≤ final_total ≤ subtotal`. 할인은 금액을 늘리지 않는다        | L3    | Entity    |
| E-1   | `items is None → TypeError`                                  | L0    | Boundary* |
| E-2   | `price` 또는 `qty`가 음수 → `ValueError`, 인덱스 포함                  | L0    | Boundary* |

## 계약 ID 설명

### INV-1

소계(`subtotal`)는 장바구니 항목 각각의 `price × qty` 합과 항상 같아야 한다.

### INV-2

문턱 할인: 금액이 50,000 이상이면 `round(amount × 0.9)`를 적용하고, 50,000 미만이면 원래 금액을 그대로 반환한다. 경계값 50,000은 할인이 적용되는 쪽에 포함한다.

### INV-3

최종 금액은 **문턱 할인을 먼저** 적용한 뒤, VIP 고객이면 `round(× 0.95)`를 적용한다. 적용 순서는 문턱 → VIP로 고정한다.

### INV-4

모든 유효 입력에서 최종 금액(`final_total`)은 0 이상이며 소계(`subtotal`) 이하여야 한다. 할인은 금액을 늘리지 않는다.

### E-1

`items`가 `None`이면 `TypeError`를 발생시킨다.

### E-2

항목의 `price` 또는 `qty`가 음수이면, 해당 인덱스를 포함한 `ValueError`를 발생시킨다.

## 계층 의미

### Entity

`src/cart.py`에 위치하는 **순수 도메인 계산 로직** 계층이다. Flask 등 Boundary 프레임워크를 import하지 않는다. `INV-*` 불변식은 이 계층에서 검증·구현한다.

### Boundary*

입력 검증에 가까운 규칙(`E-*`)이다. 본 실습에서는 별도 Boundary 모듈 없이 **도메인 함수 진입점**에서 `items` 유효성과 음수 값을 검증한다.

## 예상 파일 구조

```text
.
├── README.md
├── src/
│   └── cart.py
└── tests/
    └── test_cart.py
```

## TDD 진행 순서

1. **RED** — 계약 ID별 실패 테스트를 `tests/test_cart.py`에 작성한다. 이 단계에서는 `src/`를 수정하지 않는다.
2. **GREEN** — 실패를 통과시키는 **최소 구현**만 `src/cart.py`에 추가한다. 구현 줄에는 충족한 계약 ID를 주석으로 단다.
3. **REFACTOR** — 모든 테스트가 통과한 상태에서만 구조를 개선한다. 리팩터 전후 `pytest -q`로 동작 불변을 확인한다.

## REFACTOR 계획 (Track B · subtotal)

`subtotal`이 E-1(`TypeError`) 검증, E-2(`ValueError`) 검증, INV-1 합산을 한 함수에서 처리하고 있다. 다음 REFACTOR에서는 **E-2 검증만** `_validate_line_items(items)`로 추출하여 Mixed Responsibilities를 완화한다. E-1 검증은 `subtotal`에 그대로 둔다.

### 범위

- **변경 파일:** `src/cart.py`만 (`tests/` 수정 없음)
- **추출 대상:** 음수 `price` / `qty` 검증(E-2) → `_validate_line_items(items)`
- **제외:** `sum()` 변환, 상수 추출, `apply_threshold_discount` / `final_total` / `THRESHOLD` 관련 작업

### 동작 불변 체크리스트

리팩터 전후 `pytest -q`로 아래가 그대로인지 확인한다.

- E-1: `items is None` → `TypeError`
- E-2: 음수 항목 → `ValueError`(인덱스 메시지 포함)
- INV-1: 유효 입력 합계 7000 등 기존 합산 결과 유지

### 완료 기준

- 리팩터 **전후** `pytest -q` 전부 GREEN
- 예상 diff: `cart.py` +3~5줄

## 테스트 실행

```bash
pytest -q
```

`-q`는 **quiet mode**로, 테스트 결과를 간략하게 출력한다.

## 구현 금지 사항

- 할인 정책 추가 금지
- 쿠폰, 세금, 배송비, 포인트 기능 추가 금지
- ID에 없는 예외 처리 추가 금지
- UI, CLI, DB, API 코드 추가 금지
