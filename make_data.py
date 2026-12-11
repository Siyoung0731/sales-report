"""연습용 가짜 판매 데이터를 만들어서 엑셀 파일로 저장하는 프로그램이에요.

- 사용 버전: pandas 2.3.3, openpyxl 3.1.5 (uv.lock 기준)
- 결과 파일: data/sales_2026.xlsx
- 시드(seed)를 고정해서, 실행할 때마다 똑같은 데이터가 나와요.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from ui import console, new_table, show_header, show_success

# 난수(무작위 숫자)의 시작점이에요. 이 숫자가 같으면 항상 같은 데이터가 나와요.
SEED = 42

# 만들 데이터 개수
ROW_COUNT = 1000

# 판매 기간
START_DATE = "2026-01-01"
END_DATE = "2026-06-30"

# 판매 지역
REGIONS = ["서울", "부산", "대구", "인천", "광주"]

# 상품 이름과 단가(원). 상품마다 단가는 항상 같아요.
PRODUCTS = {
    "USB-C 충전 케이블": 9900,
    "라이트닝 케이블": 12900,
    "고속 충전기 25W": 19900,
    "고속 충전기 65W": 39900,
    "무선 충전 패드": 24900,
    "보조배터리 10000mAh": 29900,
    "보조배터리 20000mAh": 45900,
    "블루투스 이어폰": 59000,
    "유선 이어폰": 15900,
    "스마트폰 케이스": 13900,
    "강화유리 보호필름": 8900,
    "태블릿 거치대": 21900,
    "차량용 휴대폰 거치대": 17900,
    "무선 마우스": 25900,
    "블루투스 키보드": 49900,
    "마우스 패드": 7900,
    "USB 허브": 27900,
    "HDMI 케이블": 11900,
    "노트북 파우치": 32900,
    "스마트워치 스트랩": 16900,
}

# 결과를 저장할 파일 경로 (이 파일이 있는 폴더 기준)
OUTPUT_PATH = Path(__file__).parent / "data" / "sales_2026.xlsx"


def make_sales_data(rng):
    """무작위로 판매 데이터 표(DataFrame)를 만들어서 돌려줘요."""
    # 기간 안의 모든 날짜 목록 (1월 1일 ~ 6월 30일, 하루 간격)
    all_dates = pd.date_range(START_DATE, END_DATE, freq="D")

    product_names = list(PRODUCTS.keys())

    # 각 열에 들어갈 값을 ROW_COUNT개씩 무작위로 뽑아요.
    dates = rng.choice(all_dates, size=ROW_COUNT)
    regions = rng.choice(REGIONS, size=ROW_COUNT)
    products = rng.choice(product_names, size=ROW_COUNT)
    # integers(1, 11)은 1부터 10까지의 정수를 뽑아요. (11은 포함 안 됨)
    quantities = rng.integers(1, 11, size=ROW_COUNT)

    # 상품 이름으로 단가를 찾아와요.
    prices = [PRODUCTS[name] for name in products]

    sales = pd.DataFrame(
        {
            "날짜": dates,
            "지역": regions,
            "상품": products,
            "수량": quantities,
            "단가": prices,
        }
    )

    # 매출 = 수량 × 단가
    sales["매출"] = sales["수량"] * sales["단가"]

    # 날짜 순서대로 정렬하고, 줄 번호를 0부터 다시 매겨요.
    sales = sales.sort_values("날짜").reset_index(drop=True)

    # 시간(00:00:00) 없이 날짜만 남겨요.
    sales["날짜"] = sales["날짜"].dt.date

    return sales


def save_to_excel(sales, path):
    """표를 엑셀 파일로 저장해요."""
    # data 폴더가 없으면 만들어요.
    path.parent.mkdir(parents=True, exist_ok=True)
    # index=False: 왼쪽의 줄 번호는 엑셀에 저장하지 않아요.
    sales.to_excel(path, index=False, sheet_name="판매", engine="openpyxl")


def show_preview(sales, count=5):
    """판매 데이터의 앞부분(count줄)을 예쁜 표로 터미널에 보여줘요."""
    # 표 모양(테두리, 제목 줄 색 등)은 ui.py에서 정한 대로 만들어져요.
    table = new_table(f"판매 데이터 미리보기 (앞 {count}건)")

    # 열(column) 만들기. 숫자는 오른쪽 정렬해야 자릿수가 맞아서 보기 좋아요.
    # style에 쓴 "date", "label" 같은 이름은 ui.py의 테마에 정해 둔 색이에요.
    table.add_column("날짜", style="date")
    table.add_column("지역", style="label")
    table.add_column("상품")
    table.add_column("수량", justify="right", style="number")
    table.add_column("단가(원)", justify="right", style="money")
    table.add_column("매출(원)", justify="right", style="money")

    # 앞에서부터 count줄만 꺼내서 표에 한 줄씩 넣어요.
    for row in sales.head(count).itertuples(index=False):
        table.add_row(
            str(row.날짜),
            row.지역,
            row.상품,
            f"{row.수량:,}",
            f"{row.단가:,}",  # 천 단위 쉼표 넣기 (예: 19900 → 19,900)
            f"{row.매출:,}",
        )

    console.print(table)


def main():
    # 시드를 넣어서 난수 생성기를 만들어요.
    rng = np.random.default_rng(SEED)

    show_header("연습용 판매 데이터 만들기", f"시드 {SEED}, {ROW_COUNT:,}건, {START_DATE} ~ {END_DATE}")

    sales = make_sales_data(rng)
    save_to_excel(sales, OUTPUT_PATH)

    # [number]...[/] 처럼 쓰면 그 부분만 테마에 정한 색으로 바뀌어요.
    show_success(f"[number]{len(sales):,}건[/]의 판매 데이터를 저장했어요:", OUTPUT_PATH)
    console.print()
    show_preview(sales)


if __name__ == "__main__":
    main()
