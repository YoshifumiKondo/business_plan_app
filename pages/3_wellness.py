import streamlit as st
from utils.data_manager import load_data, save_data
from utils.calculations import calculate_wellness_metrics

st.set_page_config(page_title="ウェルネス事業 | 計画システム", layout="wide")
load_data()
data = st.session_state.app_data["wellness"]

st.header("💪 ウェルネス事業売上計画")

data["operation_mode"] = st.selectbox("営業モード", ["subscription", "normal", "mixed"], index=["subscription", "normal", "mixed"].index(data["operation_mode"]))

st.subheader("サブスクリプション設定")
c1, c2, c3 = st.columns(3)
with c1:
    data["subscription_gym_only_members"] = st.number_input("ジム会員数", value=data["subscription_gym_only_members"])
    data["subscription_gym_only_price"] = st.number_input("ジム会員単価", value=data["subscription_gym_only_price"])
with c2:
    data["subscription_both_members"] = st.number_input("両方会員数", value=data["subscription_both_members"])
    data["subscription_both_price"] = st.number_input("両方会員単価", value=data["subscription_both_price"])

st.subheader("都度利用設定")
data["normal_gym_price"] = st.number_input("ジム都度利用料", value=data["normal_gym_price"])
data["gym_operation_rate"] = st.slider("ジム稼働率(%)", 0.0, 100.0, value=data["gym_operation_rate"])

if st.button("設定を保存"):
    save_data()
    st.success("保存しました")

res = calculate_wellness_metrics(data)
st.metric("月間予想売上", f"¥{res['monthly']:,.0f}")