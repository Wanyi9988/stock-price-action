"""
支撑阻力识别模块
识别水平支撑位和阻力位
"""

from typing import Dict, List, Tuple, Optional
import pandas as pd
import numpy as np
from collections import defaultdict


class SupportResistanceAnalyzer:
    """支撑阻力分析器"""
    
    def __init__(
        self,
        window: int = 20,
        min_touches: int = 2,
        tolerance: float = 0.02
    ):
        """
        初始化支撑阻力分析器
        
        Args:
            window: 分析窗口大小
            min_touches: 形成支撑/阻力所需的最少触及次数
            tolerance: 价格容差（百分比），如0.02表示2%
        """
        self.window = window
        self.min_touches = min_touches
        self.tolerance = tolerance
    
    def find_levels(
        self,
        data: pd.DataFrame,
        lookback: Optional[int] = None
    ) -> Dict[str, List[Dict]]:
        """
        识别支撑位和阻力位
        
        Args:
            data: K线数据，必须包含 'High', 'Low', 'Close' 列
            lookback: 回看周期，如果为None则使用全部数据
        
        Returns:
            {
                'support': [
                    {
                        'price': float,
                        'strength': float,  # 0-1，基于触及次数
                        'touches': int,
                        'first_touch': datetime,
                        'last_touch': datetime,
                    },
                    ...
                ],
                'resistance': [...],
            }
        """
        if lookback is None:
            lookback = len(data)
        
        recent_data = data.tail(lookback).copy()
        
        # 识别支撑位（基于低点）
        support_levels = self._find_support_levels(recent_data)
        
        # 识别阻力位（基于高点）
        resistance_levels = self._find_resistance_levels(recent_data)
        
        return {
            'support': support_levels,
            'resistance': resistance_levels,
        }
    
    def _find_support_levels(self, data: pd.DataFrame) -> List[Dict]:
        """识别支撑位"""
        # 收集所有低点
        lows = data['Low'].values
        indices = np.arange(len(data))
        
        # 使用滑动窗口识别价格聚集区域
        price_clusters = self._cluster_prices(lows, indices)
        
        # 过滤并格式化支撑位
        support_levels = []
        for cluster in price_clusters:
            if cluster['count'] >= self.min_touches:
                avg_price = cluster['price']
                touches = cluster['indices']
                
                # 计算强度（基于触及次数和最近性）
                strength = min(1.0, cluster['count'] / 5.0)
                
                # 找到第一次和最后一次触及
                first_idx = min(touches)
                last_idx = max(touches)
                first_touch = data.index[first_idx]
                last_touch = data.index[last_idx]
                
                support_levels.append({
                    'price': avg_price,
                    'strength': strength,
                    'touches': cluster['count'],
                    'first_touch': first_touch,
                    'last_touch': last_touch,
                })
        
        # 按价格排序
        support_levels.sort(key=lambda x: x['price'], reverse=True)
        
        return support_levels
    
    def _find_resistance_levels(self, data: pd.DataFrame) -> List[Dict]:
        """识别阻力位"""
        # 收集所有高点
        highs = data['High'].values
        indices = np.arange(len(data))
        
        # 使用滑动窗口识别价格聚集区域
        price_clusters = self._cluster_prices(highs, indices)
        
        # 过滤并格式化阻力位
        resistance_levels = []
        for cluster in price_clusters:
            if cluster['count'] >= self.min_touches:
                avg_price = cluster['price']
                touches = cluster['indices']
                
                # 计算强度
                strength = min(1.0, cluster['count'] / 5.0)
                
                # 找到第一次和最后一次触及
                first_idx = min(touches)
                last_idx = max(touches)
                first_touch = data.index[first_idx]
                last_touch = data.index[last_idx]
                
                resistance_levels.append({
                    'price': avg_price,
                    'strength': strength,
                    'touches': cluster['count'],
                    'first_touch': first_touch,
                    'last_touch': last_touch,
                })
        
        # 按价格排序
        resistance_levels.sort(key=lambda x: x['price'])
        
        return resistance_levels
    
    def _cluster_prices(
        self,
        prices: np.ndarray,
        indices: np.ndarray
    ) -> List[Dict]:
        """
        将价格聚类到支撑/阻力区域
        
        Returns:
            聚类列表，每个元素包含:
            {
                'price': float,  # 平均价格
                'count': int,     # 触及次数
                'indices': List[int],  # 触及的索引
            }
        """
        if len(prices) == 0:
            return []
        
        clusters = []
        used_indices = set()
        
        # 按价格排序索引
        sorted_indices = sorted(range(len(prices)), key=lambda i: prices[i])
        
        for i in sorted_indices:
            if i in used_indices:
                continue
            
            price = prices[i]
            cluster_indices = [i]
            used_indices.add(i)
            
            # 查找在容差范围内的其他价格
            price_range = price * self.tolerance
            for j in sorted_indices:
                if j in used_indices or j == i:
                    continue
                
                if abs(prices[j] - price) <= price_range:
                    cluster_indices.append(j)
                    used_indices.add(j)
            
            # 如果聚类足够大，添加到结果中
            if len(cluster_indices) >= self.min_touches:
                avg_price = np.mean([prices[idx] for idx in cluster_indices])
                clusters.append({
                    'price': avg_price,
                    'count': len(cluster_indices),
                    'indices': cluster_indices,
                })
        
        return clusters
    
    def find_dynamic_levels(
        self,
        data: pd.DataFrame,
        ma_period: int = 20
    ) -> Dict[str, float]:
        """
        识别动态支撑阻力位（移动平均线）
        
        Args:
            data: K线数据
            ma_period: 移动平均周期
        
        Returns:
            {
                'ma_support': float,  # 移动平均支撑位
                'ma_resistance': float,  # 移动平均阻力位
            }
        """
        if len(data) < ma_period:
            return {
                'ma_support': None,
                'ma_resistance': None,
            }
        
        # 计算移动平均
        ma = data['Close'].rolling(window=ma_period).mean().iloc[-1]
        
        # 计算标准差带
        std = data['Close'].rolling(window=ma_period).std().iloc[-1]
        
        return {
            'ma_support': ma - std,
            'ma_resistance': ma + std,
            'ma_middle': ma,
        }

