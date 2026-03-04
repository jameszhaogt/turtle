from xtquant import xtdata

# 1. 下载历史数据 (可选，确保本地有数据)
xtdata.download_history_data2(stock_list=['600519.SH'], period='1d', start_time='20240101')

# 2. 获取行情数据
stocks = ['600519.SH', '000001.SZ']
data = xtdata.get_market_data_ex(field_list=['open', 'high', 'low', 'close'], stock_list=stocks, period='1d', count=5, dividend_type="front")

print(data) # 输出收盘价矩阵