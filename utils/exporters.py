import streamlit as st
import pandas as pd
from io import BytesIO
from datetime import datetime

def generate_html_summary(data):
    """HTML(Word互換)文字列を生成"""
    now = datetime.now().strftime("%Y年%m月%d日")
    
    # 簡易サマリーテキスト生成（実際は各事業の設定値を反映させる）
    html = f"""
    <!DOCTYPE html>
    <html lang="ja">
    <head>
        <meta charset="UTF-8">
        <title>事業計画サマリー</title>
        <style>
            body {{ font-family: 'Yu Gothic', sans-serif; line-height: 1.6; }}
            h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; }}
            h2 {{ background-color: #f0f8ff; padding: 10px; border-left: 5px solid #3498db; }}
            .section {{ margin-bottom: 20px; }}
        </style>
    </head>
    <body>
        <h1>複合事業計画サマリー ({now})</h1>
        <div class="section">
            <h2>🏨 宿泊事業</h2>
            <p>設定: 4人部屋 {data['accommodation']['four_person_rooms']}室 / ドミトリー {data['accommodation']['dormitory_beds']}床</p>
        </div>
        <div class="section">
            <h2>🍴 飲食事業</h2>
            <p>設定: 宿泊連動 {data['restaurant']['is_linked_to_accommodation']}</p>
        </div>
        <div class="section">
            <h2>💪 ウェルネス事業</h2>
            <p>モード: {data['wellness']['operation_mode']}</p>
        </div>
        <div class="section">
            <h2>🏢 レンタルオフィス事業</h2>
            <p>個室: {data['rental_office']['private_office_count']}室</p>
        </div>
        <div class="section">
             <h2>⚽ レンタルグラウンド事業</h2>
             <p>月間営業: {data['rental_ground']['monthly_operating_days']}日</p>
        </div>
    </body>
    </html>
    """
    return html

def export_to_excel(df_pl):
    """Excelファイル生成"""
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df_pl.to_excel(writer, sheet_name='統合PL', index=False)
    return output.getvalue()