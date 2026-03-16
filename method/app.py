import streamlit as st
import pandas as pd
from datetime import date

# 假设您的Qlib回测函数放在 qlib_executor.py 文件中
# from qlib_executor import run_qlib_backtest

# --- 为了能独立运行此示例，我们先创建一个模拟的回测函数 ---
# --- 当您整合时，请注释掉这个模拟函数，并取消上面一行的注释 ---
def run_qlib_backtest_mock(start_date, end_date, model_name, top_k, trade_cost):
    """这是一个模拟函数，返回假的DataFrame和持仓，用于展示界面效果"""
    st.info(f"正在模拟回测... 参数: {start_date} to {end_date}, 模型: {model_name}, TopK: {top_k}, 成本: {trade_cost}")
    
    # 模拟每日账户概览
    mock_report_data = {
        'account': [1e8, 1.01e8, 1.03e8], 'return': [0.0, 0.01, 0.02],
        'turnover': [0.0, 0.3, 0.2], 'cost': [0.0, 0.00015, 0.0001]
    }
    mock_report_df = pd.DataFrame(mock_report_data, index=pd.to_datetime([start_date, "2021-01-05", end_date]))

    # 模拟持仓
    from qlib.backtest.position import Position
    mock_positions = {
        pd.to_datetime(start_date): Position(),
        pd.to_datetime(end_date): Position(
            init_cash=5e7,
            position_dict={
                'SH600519': {'amount': 100, 'price': 1800},
                'SZ000001': {'amount': 2000, 'price': 15}
            }
        )
    }
    return mock_report_df, mock_positions
# --- 模拟函数结束 ---


# --- 1. 设置界面元素 ---

st.set_page_config(layout="wide") # 使用宽屏布局
st.title("📈 Qlib 量化策略回测平台")

# 使用侧边栏来放置配置选项
st.sidebar.header("⚙️ 策略参数配置")

# 时间参数
start_date = st.sidebar.date_input("回测开始日期", date(2021, 1, 1))
end_date = st.sidebar.date_input("回测结束日期", date(2022, 1, 1))

# 策略参数
model_name = st.sidebar.selectbox("选择模型", ["LightGBM", "XGBoost", "CatBoost"])
top_k = st.sidebar.slider("Top-K 选股数", min_value=10, max_value=100, value=30, step=5)
trade_cost = st.sidebar.number_input("交易成本费率 (e.g., 0.0015)", min_value=0.0, max_value=0.01, value=0.0015, step=0.0001, format="%.4f")


# --- 2. 链接UI与后端逻辑 ---

# “开始回测”按钮
if st.sidebar.button("🚀 开始回测"):
    if start_date >= end_date:
        st.error("错误：开始日期必须在结束日期之前。")
    else:
        with st.spinner("正在运行回测，请稍候..."):
            # --- 这里是核心：调用您的Qlib函数 ---
            # report_df, positions = run_qlib_backtest(str(start_date), str(end_date), model_name, top_k, trade_cost)
            report_df, positions = run_qlib_backtest_mock(str(start_date), str(end_date), model_name, top_k, trade_cost) # 使用模拟函数

        st.success("回测完成！")

        # --- 3. 可视化展示结果 ---
        st.subheader("📊 每日账户概览")
        st.dataframe(report_df)

        st.subheader("📦 回测期末持仓")
        
        last_day = list(positions.keys())[-1]
        last_day_position_obj = positions[last_day]
        
        if last_day_position_obj and hasattr(last_day_position_obj, 'position'):
            position_dict = last_day_position_obj.position
            cash_amount = position_dict.get('cash', 0)
            
            stock_positions = {
                instrument: details.get('amount', 0) * details.get('price', 0)
                for instrument, details in position_dict.items()
                if instrument != 'cash' and isinstance(details, dict)
            }
            
            st.metric(label="期末现金", value=f"{cash_amount:,.2f} 元")
            if stock_positions:
                st.dataframe(pd.Series(stock_positions, name="持仓金额(元)").sort_values(ascending=False).map('{:,.2f}'.format))
            else:
                st.info("期末无股票持仓。")
        else:
            st.warning("未能解析期末持仓数据。")