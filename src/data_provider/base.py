"""
数据提供者基类
定义统一的数据获取接口
"""

from abc import ABC, abstractmethod
from typing import Optional, Union
from datetime import datetime, date
import pandas as pd


class StockDataProvider(ABC):
    """股票数据提供者基类"""
    
    # 支持的时间周期映射
    INTERVAL_MAP = {
        '1m': '1分钟',
        '3m': '3分钟',
        '5m': '5分钟',
        '15m': '15分钟',
        '30m': '30分钟',
        '60m': '60分钟',
        '1h': '1小时',
        '1d': '日线',
        '1wk': '周线',
        '1mo': '月线',
    }
    
    @abstractmethod
    def get_historical_data(
        self,
        symbol: str,
        start_date: Union[str, datetime, date],
        end_date: Optional[Union[str, datetime, date]] = None,
        interval: str = '1d',
    ) -> pd.DataFrame:
        """
        获取历史K线数据
        
        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期，如果为None则获取到最新
            interval: 时间周期，支持 '1m', '3m', '5m', '15m', '30m', '60m', '1h', '1d', '1wk', '1mo'
        
        Returns:
            DataFrame with columns: ['Open', 'High', 'Low', 'Close', 'Volume']
            Index: DatetimeIndex
        """
        pass
    
    @abstractmethod
    def get_realtime_data(
        self,
        symbol: str,
        interval: str = '1m',
    ) -> pd.DataFrame:
        """
        获取实时K线数据
        
        Args:
            symbol: 股票代码
            interval: 时间周期
        
        Returns:
            DataFrame with columns: ['Open', 'High', 'Low', 'Close', 'Volume']
            Index: DatetimeIndex
        """
        pass
    
    @abstractmethod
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
            interval: 时间周期
        
        Returns:
            DataFrame with columns: ['Open', 'High', 'Low', 'Close', 'Volume']
            Index: DatetimeIndex
        """
        pass
    
    def validate_interval(self, interval: str) -> bool:
        """验证时间周期是否支持"""
        return interval in self.INTERVAL_MAP
    
    def normalize_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        标准化DataFrame格式
        确保列名为标准格式：Open, High, Low, Close, Volume
        """
        if df.empty:
            return df
        
        # 标准化列名（不区分大小写）
        column_mapping = {}
        for col in df.columns:
            col_lower = col.lower()
            if col_lower in ['open', 'o']:
                column_mapping[col] = 'Open'
            elif col_lower in ['high', 'h']:
                column_mapping[col] = 'High'
            elif col_lower in ['low', 'l']:
                column_mapping[col] = 'Low'
            elif col_lower in ['close', 'c']:
                column_mapping[col] = 'Close'
            elif col_lower in ['volume', 'vol', 'v']:
                column_mapping[col] = 'Volume'
        
        df_renamed = df.rename(columns=column_mapping)
        
        # 确保索引是DatetimeIndex
        if not isinstance(df_renamed.index, pd.DatetimeIndex):
            try:
                df_renamed.index = pd.to_datetime(df_renamed.index)
            except:
                pass
        
        # 按时间排序
        df_renamed = df_renamed.sort_index()
        
        return df_renamed

