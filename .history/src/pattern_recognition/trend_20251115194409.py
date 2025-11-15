"""
趋势识别模块
识别上升趋势、下降趋势和横盘整理
"""

from typing import Dict, List, Tuple, Optional
import pandas as pd
import numpy as np
from scipy.signal import find_peaks


class TrendAnalyzer:
    """趋势分析器"""
    
    def __init__(self, min_trend_bars: int = 5):
        """
        初始化趋势分析器
        
        Args:
            min_trend_bars: 形成趋势所需的最少K线数量
        """
        self.min_trend_bars = min_trend_bars
    
    def identify_trend(
        self,
        data: pd.DataFrame,
        lookback: int = 20
    ) -> Dict[str, any]:
        """
        识别当前趋势
        
        Args:
            data: K线数据，必须包含 'High', 'Low', 'Close' 列
            lookback: 回看周期
        
        Returns:
            包含趋势信息的字典:
            {
                'trend': 'up' | 'down' | 'sideways',
                'strength': float,  # 趋势强度 0-1
                'higher_highs': bool,
                'higher_lows': bool,
                'lower_highs': bool,
                'lower_lows': bool,
                'trend_lines': [...],  # 趋势线信息
            }
        """
        if len(data) < self.min_trend_bars:
            return {
                'trend': 'sideways',
                'strength': 0.0,
                'higher_highs': False,
                'higher_lows': False,
                'lower_highs': False,
                'lower_lows': False,
                'trend_lines': [],
            }
        
        # 使用最近的数据进行分析
        recent_data = data.tail(lookback).copy()
        
        # 识别高点和低点
        highs = self._find_peaks(recent_data['High'].values)
        lows = self._find_troughs(recent_data['Low'].values)
        
        # 分析趋势特征
        higher_highs = self._check_higher_highs(recent_data, highs)
        higher_lows = self._check_higher_lows(recent_data, lows)
        lower_highs = self._check_lower_highs(recent_data, highs)
        lower_lows = self._check_lower_lows(recent_data, lows)
        
        # 计算趋势强度
        up_signals = sum([higher_highs, higher_lows])
        down_signals = sum([lower_highs, lower_lows])
        
        # 判断趋势方向
        if up_signals >= 2 and not lower_highs and not lower_lows:
            trend = 'up'
            strength = min(1.0, up_signals / 2.0)
        elif down_signals >= 2 and not higher_highs and not higher_lows:
            trend = 'down'
            strength = min(1.0, down_signals / 2.0)
        else:
            trend = 'sideways'
            strength = 1.0 - abs(up_signals - down_signals) / 2.0
        
        # 计算趋势线
        trend_lines = self._calculate_trend_lines(recent_data, highs, lows)
        
        return {
            'trend': trend,
            'strength': strength,
            'higher_highs': higher_highs,
            'higher_lows': higher_lows,
            'lower_highs': lower_highs,
            'lower_lows': lower_lows,
            'trend_lines': trend_lines,
        }
    
    def _find_peaks(self, values: np.ndarray, prominence: Optional[float] = None) -> List[int]:
        """查找峰值点"""
        if len(values) < 3:
            return []
        
        if prominence is None:
            prominence = np.std(values) * 0.3
        
        peaks, _ = find_peaks(values, prominence=prominence)
        return peaks.tolist()
    
    def _find_troughs(self, values: np.ndarray, prominence: Optional[float] = None) -> List[int]:
        """查找谷值点"""
        if len(values) < 3:
            return []
        
        if prominence is None:
            prominence = np.std(values) * 0.3
        
        # 反转数组以使用find_peaks查找谷值
        inverted = -values
        peaks, _ = find_peaks(inverted, prominence=prominence)
        return peaks.tolist()
    
    def _check_higher_highs(self, data: pd.DataFrame, peaks: List[int]) -> bool:
        """检查是否有更高的高点"""
        if len(peaks) < 2:
            return False
        
        peak_values = [data['High'].iloc[i] for i in peaks[-2:]]
        return peak_values[-1] > peak_values[0]
    
    def _check_higher_lows(self, data: pd.DataFrame, troughs: List[int]) -> bool:
        """检查是否有更高的低点"""
        if len(troughs) < 2:
            return False
        
        trough_values = [data['Low'].iloc[i] for i in troughs[-2:]]
        return trough_values[-1] > trough_values[0]
    
    def _check_lower_highs(self, data: pd.DataFrame, peaks: List[int]) -> bool:
        """检查是否有更低的高点"""
        if len(peaks) < 2:
            return False
        
        peak_values = [data['High'].iloc[i] for i in peaks[-2:]]
        return peak_values[-1] < peak_values[0]
    
    def _check_lower_lows(self, data: pd.DataFrame, troughs: List[int]) -> bool:
        """检查是否有更低的低点"""
        if len(troughs) < 2:
            return False
        
        trough_values = [data['Low'].iloc[i] for i in troughs[-2:]]
        return trough_values[-1] < trough_values[0]
    
    def _calculate_trend_lines(
        self,
        data: pd.DataFrame,
        peaks: List[int],
        troughs: List[int]
    ) -> List[Dict]:
        """
        计算趋势线
        
        Returns:
            趋势线列表，每个元素包含:
            {
                'type': 'support' | 'resistance',
                'start_idx': int,
                'end_idx': int,
                'start_price': float,
                'end_price': float,
                'slope': float,
            }
        """
        trend_lines = []
        
        # 上升趋势线（支撑线）：连接低点
        if len(troughs) >= 2:
            idx1, idx2 = troughs[-2], troughs[-1]
            price1 = data['Low'].iloc[idx1]
            price2 = data['Low'].iloc[idx2]
            
            if price2 > price1:  # 上升趋势
                slope = (price2 - price1) / (idx2 - idx1) if idx2 != idx1 else 0
                trend_lines.append({
                    'type': 'support',
                    'start_idx': idx1,
                    'end_idx': idx2,
                    'start_price': price1,
                    'end_price': price2,
                    'slope': slope,
                })
        
        # 下降趋势线（阻力线）：连接高点
        if len(peaks) >= 2:
            idx1, idx2 = peaks[-2], peaks[-1]
            price1 = data['High'].iloc[idx1]
            price2 = data['High'].iloc[idx2]
            
            if price2 < price1:  # 下降趋势
                slope = (price2 - price1) / (idx2 - idx1) if idx2 != idx1 else 0
                trend_lines.append({
                    'type': 'resistance',
                    'start_idx': idx1,
                    'end_idx': idx2,
                    'start_price': price1,
                    'end_price': price2,
                    'slope': slope,
                })
        
        return trend_lines

