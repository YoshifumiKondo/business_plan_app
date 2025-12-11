import streamlit as st
from utils.data_manager import load_data, save_data
from utils.calculations import calculate_office_metrics

st.set_page_config(page_title="レンタルオフィス | 計画システム", layout="wide")
load_data()
data = st.session_state.app_data["rental_office"]

st.header("🏢 レンタルオフィス事業")

c1, c2 = st.columns(2)
with c1:
    st.subheader("個室オフィス")
    data["private_office_count"] = st.number_input("部屋数", value=data["private_office_count"])
    data["private_office_monthly_fee"] = st.number_input("月額料金", value=data["private_office_monthly_fee"])
    data["private_office_occupancy_rate"] = st.slider("個室稼働率", 0.0, 100.0, value=data["private_office_occupancy_rate"])
with c2:
    st.subheader("シェアオフィス")
    data["shared_office_desks"] = st.number_input("席数", value=data["shared_office_desks"])
    data["shared_office_monthly_fee"] = st.number_input("シェア月額", value=data["shared_office_monthly_fee"])

if st.button("設定を保存"):
    save_data()

res = calculate_office_metrics(data)
st.metric("月間予想売上", f"¥{res['monthly']:,.0f}")