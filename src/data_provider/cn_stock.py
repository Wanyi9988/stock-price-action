"""
A股数据获取模块
使用akshare获取A股数据
"""

from typing import Optional, Union
from datetime import datetime, date
import pandas as pd
try:
    import akshare as ak
except ImportError:
    ak = None

from .base import StockDataProvider
from ..utils.cache import DataCache
from ..utils.retry import RetryHandler


class CNStockDataProvider(StockDataProvider):
    """A股数据提供者"""
    
    # akshare支持的时间周期映射
    AKSHARE_INTERVAL_MAP = {
        '1m': '1',
        '3m': None,  # akshare不支持3分钟，需要重采样
        '5m': '5',
        '15m': '15',
        '30m': '30',
        '60m': '60',
        '1h': '60',
        '1d': '日k',
        '1wk': '周k',
        '1mo': '月k',
    }
    
    def __init__(self, enable_cache: bool = True, cache_dir: str = ".cache", cache_ttl: int = 3600):
        """
        初始化A股数据提供者
        
        Args:
            enable_cache: 是否启用缓存
            cache_dir: 缓存目录
            cache_ttl: 缓存过期时间（秒）
        """
        super().__init__()
        if ak is None:
            raise ImportError("请安装akshare: pip install akshare")
        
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
        获取A股历史K线数据
        
        Args:
            symbol: 股票代码（如 '000001' 或 '000001.SZ'）
            start_date: 开始日期（格式: 'YYYYMMDD' 或 datetime）
            end_date: 结束日期，如果为None则获取到最新
            interval: 时间周期
        
        Returns:
            DataFrame with columns: ['Open', 'High', 'Low', 'Close', 'Volume']
        """
        if not self.validate_interval(interval):
            raise ValueError(f"不支持的时间周期: {interval}")
        
        # 处理股票代码格式
        symbol = self._normalize_symbol(symbol)
        
        # 转换日期格式
        if isinstance(start_date, (datetime, date)):
            start_date = start_date.strftime('%Y%m%d')
        elif isinstance(start_date, str):
            # 尝试转换格式
            try:
                dt = pd.to_datetime(start_date)
                start_date = dt.strftime('%Y%m%d')
            except:
                pass
        
        if end_date is None:
            end_date = datetime.now().strftime('%Y%m%d')
        elif isinstance(end_date, (datetime, date)):
            end_date = end_date.strftime('%Y%m%d')
        elif isinstance(end_date, str):
            try:
                dt = pd.to_datetime(end_date)
                end_date = dt.strftime('%Y%m%d')
            except:
                pass
        
        # 准备缓存键（使用原始日期字符串）
        start_date_str = start_date
        end_date_str = end_date
        
        # 尝试从缓存获取
        if self.enable_cache and self.cache:
            cached_data = self.cache.get(symbol, start_date_str, end_date_str, interval, 'CN')
            if cached_data is not None:
                return cached_data
        
        # 从API获取数据（带重试）
        def _fetch_data():
            # 根据周期选择不同的API
            if interval == '1d':
                df = ak.stock_zh_a_hist(
                    symbol=symbol,
                    period="daily",
                    start_date=start_date,
                    end_date=end_date,
                    adjust="qfq"  # 前复权
                )
            elif interval in ['1wk', '1mo']:
                period_map = {'1wk': 'weekly', '1mo': 'monthly'}
                df = ak.stock_zh_a_hist(
                    symbol=symbol,
                    period=period_map[interval],
                    start_date=start_date,
                    end_date=end_date,
                    adjust="qfq"
                )
            elif interval in ['1m', '3m', '5m', '15m', '30m', '60m', '1h']:
                # 分钟级数据
                if interval == '3m':
                    # 获取1分钟数据然后重采样
                    df = self._get_minute_data_with_resample(symbol, start_date, end_date, '1m', '3min')
                else:
                    df = self._get_minute_data(symbol, start_date, end_date, interval)
            else:
                raise ValueError(f"不支持的时间周期: {interval}")
            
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
            self.cache.set(symbol, start_date_str, end_date_str, interval, 'CN', df)
        
        return df
    
    def get_realtime_data(
        self,
        symbol: str,
        interval: str = '1m',
    ) -> pd.DataFrame:
        """
        获取A股实时K线数据
        
        Args:
            symbol: 股票代码
            interval: 时间周期
        
        Returns:
            DataFrame with columns: ['Open', 'High', 'Low', 'Close', 'Volume']
        """
        # 获取最近的数据
        end_date = datetime.now()
        start_date = end_date.replace(day=1)  # 获取本月数据
        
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
        if isinstance(date, (datetime, date)):
            date_str = date.strftime('%Y%m%d')
        else:
            date_str = date
        
        # 日内数据需要分钟级周期
        if interval not in ['1m', '3m', '5m', '15m', '30m', '60m']:
            raise ValueError(f"日内数据仅支持分钟级周期，当前周期: {interval}")
        
        return self.get_historical_data(symbol, date_str, date_str, interval)
    
    def _get_minute_data(
        self,
        symbol: str,
        start_date: str,
        end_date: str,
        interval: str,
    ) -> pd.DataFrame:
        """
        获取分钟级数据
        
        Args:
            symbol: 股票代码
            start_date: 开始日期（YYYYMMDD格式）
            end_date: 结束日期（YYYYMMDD格式）
            interval: 时间周期
        
        Returns:
            DataFrame
        """
        ak_interval = self.AKSHARE_INTERVAL_MAP.get(interval)
        if ak_interval is None:
            raise ValueError(f"akshare不支持的时间周期: {interval}")
        
        # akshare的分钟数据API
        try:
            df = ak.stock_zh_a_hist_min_em(
                symbol=symbol,
                start_date=start_date,
                end_date=end_date,
                period=ak_interval,
                adjust="qfq"
            )
        except Exception as e:
            # 如果失败，尝试使用另一个API
            try:
                df = ak.stock_intraday_em(symbol=symbol)
                # 过滤日期范围
                if '时间' in df.columns:
                    df['时间'] = pd.to_datetime(df['时间'])
                    df = df.set_index('时间')
                    start_dt = pd.to_datetime(start_date)
                    end_dt = pd.to_datetime(end_date) + pd.Timedelta(days=1)
                    df = df[(df.index >= start_dt) & (df.index < end_dt)]
            except:
                raise ValueError(f"无法获取分钟级数据: {e}")
        
        return df
    
    def _get_minute_data_with_resample(
        self,
        symbol: str,
        start_date: str,
        end_date: str,
        source_interval: str,
        target_interval: str,
    ) -> pd.DataFrame:
        """
        获取分钟数据并重采样到目标周期
        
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
        df = self._get_minute_data(symbol, start_date, end_date, source_interval)
        
        if df.empty:
            return df
        
        # 确保索引是DatetimeIndex
        if not isinstance(df.index, pd.DatetimeIndex):
            df.index = pd.to_datetime(df.index)
        
        # 重采样
        df_resampled = df.resample(target_interval).agg({
            'Open': 'first',
            'High': 'max',
            'Low': 'min',
            'Close': 'last',
            'Volume': 'sum',
        }).dropna()
        
        return df_resampled
    
    def _normalize_symbol(self, symbol: str) -> str:
        """
        标准化股票代码格式
        将 '000001.SZ' 或 '000001' 转换为akshare需要的格式
        """
        # 移除后缀
        if '.' in symbol:
            symbol = symbol.split('.')[0]
        
        # 确保是6位数字
        if len(symbol) == 6 and symbol.isdigit():
            return symbol
        elif len(symbol) < 6 and symbol.isdigit():
            return symbol.zfill(6)
        else:
            return symbol

