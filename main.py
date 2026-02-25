import json
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
import yfinance as yf

# 1. 画面設定
st.set_page_config(page_title="My株ダッシュボード", page_icon="📈", layout="wide")

# 定数定義
DATA_PATH = Path(__file__).parent / "data.json"
COL_WIDTHS = [0.8, 1.8, 1.2, 1, 0.7, 1, 1, 1, 0.4, 0.4]
RIGHT_ALIGN_COLS = {3, 4, 5, 6, 7}
yen = "円"

# 2. CSS（右寄せ用クラスを追加）
st.markdown("""
    <style>
    [data-testid="stVerticalBlock"] > div { padding-top: 0rem !important; padding-bottom: 0.1rem !important; }
    hr { margin: 0.5rem 0 !important; }
    .stText p, .stMarkdown p { margin-bottom: 0px !important; }
    .stButton button { margin-top: -5px !important; width: 100%; padding: 0px; }
    .stMetric { background-color: #f8f9fa; padding: 10px; border-radius: 10px; border: 1px solid #eee; }
    /* 右寄せ用スタイル */
    .r-align { text-align: right; }
    </style>
""", unsafe_allow_html=True)

# 右寄せ表示用のヘルパー関数
def r_write(text):
    st.markdown(f'<div class="r-align">{text}</div>', unsafe_allow_html=True)

# 3. データの読み書き関数
def load_data():
    try:
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_data(data):
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

@st.cache_data(ttl=3600)
def get_current_prices(codes):
    prices = {}
    for code in codes:
        try:
            ticker = yf.Ticker(f"{code}.T")
            hist = ticker.history(period="1d")
            if not hist.empty:
                prices[code] = hist["Close"].iloc[-1]
        except Exception:
            prices[code] = None
    return prices

# 4. 初期化
if "edit_index" not in st.session_state:
    st.session_state.edit_index = None

holdings = load_data()

st.title("📈 My保有株ダッシュボード")

# 5. サマリーとグラフ表示
if holdings:
    df = pd.DataFrame(holdings)
    df["_idx"] = df.index
    with st.spinner('株価取得中...'):
        current_map = get_current_prices(df["code"].unique())
        df["current_price"] = df["code"].map(current_map)
    
    df["total_cost"] = df["price"] * df["quantity"]
    df["market_value"] = df["current_price"] * df["quantity"]
    df["pl_amount"] = df["market_value"] - df["total_cost"]
    df["pl_rate"] = (df["pl_amount"] / df["total_cost"] * 100).fillna(0)

    t_cost = df["total_cost"].sum()
    t_market = df["market_value"].sum()
    t_pl = t_market - t_cost
    t_rate = (t_pl / t_cost * 100) if t_cost > 0 else 0

    col_m1, col_m2, col_m3, col_m4 = st.columns([1, 1, 1, 2])
    col_m1.metric("総投資額", f"{t_cost:,.0f}{yen}")
    col_m2.metric("評価額", f"{t_market:,.0f}{yen}")
    col_m3.metric("トータルリターン", f"{t_pl:+,.0f}{yen}", f"{t_rate:+.2f}%")
    
    with col_m4:
        fig = px.pie(df, values="market_value", names="name", hole=0.4, height=180)
        fig.update_layout(margin=dict(t=0, b=0, l=0, r=0), showlegend=True)
        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # 6. 並び替え設定
    col_sort1, col_sort2, _ = st.columns([1.5, 1, 3])
    with col_sort1:
        sort_by = st.selectbox("並び替え", ["コード", "銘柄名", "取得単価", "株数", "現在値", "評価額", "損益額", "損益率"], index=7)
    with col_sort2:
        sort_order = st.selectbox("順序", ["昇順", "降順"], index=1)

    sort_map = {"コード": "code", "銘柄名": "name", "取得単価": "price", "株数": "quantity", "現在値": "current_price", "評価額": "market_value", "損益額": "pl_amount", "損益率": "pl_rate"}
    df_sorted = df.sort_values(by=sort_map[sort_by], ascending=(sort_order == "昇順"))

    # 7. 銘柄一覧
    st.subheader("ポートフォリオ銘柄一覧")
    h_cols = st.columns(COL_WIDTHS)
    headers = ["コード", "銘柄名", "取得日", "取得単価", "株数", "現在値", "評価額", "損益(%)", "", ""]
    for i, (col, text) in enumerate(zip(h_cols, headers)):
        if i in RIGHT_ALIGN_COLS:
            col.markdown(f'<div class="r-align"><small><b>{text}</b></small></div>', unsafe_allow_html=True)
        else:
            col.caption(f"**{text}**")
    st.divider()

    for _, row in df_sorted.iterrows():
        orig_idx = row["_idx"]
        cols = st.columns(COL_WIDTHS)

        if st.session_state.edit_index == orig_idx:
            # 編集モード
            with cols[0]: e_code = st.text_input("c", value=row["code"], key=f"ec_{orig_idx}", label_visibility="collapsed")
            with cols[1]: e_name = st.text_input("n", value=row["name"], key=f"en_{orig_idx}", label_visibility="collapsed")
            with cols[2]:
                try: d_val = datetime.strptime(row["date"], "%Y/%m/%d").date()
                except (ValueError, TypeError): d_val = datetime.now().date()
                e_date = st.date_input("d", value=d_val, key=f"ed_{orig_idx}", label_visibility="collapsed")
            with cols[3]: e_price = st.number_input("p", value=float(row["price"]), key=f"ep_{orig_idx}", label_visibility="collapsed")
            with cols[4]: e_qty = st.number_input("q", value=int(row["quantity"]), step=100, key=f"eq_{orig_idx}", label_visibility="collapsed")
            with cols[8]:
                if st.button("💾", key=f"sv_{orig_idx}"):
                    holdings[orig_idx] = {"code": e_code, "name": e_name, "date": e_date.strftime("%Y/%m/%d"), "price": e_price, "quantity": e_qty}
                    save_data(holdings)
                    st.session_state.edit_index = None
                    st.rerun()
            with cols[9]:
                if st.button("✖️", key=f"cn_{orig_idx}"):
                    st.session_state.edit_index = None
                    st.rerun()
        else:
            # 表示モード（数値列は r_write を使用）
            color = "red" if row["pl_amount"] > 0 else "green" if row["pl_amount"] < 0 else "black"
            cols[0].write(row["code"])
            cols[1].write(row["name"])
            cols[2].write(row["date"])
            with cols[3]: r_write(f"{row['price']:,.0f}{yen}")
            with cols[4]: r_write(f"{row['quantity']:,}")
            with cols[5]: r_write(f"{row['current_price']:,.1f}{yen}" if pd.notnull(row['current_price']) else "-")
            with cols[6]: r_write(f"{row['market_value']:,.0f}{yen}")
            with cols[7]: r_write(f'<span style="color:{color};">{row["pl_amount"]:+,.0f} ({row["pl_rate"]:+.1f}%)</span>')

            if cols[8].button("✏️", key=f"edit_{orig_idx}"):
                st.session_state.edit_index = orig_idx
                st.rerun()
            if cols[9].button("🗑️", key=f"del_{orig_idx}"):
                holdings.pop(orig_idx)
                save_data(holdings)
                st.rerun()
        st.divider()

# 8. 新規登録フォーム
st.write(" ")
st.subheader("新規銘柄登録")
with st.form("add_form", clear_on_submit=True):
    f_cols = st.columns([1, 2, 1.5, 1.2, 1.2, 0.8])
    with f_cols[0]: n_code = st.text_input("コード")
    with f_cols[1]: n_name = st.text_input("銘柄名")
    with f_cols[2]: n_date = st.date_input("取得日")
    with f_cols[3]: n_price = st.number_input(f"取得単価({yen})", min_value=0.0)
    with f_cols[4]: n_qty = st.number_input("保有株数", min_value=0, step=100)
    if f_cols[5].form_submit_button("登録"):
        holdings.append({"code": n_code, "name": n_name, "date": n_date.strftime("%Y/%m/%d"), "price": n_price, "quantity": n_qty})
        save_data(holdings)
        st.rerun()