import streamlit as st
import pandas as pd
import sqlite3
import mplfinance as mpf

st.title("📊 程式交易策略分析系統")

# ======================
# 讀取資料
# ======================
df = pd.read_csv("stock_KBar_2330.csv")

# 時間處理
df['time'] = pd.to_datetime(df['time'])
df = df.set_index('time')

st.subheader("📌 原始資料")
st.dataframe(df.head())

# ======================
# 技術圖表
# ======================
st.subheader("📈 K線圖")

df_plot = df.tail(500)  # 避免太慢

fig = mpf.figure(style='charles', figsize=(10,6))
ax1 = fig.add_subplot(2,1,1)
ax2 = fig.add_subplot(2,1,2, sharex=ax1)

mpf.plot(df_plot,
         type='candle',
         volume=ax2,
         ax=ax1,
         style='charles')

st.pyplot(fig)

# ======================
# MACD（簡單版）
# ======================
st.subheader("📊 MACD策略")

df['EMA12'] = df['close'].ewm(span=12).mean()
df['EMA26'] = df['close'].ewm(span=26).mean()
df['MACD'] = df['EMA12'] - df['EMA26']
df['Signal'] = df['MACD'].ewm(span=9).mean()

df['position'] = 0
df.loc[df['MACD'] > df['Signal'], 'position'] = 1
df.loc[df['MACD'] < df['Signal'], 'position'] = -1

st.line_chart(df[['MACD', 'Signal']].tail(300))

# ======================
# 簡單績效
# ======================
df['return'] = df['close'].pct_change()
df['strategy'] = df['return'] * df['position'].shift(1)

cumulative = (1 + df['strategy'].fillna(0)).cumprod()

st.subheader("📈 策略績效")
st.line_chart(cumulative.tail(300))

st.write("📌 最終報酬：", round(cumulative.iloc[-1], 4))