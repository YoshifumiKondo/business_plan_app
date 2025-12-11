import streamlit as st
from utils.data_manager import load_data, save_data
from utils.calculations import calculate_restaurant_metrics, calculate_accommodation_metrics

st.set_page_config(page_title="飲食事業 | 計画システム", layout="wide")
load_data()
data = st.session_state.app_data["restaurant"]
acc_data = st.session_state.app_data["accommodation"]

st.header("🍴 飲食事業売上計画")

data["is_linked_to_accommodation"] = st.toggle("宿泊事業と連動する", value=data["is_linked_to_accommodation"])

st.subheader("基本設定")
c1, c2 = st.columns(2)
with c1:
    data["breakfast_price_guest"] = st.number_input("朝食料金(宿泊客)", value=data["breakfast_price_guest"])
    data["lunch_price_general"] = st.number_input("ランチ料金(一般)", value=data["lunch_price_general"])
with c2:
    data["breakfast_guest_ratio"] = st.slider("朝食喫食率(%)", 0.0, 100.0, value=data["breakfast_guest_ratio"])
    data["lunch_seat_turnover_rate"] = st.slider("ランチ回転率(%)", 0.0, 100.0, value=data["lunch_seat_turnover_rate"])

st.subheader("キッチン利用料")
data["kitchen_fee_bbq"] = st.number_input("BBQ利用料", value=data["kitchen_fee_bbq"])

if st.button("設定を保存"):
    save_data()
    st.success("保存しました")

# 計算表示
acc_res = calculate_accommodation_metrics(acc_data)
res = calculate_restaurant_metrics(data, acc_res["daily_guests"], acc_data["operating_days"])
st.metric("月間予想売上", f"¥{res['monthly']:,.0f}")