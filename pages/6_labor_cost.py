import streamlit as st
from utils.data_manager import load_data, save_data

st.set_page_config(page_title="人件費管理 | 計画システム", layout="wide")
load_data()
data = st.session_state.app_data["labor_cost"]

st.header("👥 人件費管理")

# 簡易的な従業員追加UI（実運用ではより詳細なUIが必要）
with st.expander("従業員登録・編集"):
    name = st.text_input("氏名")
    b_type = st.selectbox("担当事業", ["accommodation", "restaurant", "wellness"])
    e_type = st.selectbox("雇用形態", ["full_time", "part_time"])
    wage = st.number_input("月給/時給", value=200000.0)
    
    if st.button("追加"):
        new_worker = {
            "id": f"W{len(data['workers'])+1:03}",
            "name": name,
            "business": b_type,
            "employment_type": e_type,
            "hourly_rate": wage if e_type == "part_time" else 0,
            "monthly_fixed_salary": wage if e_type == "full_time" else 0
        }
        data["workers"].append(new_worker)
        save_data()
        st.success("追加しました")

st.subheader("登録済み従業員一覧")
for w in data["workers"]:
    st.write(f"ID: {w['id']} | {w['name']} | {w['business']} | {w['employment_type']}")

st.info("※シフト管理機能と自動按分計算ロジックはこの画面で従業員マスタを整備した後に計算されます。")