import json
import os
import streamlit as st

DATA_FILE = "app_data.json"

def get_default_data():
    """デフォルトデータの定義"""
    return {
        # --- 宿泊事業 ---
        "accommodation": {
            "operating_days": [True] * 7,
            "four_person_rooms": 5,
            "four_person_capacity": 4,
            "four_person_price": 15000.0,
            "four_person_occupancy_rate": 60.0,
            "four_person_distribution": 40.0,
            "four_person_day_rates": [10.0, 10.0, 10.0, 20.0, 90.0, 95.0, 5.0],
            "dormitory_beds": 20,
            "dormitory_price": 5000.0,
            "dormitory_occupancy_rate": 5.0,
            "dormitory_day_rate": 5.0,
            "daily_operation_modes": ["normal", "normal", "normal", "normal", "floor_rental", "floor_rental", "normal"],
            "floor_rental_min_guests": 10,
            "floor_rental_price_per_guest": 12000.0,
        },
        # --- 飲食事業 ---
        "restaurant": {
            "is_linked_to_accommodation": True,
            "operating_days": [True] * 7,
            "kitchen_fee_breakfast": 100.0,
            "kitchen_fee_lunch": 100.0,
            "kitchen_fee_dinner": 100.0,
            "kitchen_fee_bbq": 200.0,
            "two_person_tables": 3,
            "four_person_tables": 5,
            # 朝食
            "breakfast_seat_turnover_rate": 85.0,
            "breakfast_operating_hours": 2.0,
            "breakfast_stay_time": 60,
            "breakfast_price_guest": 1000.0,
            "breakfast_price_general": 1500.0,
            "breakfast_guest_ratio": 90.0,
            "breakfast_general_service_ratio": 10.0,
            # 昼食
            "lunch_seat_turnover_rate": 55.0,
            "lunch_operating_hours": 4.0,
            "lunch_stay_time": 90,
            "lunch_price_guest": 1200.0,
            "lunch_price_general": 1800.0,
            "lunch_guest_ratio": 80.0,
            "lunch_general_service_ratio": 20.0,
            # 夕食
            "dinner_guest_ratio": 70.0,
            "dinner_bbq_ratio": 60.0,
            "dinner_kitchen_ratio": 40.0,
            "bbq_price_guest": 3000.0,
            "bbq_price_general": 4000.0,
            "kitchen_price_guest": 2500.0,
            "kitchen_price_general": 3500.0,
        },
        # --- ウェルネス事業 ---
        "wellness": {
            "operation_mode": "subscription",
            "operating_days": [True] * 7,
            # ジム
            "gym_open_hour": 7, "gym_open_minute": 0,
            "gym_close_hour": 22, "gym_close_minute": 0,
            "gym_stay_minutes": 90,
            "gym_operation_rate": 70.0,
            "gym_max_capacity": 30,
            "gym_capacity_rate": 60.0,
            # サウナ
            "sauna_open_hour": 7, "sauna_open_minute": 0,
            "sauna_close_hour": 22, "sauna_close_minute": 0,
            "sauna_operation_rate": 70.0,
            "male_stay_minutes": 60, "male_max_capacity": 15, "male_capacity_rate": 80.0,
            "female_stay_minutes": 60, "female_max_capacity": 15, "female_capacity_rate": 70.0,
            # サブスク
            "subscription_gym_only_members": 0, "subscription_gym_only_price": 8000.0,
            "subscription_sauna_only_members": 0, "subscription_sauna_only_price": 6000.0,
            "subscription_both_members": 0, "subscription_both_price": 12000.0,
            # 通常料金
            "normal_gym_price": 1500.0,
            "normal_male_sauna_price": 1000.0,
            "normal_female_sauna_price": 1000.0,
            "normal_both_price": 2000.0,
            # 混合設定
            "subscription_sales_ratio": 60.0,
            "general_use_allowed_days": [True] * 7,
            "day_rate": [100.0] * 7
        },
        # --- レンタルオフィス ---
        "rental_office": {
            "private_office_count": 5, "private_office_monthly_fee": 50000.0, "private_office_occupancy_rate": 80.0,
            "shared_office_desks": 10, "shared_office_monthly_fee": 20000.0, "shared_office_occupancy_rate": 60.0,
            "work_booth_count": 3, "work_booth_daily_hours": 8, "work_booth_hourly_rate": 500.0,
            "work_booth_daily_occupancy_rate": 40.0, "work_booth_monthly_operating_days": 22
        },
        # --- レンタルグラウンド ---
        "rental_ground": {
            "monthly_operating_days": 10, "daily_operating_hours": 8,
            "two_hour_price": 4000.0, "two_hour_distribution": 30.0, "two_hour_occupancy_rate": 60.0,
            "half_day_price": 8000.0, "half_day_distribution": 50.0, "half_day_occupancy_rate": 70.0,
            "full_day_price": 12000.0, "full_day_distribution": 20.0, "full_day_occupancy_rate": 80.0,
        },
        # --- 人件費 ---
        "labor_cost": {
            "workers": [
                {"id": "W001", "name": "山田太郎", "business": "accommodation", "employment_type": "full_time", "hourly_rate": 1200.0, "monthly_fixed_salary": 250000.0}
            ],
            "shifts": {} # { "W001": { "0": {"start": "09:00", "end": "18:00"}, ... } }
        },
        # --- 統合P&L ---
        "pl": {
            "accommodation_cogs_rate": 0.0, "restaurant_cogs_rate": 35.0, "wellness_cogs_rate": 0.0,
            "rental_office_cogs_rate": 0.0, "rental_ground_cogs_rate": 0.0,
            "accommodation_commute": 0.0, "restaurant_commute": 0.0, "wellness_commute": 0.0,
            "rental_office_commute": 0.0, "rental_ground_commute": 0.0,
            "total_outsourcing": 0.0, "total_advertising": 0.0, "total_sales_promotion": 0.0,
            "total_travel_expense": 0.0, "total_insurance": 0.0, "total_welfare_benefit": 0.0,
            "total_rent": 0.0, "total_commission": 0.0, "total_tax": 0.0, "total_lease": 0.0,
            # 個別入力などが必要な場合はここに追加
        }
    }

def load_data():
    """データの読み込み（なければ初期化）"""
    if "app_data" not in st.session_state:
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                st.session_state.app_data = json.load(f)
        else:
            st.session_state.app_data = get_default_data()
            save_data()

def save_data():
    """データの保存"""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(st.session_state.app_data, f, ensure_ascii=False, indent=2)

def update_data(category, key, value):
    """データの更新と保存"""
    st.session_state.app_data[category][key] = value
    save_data()