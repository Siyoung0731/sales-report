"""판매 데이터로 지역별·월별 매출 합계 표를 만들어 엑셀로 저장하는 프로그램이에요.

- 입력 파일: data/sales_2026.xlsx (원본은 읽기만 하고 고치지 않아요)
- 결과 파일: output/report.xlsx
  - 첫 번째 시트 "원본": 읽어 온 판매 데이터 그대로
  - 두 번째 시트 "지역별 월별 합계": 행은 지역, 열은 월(1~6월), 값은 매출 합계
  - 세 번째 시트 "상품별 매출": 상품별 매출 합계를 큰 순서로 정렬 (상위 10개는 노란색)
"""

from pathlib import Path

import pandas as pd
from openpyxl.styles import PatternFill

from ui import console, new_table, show_header, show_info, show_success, won

# 이 파일이 있는 폴더를 기준으로 경로를 정해요.
BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "data" / "sales_2026.xlsx"
OUTPUT_PATH = BASE_DIR / "output" / "report.xlsx"

# 표에 넣을 월 (1월~6월)
MONTHS = [1, 2, 3, 4, 5, 6]

# 노란색으로 칠할 상위 상품 개수
TOP_COUNT = 10

# 상위 상품 행에 칠할 노란색
YELLOW_FILL = PatternFill(fill_type="solid", start_color="FFFF00", end_color="FFFF00")


def load_sales(path):
    """엑셀 파일에서 판매 데이터를 읽어 표(DataFrame)로 돌려줘요."""
    sales = pd.read_excel(path, sheet_name="판매", engine="openpyxl")
    # 날짜 열을 날짜 형식으로 바꿔요. (월을 뽑아낼 때 필요해요)
    sales["날짜"] = pd.to_datetime(sales["날짜"])
    return sales


def make_region_month_table(sales):
    """행은 지역, 열은 월, 값은 매출 합계인 표를 만들어요."""
    # 원본을 건드리지 않도록 복사본에 '월' 열을 추가해요.
    data = sales.copy()
    data["월"] = data["날짜"].dt.month

    # pivot_table: 지역(행) × 월(열)로 묶어서 매출을 더해요.
    # 어떤 지역에 어떤 달 판매가 없으면 0으로 채워요.
    table = data.pivot_table(
        index="지역", columns="월", values="매출", aggfunc="sum", fill_value=0
    )

    # 1~6월이 모두 순서대로 나오게 맞추고, 열 이름을 '1월' 같은 글자로 바꿔요.
    table = table.reindex(columns=MONTHS, fill_value=0)
    table.columns = [f"{month}월" for month in MONTHS]
    return table


def make_product_table(sales):
    """상품별 매출 합계를 구해서, 매출이 큰 순서로 정렬한 표를 만들어요."""
    # groupby: 같은 상품끼리 묶어서 매출을 더해요.
    totals = sales.groupby("상품")["매출"].sum()
    # 매출이 큰 상품이 위로 오게 정렬해요.
    totals = totals.sort_values(ascending=False)
    # 상품 이름을 일반 열로 꺼내서 '상품', '매출 합계' 두 열짜리 표로 만들어요.
    return totals.reset_index().rename(columns={"매출": "매출 합계"})


def highlight_top_rows(sheet, count):
    """시트의 위에서부터 count개 행(제목 줄 제외)을 노란색으로 칠해요."""
    # 1번 줄은 제목이라서, 2번 줄부터 칠해요.
    for row in sheet.iter_rows(min_row=2, max_row=count + 1):
        for cell in row:
            cell.fill = YELLOW_FILL


def format_sheet(sheet, money_columns):
    """엑셀 시트를 보기 좋게 다듬어요: 열 너비를 넓히고, 금액에 쉼표를 넣어요."""
    for column_cells in sheet.columns:
        letter = column_cells[0].column_letter
        sheet.column_dimensions[letter].width = 14
        # 금액 열이면 숫자 형식을 '#,##0'(천 단위 쉼표)으로 바꿔요.
        if column_cells[0].value in money_columns:
            for cell in column_cells[1:]:
                cell.number_format = "#,##0"


def save_report(sales, table, products, path):
    """원본 데이터, 지역별 월별 합계, 상품별 매출을 시트 세 개로 나누어 저장해요."""
    # output 폴더가 없으면 만들어요.
    path.parent.mkdir(exist_ok=True)

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        # 첫 번째 시트: 원본 데이터
        sales.to_excel(writer, sheet_name="원본", index=False)
        # 두 번째 시트: 지역별 월별 합계 (지역 이름이 첫 열에 들어가요)
        table.to_excel(writer, sheet_name="지역별 월별 합계", index_label="지역")
        # 세 번째 시트: 상품별 매출 (큰 순서)
        products.to_excel(writer, sheet_name="상품별 매출", index=False)

        # 날짜는 시간 없이 '2026-01-01'처럼 보이게 해요.
        raw_sheet = writer.sheets["원본"]
        for cell in raw_sheet["A"][1:]:
            cell.number_format = "yyyy-mm-dd"

        format_sheet(raw_sheet, ["단가", "매출"])
        format_sheet(writer.sheets["지역별 월별 합계"], list(table.columns))

        product_sheet = writer.sheets["상품별 매출"]
        format_sheet(product_sheet, ["매출 합계"])
        # 상품 이름이 길어서 첫 번째 열은 더 넓게 해요.
        product_sheet.column_dimensions["A"].width = 22
        # 상위 10개 상품 행을 노란색으로 칠해요.
        highlight_top_rows(product_sheet, TOP_COUNT)


def show_region_month_table(table):
    """지역별 월별 매출 합계를 화면에 표로 보여 줘요."""
    screen = new_table("지역별 월별 매출 합계 (원)", show_footer=True)

    # 첫 번째 열은 지역 이름, 아래쪽 합계 줄에는 '합계'라고 써요.
    screen.add_column("지역", style="label", footer="합계")
    # 월마다 열을 하나씩 만들고, 아래쪽에 그 달의 합계를 넣어요.
    for month in table.columns:
        screen.add_column(month, justify="right", style="money",
                          footer=won(table[month].sum()))
    # 맨 오른쪽에는 지역별 6개월 합계 열을 넣어요.
    screen.add_column("합계", justify="right", style="accent",
                      footer=won(table.to_numpy().sum()))

    for region, row in table.iterrows():
        cells = [won(value) for value in row]
        screen.add_row(region, *cells, won(row.sum()))

    console.print(screen)


def show_product_table(products):
    """상품별 매출을 화면에 표로 보여 줘요. 상위 상품은 노란색으로 칠해요."""
    screen = new_table(f"상품별 매출 (큰 순서, 상위 {TOP_COUNT}개 강조)")
    screen.add_column("순위", justify="right", style="muted")
    screen.add_column("상품", style="label")
    screen.add_column("매출 합계(원)", justify="right", style="money")

    # zip: 상품 이름과 매출 합계를 한 쌍씩 꺼내요.
    # enumerate(..., start=1): 순위를 1부터 세요.
    pairs = zip(products["상품"], products["매출 합계"])
    for rank, (name, amount) in enumerate(pairs, start=1):
        # 상위 상품이면 엑셀처럼 노란색 줄로 보여 줘요.
        style = "highlight" if rank <= TOP_COUNT else None
        screen.add_row(str(rank), name, won(amount), style=style)

    console.print(screen)


def main():
    sales = load_sales(DATA_PATH)
    table = make_region_month_table(sales)
    products = make_product_table(sales)
    save_report(sales, table, products, OUTPUT_PATH)

    # 화면에도 결과를 보여 줘요. (금액에 쉼표를 넣어서)
    show_header("판매 보고서 (엑셀 저장)", f"입력 파일: {DATA_PATH.name}")
    start = sales["날짜"].min().date()
    end = sales["날짜"].max().date()
    show_info("기간", f"[date]{start} ~ {end}[/]")
    show_info("건수", f"[number]{len(sales):,}건[/]")
    show_info("총매출", f"[money]{won(table.to_numpy().sum())}원[/]")
    console.print()

    show_region_month_table(table)
    console.print()
    show_product_table(products)
    console.print()
    show_success("엑셀 보고서를 저장했어요:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
