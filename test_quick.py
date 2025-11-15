"""
快速测试脚本
测试数据获取功能是否正常工作
"""

import sys
from datetime import datetime, timedelta

# 添加src到路径
sys.path.insert(0, 'src')

from data_provider import USStockDataProvider, CNStockDataProvider


def test_us_stock():
    """测试美股数据获取"""
    print("测试美股数据获取...")
    provider = USStockDataProvider()
    
    try:
        # 测试获取AAPL的日线数据
        df = provider.get_historical_data(
            symbol='AAPL',
            start_date=datetime.now() - timedelta(days=10),
            interval='1d'
        )
        print(f"✓ 成功获取AAPL数据: {len(df)} 条记录")
        print(f"  数据列: {list(df.columns)}")
        print(f"  日期范围: {df.index[0]} 到 {df.index[-1]}")
        print(f"  最新收盘价: ${df['Close'].iloc[-1]:.2f}")
        return True
    except Exception as e:
        print(f"✗ 美股数据获取失败: {e}")
        return False


def test_cn_stock():
    """测试A股数据获取"""
    print("\n测试A股数据获取...")
    try:
        provider = CNStockDataProvider()
        
        # 测试获取000001的日线数据
        df = provider.get_historical_data(
            symbol='000001',
            start_date=datetime.now() - timedelta(days=10),
            interval='1d'
        )
        print(f"✓ 成功获取000001数据: {len(df)} 条记录")
        print(f"  数据列: {list(df.columns)}")
        print(f"  日期范围: {df.index[0]} 到 {df.index[-1]}")
        print(f"  最新收盘价: ¥{df['Close'].iloc[-1]:.2f}")
        return True
    except ImportError:
        print("✗ akshare未安装，跳过A股测试")
        print("  安装命令: pip install akshare")
        return None
    except Exception as e:
        print(f"✗ A股数据获取失败: {e}")
        return False


if __name__ == '__main__':
    print("=" * 60)
    print("股票价格行为分析系统 - 快速测试")
    print("=" * 60)
    
    us_result = test_us_stock()
    cn_result = test_cn_stock()
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)
    
    if us_result:
        print("✓ 美股数据模块工作正常")
    else:
        print("✗ 美股数据模块存在问题")
    
    if cn_result is True:
        print("✓ A股数据模块工作正常")
    elif cn_result is None:
        print("⚠ A股数据模块未测试（akshare未安装）")
    else:
        print("✗ A股数据模块存在问题")

