import streamlit as st
import pandas as pd
from utils.data_manager import load_data, save_data, update_data
from utils.calculations import (
    calculate_accommodation_metrics, calculate_restaurant_metrics,
    calculate_wellness_metrics, calculate_office_metrics, calculate_ground_metrics
)
from utils.exporters import generate_html_summary, export_to_excel

# 設定
st.set_page_config(page_title="複合事業売上計画システム", page_icon="📊", layout="wide")
load_data()

st.title("📊 複合事業売上計画システム - 統合ダッシュボード")

# データ取得
data = st.session_state.app_data

# --- 売上計算実行 ---
acc_metrics = calculate_accommodation_metrics(data["accommodation"])
res_metrics = calculate_restaurant_metrics(data["restaurant"], acc_metrics["daily_guests"], data["accommodation"]["operating_days"])
wel_metrics = calculate_wellness_metrics(data["wellness"])
off_metrics = calculate_office_metrics(data["rental_office"])
gnd_metrics = calculate_ground_metrics(data["rental_ground"])

# --- 統合P&Lデータ構築 ---
pl_data = data["pl"]
revenues = {
    "accommodation": acc_metrics["monthly"],
    "restaurant": res_metrics["monthly"],
    "wellness": wel_metrics["monthly"],
    "rental_office": off_metrics["monthly"],
    "rental_ground": gnd_metrics["monthly"]
}
total_rev = sum(revenues.values())

# 原価計算
cogs = {
    "accommodation": revenues["accommodation"] * (pl_data["accommodation_cogs_rate"] / 100),
    "restaurant": revenues["restaurant"] * (pl_data["restaurant_cogs_rate"] / 100),
    "wellness": revenues["wellness"] * (pl_data["wellness_cogs_rate"] / 100),
    "rental_office": revenues["rental_office"] * (pl_data["rental_office_cogs_rate"] / 100),
    "rental_ground": revenues["rental_ground"] * (pl_data["rental_ground_cogs_rate"] / 100),
}
total_cogs = sum(cogs.values())

# 管理費 (均等配分)
admin_fixed_items = [
    "total_outsourcing", "total_advertising", "total_sales_promotion",
    "total_travel_expense", "total_insurance", "total_welfare_benefit",
    "total_rent", "total_commission", "total_tax", "total_lease"
]
total_admin_fixed = sum(pl_data[k] for k in admin_fixed_items)

# 簡易的な営業利益
operating_profit = total_rev - total_cogs - total_admin_fixed # ※人件費は簡易化のためここでは省略（実際はpages/labor_cost.pyの結果を連携）

# --- UI表示 ---
col_l, col_r = st.columns([2, 1])

with col_l:
    st.subheader("💰 月間統合損益計算書 (概算)")
    
    df_pl = pd.DataFrame({
        "科目": ["売上高", "売上原価", "売上総利益", "販管費(固定)", "営業利益"],
        "金額": [total_rev, total_cogs, total_rev - total_cogs, total_admin_fixed, operating_profit]
    })
    df_pl["金額"] = df_pl["金額"].apply(lambda x: f"¥{x:,.0f}")
    st.dataframe(df_pl, use_container_width=True)

    # グラフ
    st.bar_chart(pd.DataFrame.from_dict(revenues, orient='index', columns=['売上']))

with col_r:
    st.subheader("⚙️ 管理費設定 (合計額)")
    with st.form("admin_cost_form"):
        for item in admin_fixed_items:
            # ラベル整形
            label = item.replace("total_", "").replace("_", " ").title()
            pl_data[item] = st.number_input(label, value=pl_data[item])
        
        if st.form_submit_button("保存"):
            save_data()
            st.rerun()

# --- サマリーとエクスポート ---
st.markdown("---")
st.subheader("📤 エクスポート")
c1, c2, c3 = st.columns(3)
with c1:
    html_data = generate_html_summary(data)
    st.download_button("Word互換HTMLをDL", html_data, "summary.html", "text/html")
with c2:
    excel_data = export_to_excel(df_pl)
    st.download_button("ExcelをDL", excel_data, "business_plan.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

with st.expander("📋 事業設定サマリーを表示"):
    st.json(data)