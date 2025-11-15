"""
数据缓存模块
实现数据缓存机制，减少API调用
"""

import os
import pickle
import hashlib
from typing import Optional
from datetime import datetime, timedelta
import pandas as pd
from pathlib import Path


class DataCache:
    """数据缓存器"""
    
    def __init__(self, cache_dir: str = ".cache", default_ttl: int = 3600):
        """
        初始化缓存器
        
        Args:
            cache_dir: 缓存目录路径
            default_ttl: 默认缓存过期时间（秒），默认1小时
        """
        self.cache_dir = Path(cache_dir)
        self.default_ttl = default_ttl
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_cache_key(self, symbol: str, start_date: str, end_date: str, interval: str, market: str) -> str:
        """
        生成缓存键
        
        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            interval: 时间周期
            market: 市场类型
        
        Returns:
            缓存键（文件名）
        """
        key_string = f"{market}:{symbol}:{start_date}:{end_date}:{interval}"
        key_hash = hashlib.md5(key_string.encode()).hexdigest()
        return f"{key_hash}.pkl"
    
    def get(self, symbol: str, start_date: str, end_date: str, interval: str, market: str) -> Optional[pd.DataFrame]:
        """
        从缓存获取数据
        
        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            interval: 时间周期
            market: 市场类型
        
        Returns:
            DataFrame或None（如果缓存不存在或已过期）
        """
        cache_key = self._get_cache_key(symbol, start_date, end_date, interval, market)
        cache_path = self.cache_dir / cache_key
        
        if not cache_path.exists():
            return None
        
        try:
            # 检查文件修改时间
            file_mtime = datetime.fromtimestamp(cache_path.stat().st_mtime)
            if datetime.now() - file_mtime > timedelta(seconds=self.default_ttl):
                # 缓存已过期，删除文件
                cache_path.unlink()
                return None
            
            # 读取缓存
            with open(cache_path, 'rb') as f:
                cached_data = pickle.load(f)
            
            # 验证缓存数据的有效性
            if isinstance(cached_data, dict):
                if 'data' in cached_data and 'metadata' in cached_data:
                    metadata = cached_data['metadata']
                    # 检查元数据是否匹配
                    if (metadata.get('symbol') == symbol and
                        metadata.get('interval') == interval and
                        metadata.get('market') == market):
                        return cached_data['data']
            
            return None
            
        except Exception as e:
            # 缓存文件损坏，删除它
            try:
                cache_path.unlink()
            except:
                pass
            return None
    
    def set(self, symbol: str, start_date: str, end_date: str, interval: str, market: str, data: pd.DataFrame):
        """
        将数据存入缓存
        
        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            interval: 时间周期
            market: 市场类型
            data: 要缓存的数据
        """
        cache_key = self._get_cache_key(symbol, start_date, end_date, interval, market)
        cache_path = self.cache_dir / cache_key
        
        try:
            cached_data = {
                'data': data,
                'metadata': {
                    'symbol': symbol,
                    'start_date': start_date,
                    'end_date': end_date,
                    'interval': interval,
                    'market': market,
                    'cached_at': datetime.now().isoformat(),
                }
            }
            
            with open(cache_path, 'wb') as f:
                pickle.dump(cached_data, f)
                
        except Exception as e:
            # 缓存写入失败，但不影响主流程
            pass
    
    def clear(self, pattern: Optional[str] = None):
        """
        清除缓存
        
        Args:
            pattern: 可选的文件名模式，如果为None则清除所有缓存
        """
        if pattern:
            for cache_file in self.cache_dir.glob(pattern):
                try:
                    cache_file.unlink()
                except:
                    pass
        else:
            for cache_file in self.cache_dir.glob("*.pkl"):
                try:
                    cache_file.unlink()
                except:
                    pass
    
    def get_cache_size(self) -> int:
        """
        获取缓存大小（文件数量）
        
        Returns:
            缓存文件数量
        """
        return len(list(self.cache_dir.glob("*.pkl")))

