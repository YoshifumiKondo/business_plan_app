def calculate_accommodation_metrics(data):
    """宿泊事業の計算"""
    weekly_sales = 0
    daily_details = []
    daily_guests = [] # 飲食連携用

    for day in range(7):
        if not data["operating_days"][day]:
            daily_details.append({"day": day, "guests": 0, "sales": 0})
            daily_guests.append(0)
            continue
        
        mode = data["daily_operation_modes"][day]
        if mode == "normal":
            fp_guests = (data["four_person_rooms"] * data["four_person_capacity"] * (data["four_person_occupancy_rate"] / 100) * (data["four_person_distribution"] / 100) * (data["four_person_day_rates"][day] / 100))
            fp_sales = fp_guests * data["four_person_price"]
            
            dm_guests = (data["dormitory_beds"] * (data["dormitory_occupancy_rate"] / 100) * (data["dormitory_day_rate"] / 100))
            dm_sales = dm_guests * data["dormitory_price"]
            
            total_guests = fp_guests + dm_guests
            total_sales = fp_sales + dm_sales
        else:
            total_guests = data["floor_rental_min_guests"]
            total_sales = total_guests * data["floor_rental_price_per_guest"]
        
        daily_details.append({"day": day, "guests": total_guests, "sales": total_sales})
        daily_guests.append(total_guests)
        weekly_sales += total_sales
        
    return {
        "weekly": weekly_sales,
        "monthly": weekly_sales * 4.33,
        "annual": weekly_sales * 4.33 * 12,
        "daily_guests": daily_guests
    }

def calculate_restaurant_metrics(r_data, acc_guests, acc_days):
    """飲食事業の計算"""
    weekly = {"breakfast": 0, "lunch": 0, "dinner": 0, "total": 0}
    
    for day in range(7):
        # 宿泊連動かつ宿泊休業なら休み
        if r_data["is_linked_to_accommodation"] and not acc_days[day]:
            continue
        if not r_data["operating_days"][day]:
            continue
            
        acc_guest = acc_guests[day] if r_data["is_linked_to_accommodation"] else 0
        
        # --- 朝食 ---
        bf_g_count = acc_guest * (r_data["breakfast_guest_ratio"] / 100)
        bf_g_sales = bf_g_count * r_data["breakfast_price_guest"]
        
        bf_cap = ((r_data["two_person_tables"] * 2 + r_data["four_person_tables"] * 4) * (r_data["breakfast_seat_turnover_rate"]/100) * (r_data["breakfast_operating_hours"] * 60 / r_data["breakfast_stay_time"]))
        bf_gen_count = bf_cap * (r_data["breakfast_general_service_ratio"]/100)
        bf_gen_sales = bf_gen_count * r_data["breakfast_price_general"]
        
        weekly["breakfast"] += bf_g_sales + bf_gen_sales + (bf_g_count * r_data["kitchen_fee_breakfast"])
        
        # --- 昼食 ---
        lc_cap = ((r_data["two_person_tables"] * 2 + r_data["four_person_tables"] * 4) * (r_data["lunch_seat_turnover_rate"]/100) * (r_data["lunch_operating_hours"] * 60 / r_data["lunch_stay_time"]))
        # 宿泊客の昼食利用は簡易的に一般枠またはゼロとするロジックだが、ここでは要件に従い宿泊客利用率を考慮
        lc_g_count = acc_guest * (r_data["lunch_guest_ratio"] / 100)
        lc_g_sales = lc_g_count * r_data["lunch_price_guest"]
        
        lc_gen_count = lc_cap * (r_data["lunch_general_service_ratio"]/100)
        lc_gen_sales = lc_gen_count * r_data["lunch_price_general"]
        
        weekly["lunch"] += lc_g_sales + lc_gen_sales + (lc_g_count * r_data["kitchen_fee_lunch"])
        
        # --- 夕食 ---
        dn_g_count = acc_guest * (r_data["dinner_guest_ratio"] / 100)
        bbq_count = dn_g_count * (r_data["dinner_bbq_ratio"] / 100)
        kit_count = dn_g_count * (r_data["dinner_kitchen_ratio"] / 100)
        
        weekly["dinner"] += (bbq_count * r_data["bbq_price_guest"] + 
                             kit_count * r_data["kitchen_price_guest"] + 
                             bbq_count * r_data["kitchen_fee_bbq"] + 
                             kit_count * r_data["kitchen_fee_dinner"])
                             
    weekly["total"] = weekly["breakfast"] + weekly["lunch"] + weekly["dinner"]
    return {
        "weekly": weekly["total"],
        "monthly": weekly["total"] * 4.33,
        "annual": weekly["total"] * 4.33 * 12
    }

def calculate_wellness_metrics(data):
    """ウェルネス事業の計算"""
    sub_sales = (data["subscription_gym_only_members"] * data["subscription_gym_only_price"] +
                 data["subscription_sauna_only_members"] * data["subscription_sauna_only_price"] +
                 data["subscription_both_members"] * data["subscription_both_price"])
    
    weekly_normal = 0
    
    # 一般利用計算
    if data["operation_mode"] != "subscription":
        for day in range(7):
            if not data["operating_days"][day]: continue
            if data["operation_mode"] == "mixed" and not data["general_use_allowed_days"][day]: continue
            
            rate = data["day_rate"][day] / 100
            
            # ジム
            gym_mins = (data["gym_close_hour"]*60 + data["gym_close_minute"]) - (data["gym_open_hour"]*60 + data["gym_open_minute"])
            gym_users = (gym_mins / data["gym_stay_minutes"]) * (data["gym_operation_rate"]/100) * data["gym_max_capacity"] * (data["gym_capacity_rate"]/100) * rate
            weekly_normal += gym_users * data["normal_gym_price"]
            
            # サウナ（男女簡易計算）
            m_mins = (data["sauna_close_hour"]*60 + data["sauna_close_minute"]) - (data["sauna_open_hour"]*60 + data["sauna_open_minute"])
            m_users = (m_mins / data["male_stay_minutes"]) * (data["sauna_operation_rate"]/100) * data["male_max_capacity"] * (data["male_capacity_rate"]/100) * rate
            weekly_normal += m_users * data["normal_male_sauna_price"]
            
            f_mins = m_mins # 時間同じと仮定
            f_users = (f_mins / data["female_stay_minutes"]) * (data["sauna_operation_rate"]/100) * data["female_max_capacity"] * (data["female_capacity_rate"]/100) * rate
            weekly_normal += f_users * data["normal_female_sauna_price"]

    # 合計計算
    if data["operation_mode"] == "subscription":
        weekly_total = sub_sales / 4
    elif data["operation_mode"] == "normal":
        weekly_total = weekly_normal
    else: # mixed
        raw_total = (sub_sales / 4) + weekly_normal
        weekly_total = (raw_total * (data["subscription_sales_ratio"]/100)) + (raw_total * ((100-data["subscription_sales_ratio"])/100))
        
    return {"monthly": weekly_total * 4.33, "annual": weekly_total * 4.33 * 12}

def calculate_office_metrics(data):
    priv = data["private_office_count"] * data["private_office_monthly_fee"] * (data["private_office_occupancy_rate"]/100)
    shared = data["shared_office_desks"] * data["shared_office_monthly_fee"] * (data["shared_office_occupancy_rate"]/100)
    booth = (data["work_booth_count"] * data["work_booth_daily_hours"] * data["work_booth_hourly_rate"] * (data["work_booth_daily_occupancy_rate"]/100) * data["work_booth_monthly_operating_days"])
    monthly = priv + shared + booth
    return {"monthly": monthly, "annual": monthly * 12}

def calculate_ground_metrics(data):
    # 2時間
    s2 = (data["daily_operating_hours"]/2) * data["monthly_operating_days"] * data["two_hour_price"] * (data["two_hour_distribution"]/100) * (data["two_hour_occupancy_rate"]/100)
    # 半日
    sh = (data["daily_operating_hours"]/4) * data["monthly_operating_days"] * data["half_day_price"] * (data["half_day_distribution"]/100) * (data["half_day_occupancy_rate"]/100)
    # 1日
    sf = data["monthly_operating_days"] * data["full_day_price"] * (data["full_day_distribution"]/100) * (data["full_day_occupancy_rate"]/100)
    
    monthly = s2 + sh + sf
    return {"monthly": monthly, "annual": monthly * 12}