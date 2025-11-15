"""
数据提供者模块测试
"""

import unittest
import sys
from datetime import datetime, timedelta
from pathlib import Path

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data_provider import USStockDataProvider, CNStockDataProvider
from src.utils.cache import DataCache


class TestUSStockDataProvider(unittest.TestCase):
    """美股数据提供者测试"""
    
    def setUp(self):
        """测试前准备"""
        self.provider = USStockDataProvider(enable_cache=False)
    
    def test_get_historical_data(self):
        """测试获取历史数据"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=10)
        
        df = self.provider.get_historical_data(
            symbol='AAPL',
            start_date=start_date,
            end_date=end_date,
            interval='1d'
        )
        
        self.assertFalse(df.empty)
        self.assertIn('Open', df.columns)
        self.assertIn('High', df.columns)
        self.assertIn('Low', df.columns)
        self.assertIn('Close', df.columns)
        self.assertIn('Volume', df.columns)
    
    def test_cache_functionality(self):
        """测试缓存功能"""
        provider_with_cache = USStockDataProvider(enable_cache=True, cache_dir=".test_cache")
        end_date = datetime.now()
        start_date = end_date - timedelta(days=5)
        
        # 第一次获取（应该从API）
        df1 = provider_with_cache.get_historical_data(
            symbol='MSFT',
            start_date=start_date,
            end_date=end_date,
            interval='1d'
        )
        
        # 第二次获取（应该从缓存）
        df2 = provider_with_cache.get_historical_data(
            symbol='MSFT',
            start_date=start_date,
            end_date=end_date,
            interval='1d'
        )
        
        # 验证数据一致性
        self.assertTrue(df1.equals(df2))
        
        # 清理测试缓存
        provider_with_cache.cache.clear()


class TestCNStockDataProvider(unittest.TestCase):
    """A股数据提供者测试"""
    
    def setUp(self):
        """测试前准备"""
        try:
            self.provider = CNStockDataProvider(enable_cache=False)
        except ImportError:
            self.skipTest("akshare未安装，跳过A股测试")
    
    def test_get_historical_data(self):
        """测试获取历史数据"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=10)
        
        df = self.provider.get_historical_data(
            symbol='000001',
            start_date=start_date,
            end_date=end_date,
            interval='1d'
        )
        
        self.assertFalse(df.empty)
        self.assertIn('Open', df.columns)
        self.assertIn('High', df.columns)
        self.assertIn('Low', df.columns)
        self.assertIn('Close', df.columns)
        self.assertIn('Volume', df.columns)


class TestDataCache(unittest.TestCase):
    """数据缓存测试"""
    
    def setUp(self):
        """测试前准备"""
        self.cache = DataCache(cache_dir=".test_cache", default_ttl=60)
        self.cache.clear()  # 清理测试缓存
    
    def tearDown(self):
        """测试后清理"""
        self.cache.clear()
    
    def test_cache_set_get(self):
        """测试缓存设置和获取"""
        import pandas as pd
        
        test_data = pd.DataFrame({
            'Open': [100, 101],
            'High': [102, 103],
            'Low': [99, 100],
            'Close': [101, 102],
            'Volume': [1000, 1100]
        })
        
        # 设置缓存
        self.cache.set('TEST', '2024-01-01', '2024-01-02', '1d', 'US', test_data)
        
        # 获取缓存
        cached_data = self.cache.get('TEST', '2024-01-01', '2024-01-02', '1d', 'US')
        
        self.assertIsNotNone(cached_data)
        self.assertTrue(test_data.equals(cached_data))
    
    def test_cache_expiration(self):
        """测试缓存过期"""
        import pandas as pd
        
        # 创建短期缓存
        short_cache = DataCache(cache_dir=".test_cache", default_ttl=1)
        
        test_data = pd.DataFrame({'Close': [100]})
        short_cache.set('TEST', '2024-01-01', '2024-01-02', '1d', 'US', test_data)
        
        # 立即获取应该成功
        cached_data = short_cache.get('TEST', '2024-01-01', '2024-01-02', '1d', 'US')
        self.assertIsNotNone(cached_data)
        
        # 等待过期后应该返回None
        import time
        time.sleep(2)
        cached_data = short_cache.get('TEST', '2024-01-01', '2024-01-02', '1d', 'US')
        self.assertIsNone(cached_data)


if __name__ == '__main__':
    unittest.main()

