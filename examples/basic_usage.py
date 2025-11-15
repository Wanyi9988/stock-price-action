"""
基础使用示例
演示如何获取美股和A股的K线数据
"""

from datetime import datetime, timedelta
from src.data_provider import USStockDataProvider, CNStockDataProvider


def example_us_stock():
    """美股数据获取示例"""
    print("=" * 50)
    print("美股数据获取示例")
    print("=" * 50)
    
    provider = USStockDataProvider()
    
    # 示例1: 获取AAPL的历史日线数据
    print("\n1. 获取AAPL最近30天的日线数据:")
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    try:
        df = provider.get_historical_data(
            symbol='AAPL',
            start_date=start_date,
            end_date=end_date,
            interval='1d'
        )
        print(f"获取到 {len(df)} 条数据")
        print(df.head())
        print(f"\n数据范围: {df.index[0]} 到 {df.index[-1]}")
    except Exception as e:
        print(f"错误: {e}")
    
    # 示例2: 获取TSLA的5分钟数据
    print("\n2. 获取TSLA最近7天的5分钟数据:")
    try:
        df = provider.get_historical_data(
            symbol='TSLA',
            start_date=datetime.now() - timedelta(days=7),
            interval='5m'
        )
        print(f"获取到 {len(df)} 条数据")
        print(df.head(10))
    except Exception as e:
        print(f"错误: {e}")
    
    # 示例3: 获取指定日期的日内数据
    print("\n3. 获取MSFT指定日期的1分钟数据:")
    try:
        target_date = datetime.now() - timedelta(days=5)
        df = provider.get_intraday_data(
            symbol='MSFT',
            date=target_date,
            interval='1m'
        )
        print(f"获取到 {len(df)} 条数据")
        print(df.head())
    except Exception as e:
        print(f"错误: {e}")


def example_cn_stock():
    """A股数据获取示例"""
    print("\n" + "=" * 50)
    print("A股数据获取示例")
    print("=" * 50)
    
    try:
        provider = CNStockDataProvider()
        
        # 示例1: 获取平安银行(000001)的历史日线数据
        print("\n1. 获取000001最近30天的日线数据:")
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        try:
            df = provider.get_historical_data(
                symbol='000001',
                start_date=start_date,
                end_date=end_date,
                interval='1d'
            )
            print(f"获取到 {len(df)} 条数据")
            print(df.head())
            print(f"\n数据范围: {df.index[0]} 到 {df.index[-1]}")
        except Exception as e:
            print(f"错误: {e}")
        
        # 示例2: 获取5分钟数据
        print("\n2. 获取000001最近7天的5分钟数据:")
        try:
            df = provider.get_historical_data(
                symbol='000001',
                start_date=datetime.now() - timedelta(days=7),
                interval='5m'
            )
            print(f"获取到 {len(df)} 条数据")
            if not df.empty:
                print(df.head(10))
        except Exception as e:
            print(f"错误: {e}")
        
    except ImportError as e:
        print(f"导入错误: {e}")
        print("请确保已安装akshare: pip install akshare")


if __name__ == '__main__':
    # 运行美股示例
    example_us_stock()
    
    # 运行A股示例
    example_cn_stock()

