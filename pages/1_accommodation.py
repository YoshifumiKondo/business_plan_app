import streamlit as st
from utils.data_manager import load_data, save_data

st.set_page_config(page_title="宿泊事業 | 計画システム", layout="wide")
load_data()

data = st.session_state.app_data["accommodation"]

st.header("🏨 宿泊事業売上計画")

# 営業日
st.subheader("営業日 & モード設定")
days = ["月", "火", "水", "木", "金", "土", "日"]
cols = st.columns(7)
for i, col in enumerate(cols):
    with col:
        data["operating_days"][i] = st.checkbox(days[i], value=data["operating_days"][i], key=f"op_{i}")
        data["daily_operation_modes"][i] = st.selectbox("モード", ["normal", "floor_rental"], index=0 if data["daily_operation_modes"][i]=="normal" else 1, key=f"mode_{i}")

# 4人部屋
st.subheader("4人部屋設定")
c1, c2 = st.columns(2)
with c1:
    data["four_person_rooms"] = st.number_input("部屋数", value=data["four_person_rooms"])
    data["four_person_price"] = st.number_input("料金/人", value=data["four_person_price"])
with c2:
    data["four_person_occupancy_rate"] = st.slider("稼働率(%)", 0.0, 100.0, value=data["four_person_occupancy_rate"])
    data["four_person_distribution"] = st.slider("客数分配率(%)", 0.0, 100.0, value=data["four_person_distribution"])

# ドミトリー
st.subheader("ドミトリー設定")
c3, c4 = st.columns(2)
with c3:
    data["dormitory_beds"] = st.number_input("ベッド数", value=data["dormitory_beds"])
    data["dormitory_price"] = st.number_input("料金/人", value=data["dormitory_price"])
with c4:
    data["dormitory_occupancy_rate"] = st.slider("ドミトリー稼働率(%)", 0.0, 100.0, value=data["dormitory_occupancy_rate"])

# 貸切
st.subheader("貸切モード設定")
data["floor_rental_min_guests"] = st.number_input("最低保証人数", value=data["floor_rental_min_guests"])
data["floor_rental_price_per_guest"] = st.number_input("貸切単価", value=data["floor_rental_price_per_guest"])

if st.button("設定を保存"):
    save_data()
    st.success("保存しました")

from utils.calculations import calculate_accommodation_metrics
res = calculate_accommodation_metrics(data)
st.metric("月間予想売上", f"¥{res['monthly']:,.0f}")