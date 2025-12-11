import streamlit as st
from utils.data_manager import load_data, save_data
from utils.calculations import calculate_ground_metrics

st.set_page_config(page_title="レンタルグラウンド | 計画システム", layout="wide")
load_data()
data = st.session_state.app_data["rental_ground"]

st.header("⚽ レンタルグラウンド事業")

data["monthly_operating_days"] = st.number_input("月間営業日数", value=data["monthly_operating_days"])

c1, c2, c3 = st.columns(3)
with c1:
    st.write("2時間貸し")
    data["two_hour_price"] = st.number_input("料金(2h)", value=data["two_hour_price"])
    data["two_hour_occupancy_rate"] = st.slider("稼働率(2h)", 0.0, 100.0, value=data["two_hour_occupancy_rate"])
with c2:
    st.write("半日貸し")
    data["half_day_price"] = st.number_input("料金(半日)", value=data["half_day_price"])
with c3:
    st.write("1日貸し")
    data["full_day_price"] = st.number_input("料金(1日)", value=data["full_day_price"])

if st.button("設定を保存"):
    save_data()

res = calculate_ground_metrics(data)
st.metric("月間予想売上", f"¥{res['monthly']:,.0f}")