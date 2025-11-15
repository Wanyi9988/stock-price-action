"""
美股数据获取模块
使用yfinance获取美股数据
"""

from typing import Optional, Union
from datetime import datetime, date, timedelta
import pandas as pd
import yfinance as yf
from .base import StockDataProvider
from ..utils.cache import DataCache
from ..utils.retry import retry, RetryHandler


class USStockDataProvider(StockDataProvider):
    """美股数据提供者"""
    
    # yfinance支持的时间周期映射
    YFINANCE_INTERVAL_MAP = {
        '1m': '1m',
        '3m': None,  # yfinance不支持3分钟，使用1分钟然后重采样
        '5m': '5m',
        '15m': '15m',
        '30m': '30m',
        '60m': '60m',
        '1h': '1h',
        '1d': '1d',
        '1wk': '1wk',
        '1mo': '1mo',
    }
    
    def __init__(self, enable_cache: bool = True, cache_dir: str = ".cache", cache_ttl: int = 3600):
        """
        初始化美股数据提供者
        
        Args:
            enable_cache: 是否启用缓存
            cache_dir: 缓存目录
            cache_ttl: 缓存过期时间（秒）
        """
        super().__init__()
        self.enable_cache = enable_cache
        self.cache = DataCache(cache_dir=cache_dir, default_ttl=cache_ttl) if enable_cache else None
        self.retry_handler = RetryHandler(
            max_attempts=3,
            delay=1.0,
            backoff=2.0,
            exceptions=(Exception,)
        )
    
    def get_historical_data(
        self,
        symbol: str,
        start_date: Union[str, datetime, date],
        end_date: Optional[Union[str, datetime, date]] = None,
        interval: str = '1d',
    ) -> pd.DataFrame:
        """
        获取美股历史K线数据
        
        Args:
            symbol: 股票代码（如 'AAPL', 'TSLA'）
            start_date: 开始日期
            end_date: 结束日期，如果为None则获取到最新
            interval: 时间周期
        
        Returns:
            DataFrame with columns: ['Open', 'High', 'Low', 'Close', 'Volume']
        """
        if not self.validate_interval(interval):
            raise ValueError(f"不支持的时间周期: {interval}")
        
        # 转换日期格式
        if isinstance(start_date, str):
            start_date = pd.to_datetime(start_date)
        if end_date is None:
            end_date = datetime.now()
        elif isinstance(end_date, str):
            end_date = pd.to_datetime(end_date)
        
        # 准备缓存键
        start_date_str = start_date.strftime('%Y-%m-%d')
        end_date_str = end_date.strftime('%Y-%m-%d')
        
        # 尝试从缓存获取
        if self.enable_cache and self.cache:
            cached_data = self.cache.get(symbol, start_date_str, end_date_str, interval, 'US')
            if cached_data is not None:
                return cached_data
        
        # 从API获取数据（带重试）
        def _fetch_data():
            # 处理3分钟周期（yfinance不支持，需要重采样）
            if interval == '3m':
                # 获取1分钟数据然后重采样为3分钟
                return self._get_data_with_resample(symbol, start_date, end_date, '1m', '3min')
            else:
                yf_interval = self.YFINANCE_INTERVAL_MAP.get(interval)
                if yf_interval is None:
                    raise ValueError(f"yfinance不支持的时间周期: {interval}")
                
                ticker = yf.Ticker(symbol)
                df = ticker.history(
                    start=start_date,
                    end=end_date,
                    interval=yf_interval,
                    auto_adjust=True,
                    prepost=False,
                )
                
                if df.empty:
                    raise ValueError(f"无法获取股票 {symbol} 的数据，请检查股票代码是否正确")
                
                return df
        
        try:
            df = self.retry_handler.execute(_fetch_data)
        except Exception as e:
            raise ValueError(f"获取股票 {symbol} 的数据失败: {str(e)}")
        
        # 标准化DataFrame
        df = self.normalize_dataframe(df)
        
        # 只保留需要的列
        required_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
        available_columns = [col for col in required_columns if col in df.columns]
        df = df[available_columns]
        
        # 存入缓存
        if self.enable_cache and self.cache:
            self.cache.set(symbol, start_date_str, end_date_str, interval, 'US', df)
        
        return df
    
    def get_realtime_data(
        self,
        symbol: str,
        interval: str = '1m',
    ) -> pd.DataFrame:
        """
        获取美股实时K线数据（最近的数据）
        
        Args:
            symbol: 股票代码
            interval: 时间周期
        
        Returns:
            DataFrame with columns: ['Open', 'High', 'Low', 'Close', 'Volume']
        """
        # 获取最近7天的数据作为"实时"数据
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        
        return self.get_historical_data(symbol, start_date, end_date, interval)
    
    def get_intraday_data(
        self,
        symbol: str,
        date: Union[str, datetime, date],
        interval: str = '1m',
    ) -> pd.DataFrame:
        """
        获取指定日期的日内数据
        
        Args:
            symbol: 股票代码
            date: 日期
            interval: 时间周期（仅支持分钟级）
        
        Returns:
            DataFrame with columns: ['Open', 'High', 'Low', 'Close', 'Volume']
        """
        if isinstance(date, str):
            date = pd.to_datetime(date)
        
        # 日内数据需要分钟级周期
        if interval not in ['1m', '3m', '5m', '15m', '30m', '60m']:
            raise ValueError(f"日内数据仅支持分钟级周期，当前周期: {interval}")
        
        start_date = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = date.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        return self.get_historical_data(symbol, start_date, end_date, interval)
    
    def _get_data_with_resample(
        self,
        symbol: str,
        start_date: Union[str, datetime, date],
        end_date: Union[str, datetime, date],
        source_interval: str,
        target_interval: str,
    ) -> pd.DataFrame:
        """
        获取数据并重采样到目标周期
        
        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            source_interval: 源数据周期
            target_interval: 目标周期（如 '3min'）
        
        Returns:
            重采样后的DataFrame
        """
        # 先获取源周期数据
        yf_interval = self.YFINANCE_INTERVAL_MAP.get(source_interval)
        if yf_interval is None:
            raise ValueError(f"不支持的重采样源周期: {source_interval}")
        
        ticker = yf.Ticker(symbol)
        df = ticker.history(
            start=start_date,
            end=end_date,
            interval=yf_interval,
            auto_adjust=True,
            prepost=False,
        )
        
        if df.empty:
            return df
        
        # 重采样
        df_resampled = df.resample(target_interval).agg({
            'Open': 'first',
            'High': 'max',
            'Low': 'min',
            'Close': 'last',
            'Volume': 'sum',
        }).dropna()
        
        return df_resampled

