"""판매 데이터를 읽어서 요약 보고서를 표로 보여 주는 프로그램이에요.

- 입력 파일: data/sales_2026.xlsx (원본은 읽기만 하고 고치지 않아요)
- 화면 꾸미기: 공통 모듈 ui.py를 사용해요.
"""

from pathlib import Path

import pandas as pd

from ui import console, new_table, show_header, show_info, won

# 읽어 올 판매 데이터 파일 경로 (이 파일이 있는 폴더 기준)
DATA_PATH = Path(__file__).parent / "data" / "sales_2026.xlsx"


def load_sales(path):
    """엑셀 파일에서 판매 데이터를 읽어 표(DataFrame)로 돌려줘요."""
    sales = pd.read_excel(path, sheet_name="판매", engine="openpyxl")
    # 날짜 열을 날짜 형식으로 바꿔요. (월별로 묶을 때 필요해요)
    sales["날짜"] = pd.to_datetime(sales["날짜"])
    return sales


def summarize(sales, column):
    """column(예: '지역') 기준으로 묶어서 수량 합계와 매출 합계를 구해요."""
    summary = sales.groupby(column)[["수량", "매출"]].sum()
    # 매출이 큰 순서대로 정렬해요.
    return summary.sort_values("매출", ascending=False)


def make_table(title, summary, label, total_sales):
    """요약 결과를 rich 표로 만들어서 돌려줘요."""
    table = new_table(title, show_footer=True)

    # 열(column)을 만들어요. 숫자 열은 오른쪽 정렬해요.
    table.add_column(label, style="label", footer="합계")
    table.add_column("수량", justify="right", style="number",
                     footer=won(summary["수량"].sum()))
    table.add_column("매출(원)", justify="right", style="money",
                     footer=won(summary["매출"].sum()))
    table.add_column("비중", justify="right", style="accent", footer="100.0%")

    # 한 줄씩 표에 넣어요.
    for name, row in summary.iterrows():
        share = row["매출"] / total_sales * 100
        table.add_row(str(name), won(row["수량"]), won(row["매출"]), f"{share:.1f}%")

    return table


def main():
    sales = load_sales(DATA_PATH)
    total_sales = sales["매출"].sum()

    # 보고서 기준을 먼저 알려 줘요.
    start = sales["날짜"].min().date()
    end = sales["날짜"].max().date()
    show_header("판매 보고서", f"입력 파일: {DATA_PATH.name}")
    show_info("기간", f"[date]{start} ~ {end}[/]")
    show_info("건수", f"[number]{len(sales):,}건[/]")
    show_info("총매출", f"[money]{won(total_sales)}원[/]")
    show_info("빈 값이 있는 줄 수", f"[number]{int(sales.isna().any(axis=1).sum())}[/]")
    console.print()

    # 1) 지역별 요약
    by_region = summarize(sales, "지역")
    console.print(make_table("지역별 매출", by_region, "지역", total_sales))
    console.print()

    # 2) 월별 요약 (날짜를 '2026-01' 같은 월 단위로 바꿔서 묶어요)
    sales["월"] = sales["날짜"].dt.strftime("%Y-%m")
    by_month = summarize(sales, "월").sort_index()  # 월은 시간 순서대로
    console.print(make_table("월별 매출", by_month, "월", total_sales))
    console.print()

    # 3) 상품별 요약 (매출 상위 10개만)
    by_product = summarize(sales, "상품").head(10)
    table = make_table("상품별 매출 TOP 10", by_product, "상품", total_sales)
    # TOP 10만 보여 주므로, 합계 줄도 10개 상품의 합계라는 뜻이에요.
    table.columns[0].footer = "TOP 10 합계"
    table.columns[3].footer = f"{by_product['매출'].sum() / total_sales * 100:.1f}%"
    console.print(table)


if __name__ == "__main__":
    main()
