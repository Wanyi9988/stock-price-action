"""
持续模式检测模块
检测旗形、三角整理、通道、矩形整理等持续模式
"""

from typing import Dict, List, Optional
import pandas as pd
import numpy as np
from scipy.signal import find_peaks


class ContinuationPatternDetector:
    """持续模式检测器"""
    
    def __init__(
        self,
        min_pattern_bars: int = 10,
        price_tolerance: float = 0.02,
        volume_threshold: float = 0.5,
    ):
        """
        初始化持续模式检测器
        
        Args:
            min_pattern_bars: 形成模式所需的最少K线数量
            price_tolerance: 价格容差（百分比）
            volume_threshold: 成交量阈值（相对于平均成交量的倍数）
        """
        self.min_pattern_bars = min_pattern_bars
        self.price_tolerance = price_tolerance
        self.volume_threshold = volume_threshold
    
    def detect_all(self, data: pd.DataFrame) -> List[Dict]:
        """
        检测所有持续模式
        
        Args:
            data: K线数据
        
        Returns:
            持续模式列表，每个元素包含:
            {
                'pattern': str,  # 模式类型
                'type': 'continuation',
                'direction': 'bullish' | 'bearish',
                'confidence': float,  # 0-1
                'start_date': datetime,
                'end_date': datetime,
                'details': {...},  # 模式特定详情
            }
        """
        if len(data) < self.min_pattern_bars:
            return []
        
        patterns = []
        
        # 检测旗形
        patterns.extend(self.detect_flags(data))
        
        # 检测三角整理
        patterns.extend(self.detect_triangles(data))
        
        # 检测通道
        patterns.extend(self.detect_channels(data))
        
        # 检测矩形整理
        patterns.extend(self.detect_rectangles(data))
        
        # 检测杯柄形态
        patterns.extend(self.detect_cup_handle(data))
        
        return patterns
    
    def detect_flags(self, data: pd.DataFrame) -> List[Dict]:
        """检测旗形模式"""
        patterns = []
        
        if len(data) < self.min_pattern_bars * 2:
            return patterns
        
        # 检测看涨旗形
        bullish_flags = self._find_bullish_flag(data)
        for bf in bullish_flags:
            patterns.append({
                'pattern': 'bullish_flag',
                'type': 'continuation',
                'direction': 'bullish',
                'confidence': bf['confidence'],
                'start_date': bf['start_date'],
                'end_date': bf['end_date'],
                'details': {
                    'pole': bf['pole'],
                    'flag': bf['flag'],
                },
            })
        
        # 检测看跌旗形
        bearish_flags = self._find_bearish_flag(data)
        for bf in bearish_flags:
            patterns.append({
                'pattern': 'bearish_flag',
                'type': 'continuation',
                'direction': 'bearish',
                'confidence': bf['confidence'],
                'start_date': bf['start_date'],
                'end_date': bf['end_date'],
                'details': {
                    'pole': bf['pole'],
                    'flag': bf['flag'],
                },
            })
        
        return patterns
    
    def detect_triangles(self, data: pd.DataFrame) -> List[Dict]:
        """检测三角整理模式"""
        patterns = []
        
        if len(data) < self.min_pattern_bars * 2:
            return patterns
        
        # 检测上升三角形
        ascending_triangles = self._find_ascending_triangle(data)
        for at in ascending_triangles:
            patterns.append({
                'pattern': 'ascending_triangle',
                'type': 'continuation',
                'direction': 'bullish',
                'confidence': at['confidence'],
                'start_date': at['start_date'],
                'end_date': at['end_date'],
                'details': {
                    'resistance': at['resistance'],
                    'support_line': at['support_line'],
                },
            })
        
        # 检测下降三角形
        descending_triangles = self._find_descending_triangle(data)
        for dt in descending_triangles:
            patterns.append({
                'pattern': 'descending_triangle',
                'type': 'continuation',
                'direction': 'bearish',
                'confidence': dt['confidence'],
                'start_date': dt['start_date'],
                'end_date': dt['end_date'],
                'details': {
                    'support': dt['support'],
                    'resistance_line': dt['resistance_line'],
                },
            })
        
        # 检测对称三角形
        symmetrical_triangles = self._find_symmetrical_triangle(data)
        for st in symmetrical_triangles:
            patterns.append({
                'pattern': 'symmetrical_triangle',
                'type': 'continuation',
                'direction': 'neutral',  # 对称三角形方向不明确
                'confidence': st['confidence'],
                'start_date': st['start_date'],
                'end_date': st['end_date'],
                'details': {
                    'upper_line': st['upper_line'],
                    'lower_line': st['lower_line'],
                },
            })
        
        return patterns
    
    def detect_channels(self, data: pd.DataFrame) -> List[Dict]:
        """检测通道模式"""
        patterns = []
        
        if len(data) < self.min_pattern_bars * 2:
            return patterns
        
        # 检测上升通道
        ascending_channels = self._find_ascending_channel(data)
        for ac in ascending_channels:
            patterns.append({
                'pattern': 'ascending_channel',
                'type': 'continuation',
                'direction': 'bullish',
                'confidence': ac['confidence'],
                'start_date': ac['start_date'],
                'end_date': ac['end_date'],
                'details': {
                    'upper_line': ac['upper_line'],
                    'lower_line': ac['lower_line'],
                },
            })
        
        # 检测下降通道
        descending_channels = self._find_descending_channel(data)
        for dc in descending_channels:
            patterns.append({
                'pattern': 'descending_channel',
                'type': 'continuation',
                'direction': 'bearish',
                'confidence': dc['confidence'],
                'start_date': dc['start_date'],
                'end_date': dc['end_date'],
                'details': {
                    'upper_line': dc['upper_line'],
                    'lower_line': dc['lower_line'],
                },
            })
        
        return patterns
    
    def detect_rectangles(self, data: pd.DataFrame) -> List[Dict]:
        """检测矩形整理模式"""
        patterns = []
        
        if len(data) < self.min_pattern_bars:
            return patterns
        
        rectangles = self._find_rectangle(data)
        for rect in rectangles:
            patterns.append({
                'pattern': 'rectangle',
                'type': 'continuation',
                'direction': rect['direction'],
                'confidence': rect['confidence'],
                'start_date': rect['start_date'],
                'end_date': rect['end_date'],
                'details': {
                    'resistance': rect['resistance'],
                    'support': rect['support'],
                },
            })
        
        return patterns
    
    def _find_bullish_flag(self, data: pd.DataFrame) -> List[Dict]:
        """查找看涨旗形"""
        patterns = []
        
        if len(data) < self.min_pattern_bars * 2:
            return patterns
        
        # 将数据分为两部分：旗杆和旗面
        mid_point = len(data) // 2
        
        pole_data = data.iloc[:mid_point]
        flag_data = data.iloc[mid_point:]
        
        # 检查旗杆：应该是快速上涨
        pole_start = pole_data['Close'].iloc[0]
        pole_end = pole_data['Close'].iloc[-1]
        pole_change = (pole_end - pole_start) / pole_start
        
        if pole_change < 0.05:  # 旗杆涨幅至少5%
            return patterns
        
        # 检查旗面：应该是小幅整理，略微向下倾斜
        flag_highs = flag_data['High'].values
        flag_lows = flag_data['Low'].values
        flag_indices = np.arange(len(flag_data))
        
        # 拟合旗面的上下边界
        high_slope, high_intercept = np.polyfit(flag_indices, flag_highs, 1)
        low_slope, low_intercept = np.polyfit(flag_indices, flag_lows, 1)
        
        # 旗面应该收敛（两条线斜率接近且为负）
        if high_slope < 0 and low_slope < 0:
            slope_diff = abs(high_slope - low_slope)
            if slope_diff < abs(high_slope) * 0.3:  # 斜率接近
                confidence = 0.6
                
                patterns.append({
                    'start_date': data.index[0],
                    'end_date': data.index[-1],
                    'pole': {
                        'start_price': pole_start,
                        'end_price': pole_end,
                        'change': pole_change,
                    },
                    'flag': {
                        'upper_line': {'slope': high_slope, 'intercept': high_intercept},
                        'lower_line': {'slope': low_slope, 'intercept': low_intercept},
                    },
                    'confidence': confidence,
                })
        
        return patterns
    
    def _find_bearish_flag(self, data: pd.DataFrame) -> List[Dict]:
        """查找看跌旗形"""
        patterns = []
        
        if len(data) < self.min_pattern_bars * 2:
            return patterns
        
        # 将数据分为两部分：旗杆和旗面
        mid_point = len(data) // 2
        
        pole_data = data.iloc[:mid_point]
        flag_data = data.iloc[mid_point:]
        
        # 检查旗杆：应该是快速下跌
        pole_start = pole_data['Close'].iloc[0]
        pole_end = pole_data['Close'].iloc[-1]
        pole_change = (pole_end - pole_start) / pole_start
        
        if pole_change > -0.05:  # 旗杆跌幅至少5%
            return patterns
        
        # 检查旗面：应该是小幅整理，略微向上倾斜
        flag_highs = flag_data['High'].values
        flag_lows = flag_data['Low'].values
        flag_indices = np.arange(len(flag_data))
        
        # 拟合旗面的上下边界
        high_slope, high_intercept = np.polyfit(flag_indices, flag_highs, 1)
        low_slope, low_intercept = np.polyfit(flag_indices, flag_lows, 1)
        
        # 旗面应该收敛（两条线斜率接近且为正）
        if high_slope > 0 and low_slope > 0:
            slope_diff = abs(high_slope - low_slope)
            if slope_diff < abs(high_slope) * 0.3:  # 斜率接近
                confidence = 0.6
                
                patterns.append({
                    'start_date': data.index[0],
                    'end_date': data.index[-1],
                    'pole': {
                        'start_price': pole_start,
                        'end_price': pole_end,
                        'change': pole_change,
                    },
                    'flag': {
                        'upper_line': {'slope': high_slope, 'intercept': high_intercept},
                        'lower_line': {'slope': low_slope, 'intercept': low_intercept},
                    },
                    'confidence': confidence,
                })
        
        return patterns
    
    def _find_ascending_triangle(self, data: pd.DataFrame) -> List[Dict]:
        """查找上升三角形"""
        patterns = []
        
        if len(data) < self.min_pattern_bars:
            return patterns
        
        recent_data = data.tail(self.min_pattern_bars * 2)
        highs = recent_data['High'].values
        lows = recent_data['Low'].values
        indices = np.arange(len(recent_data))
        
        # 上升三角形：水平阻力线，上升支撑线
        # 检查阻力线是否水平
        resistance_price = np.mean(highs)
        resistance_std = np.std(highs)
        resistance_cv = resistance_std / resistance_price  # 变异系数
        
        if resistance_cv <= self.price_tolerance:
            # 检查支撑线是否上升
            low_slope, low_intercept = np.polyfit(indices, lows, 1)
            
            if low_slope > 0:  # 支撑线上升
                confidence = 0.7 * (1.0 - resistance_cv / self.price_tolerance)
                
                patterns.append({
                    'start_date': recent_data.index[0],
                    'end_date': recent_data.index[-1],
                    'resistance': resistance_price,
                    'support_line': {'slope': low_slope, 'intercept': low_intercept},
                    'confidence': confidence,
                })
        
        return patterns
    
    def _find_descending_triangle(self, data: pd.DataFrame) -> List[Dict]:
        """查找下降三角形"""
        patterns = []
        
        if len(data) < self.min_pattern_bars:
            return patterns
        
        recent_data = data.tail(self.min_pattern_bars * 2)
        highs = recent_data['High'].values
        lows = recent_data['Low'].values
        indices = np.arange(len(recent_data))
        
        # 下降三角形：水平支撑线，下降阻力线
        # 检查支撑线是否水平
        support_price = np.mean(lows)
        support_std = np.std(lows)
        support_cv = support_std / support_price
        
        if support_cv <= self.price_tolerance:
            # 检查阻力线是否下降
            high_slope, high_intercept = np.polyfit(indices, highs, 1)
            
            if high_slope < 0:  # 阻力线下降
                confidence = 0.7 * (1.0 - support_cv / self.price_tolerance)
                
                patterns.append({
                    'start_date': recent_data.index[0],
                    'end_date': recent_data.index[-1],
                    'support': support_price,
                    'resistance_line': {'slope': high_slope, 'intercept': high_intercept},
                    'confidence': confidence,
                })
        
        return patterns
    
    def _find_symmetrical_triangle(self, data: pd.DataFrame) -> List[Dict]:
        """查找对称三角形"""
        patterns = []
        
        if len(data) < self.min_pattern_bars:
            return patterns
        
        recent_data = data.tail(self.min_pattern_bars * 2)
        highs = recent_data['High'].values
        lows = recent_data['Low'].values
        indices = np.arange(len(recent_data))
        
        # 对称三角形：两条线都向中间收敛
        high_slope, high_intercept = np.polyfit(indices, highs, 1)
        low_slope, low_intercept = np.polyfit(indices, lows, 1)
        
        # 检查是否收敛（一条线下降，一条线上升）
        if high_slope < 0 and low_slope > 0:
            # 检查初始距离和最终距离
            start_dist = (high_intercept + high_slope * 0) - (low_intercept + low_slope * 0)
            end_dist = (high_intercept + high_slope * len(indices)) - (low_intercept + low_slope * len(indices))
            
            if end_dist < start_dist * 0.5:  # 距离缩小至少50%
                confidence = min(0.7, abs(start_dist - end_dist) / start_dist)
                
                patterns.append({
                    'start_date': recent_data.index[0],
                    'end_date': recent_data.index[-1],
                    'upper_line': {'slope': high_slope, 'intercept': high_intercept},
                    'lower_line': {'slope': low_slope, 'intercept': low_intercept},
                    'confidence': confidence,
                })
        
        return patterns
    
    def _find_ascending_channel(self, data: pd.DataFrame) -> List[Dict]:
        """查找上升通道"""
        patterns = []
        
        if len(data) < self.min_pattern_bars:
            return patterns
        
        recent_data = data.tail(self.min_pattern_bars * 2)
        highs = recent_data['High'].values
        lows = recent_data['Low'].values
        indices = np.arange(len(recent_data))
        
        # 上升通道：两条平行上升线
        high_slope, high_intercept = np.polyfit(indices, highs, 1)
        low_slope, low_intercept = np.polyfit(indices, lows, 1)
        
        # 检查两条线是否都上升且平行
        if high_slope > 0 and low_slope > 0:
            slope_diff = abs(high_slope - low_slope)
            if slope_diff < abs(high_slope) * 0.2:  # 斜率接近（平行）
                # 计算通道宽度的一致性
                distances = []
                for i in indices:
                    upper_price = high_intercept + high_slope * i
                    lower_price = low_intercept + low_slope * i
                    distances.append(upper_price - lower_price)
                
                dist_std = np.std(distances)
                dist_mean = np.mean(distances)
                dist_cv = dist_std / dist_mean
                
                if dist_cv < 0.15:  # 通道宽度相对稳定
                    confidence = 0.6 * (1.0 - dist_cv)
                    
                    patterns.append({
                        'start_date': recent_data.index[0],
                        'end_date': recent_data.index[-1],
                        'upper_line': {'slope': high_slope, 'intercept': high_intercept},
                        'lower_line': {'slope': low_slope, 'intercept': low_intercept},
                        'confidence': confidence,
                    })
        
        return patterns
    
    def _find_descending_channel(self, data: pd.DataFrame) -> List[Dict]:
        """查找下降通道"""
        patterns = []
        
        if len(data) < self.min_pattern_bars:
            return patterns
        
        recent_data = data.tail(self.min_pattern_bars * 2)
        highs = recent_data['High'].values
        lows = recent_data['Low'].values
        indices = np.arange(len(recent_data))
        
        # 下降通道：两条平行下降线
        high_slope, high_intercept = np.polyfit(indices, highs, 1)
        low_slope, low_intercept = np.polyfit(indices, lows, 1)
        
        # 检查两条线是否都下降且平行
        if high_slope < 0 and low_slope < 0:
            slope_diff = abs(high_slope - low_slope)
            if slope_diff < abs(high_slope) * 0.2:  # 斜率接近（平行）
                # 计算通道宽度的一致性
                distances = []
                for i in indices:
                    upper_price = high_intercept + high_slope * i
                    lower_price = low_intercept + low_slope * i
                    distances.append(upper_price - lower_price)
                
                dist_std = np.std(distances)
                dist_mean = np.mean(distances)
                dist_cv = dist_std / dist_mean
                
                if dist_cv < 0.15:  # 通道宽度相对稳定
                    confidence = 0.6 * (1.0 - dist_cv)
                    
                    patterns.append({
                        'start_date': recent_data.index[0],
                        'end_date': recent_data.index[-1],
                        'upper_line': {'slope': high_slope, 'intercept': high_intercept},
                        'lower_line': {'slope': low_slope, 'intercept': low_intercept},
                        'confidence': confidence,
                    })
        
        return patterns
    
    def _find_rectangle(self, data: pd.DataFrame) -> List[Dict]:
        """查找矩形整理"""
        patterns = []
        
        if len(data) < self.min_pattern_bars:
            return patterns
        
        recent_data = data.tail(self.min_pattern_bars)
        highs = recent_data['High'].values
        lows = recent_data['Low'].values
        
        # 检查是否有明确的支撑和阻力水平
        resistance_price = np.mean(highs)
        support_price = np.mean(lows)
        
        resistance_std = np.std(highs)
        support_std = np.std(lows)
        
        resistance_cv = resistance_std / resistance_price
        support_cv = support_std / support_price
        
        # 如果支撑和阻力都相对水平
        if resistance_cv <= self.price_tolerance and support_cv <= self.price_tolerance:
            # 检查价格是否在支撑和阻力之间震荡
            price_range = resistance_price - support_price
            if price_range > 0:
                # 计算价格在区间内的比例
                in_range_count = 0
                for _, row in recent_data.iterrows():
                    if support_price <= row['Close'] <= resistance_price:
                        in_range_count += 1
                
                in_range_ratio = in_range_count / len(recent_data)
                
                if in_range_ratio >= 0.7:  # 至少70%的时间在区间内
                    # 判断方向（基于进入区间前的趋势）
                    if len(data) > len(recent_data):
                        before_data = data.iloc[-len(recent_data) - 10:-len(recent_data)]
                        before_trend = (before_data['Close'].iloc[-1] - before_data['Close'].iloc[0]) / before_data['Close'].iloc[0]
                        
                        if before_trend > 0.02:
                            direction = 'bullish'
                        elif before_trend < -0.02:
                            direction = 'bearish'
                        else:
                            direction = 'neutral'
                    else:
                        direction = 'neutral'
                    
                    confidence = 0.6 * in_range_ratio
                    
                    patterns.append({
                        'start_date': recent_data.index[0],
                        'end_date': recent_data.index[-1],
                        'resistance': resistance_price,
                        'support': support_price,
                        'direction': direction,
                        'confidence': confidence,
                    })
        
        return patterns
    
    def detect_cup_handle(self, data: pd.DataFrame) -> List[Dict]:
        """检测杯柄形态"""
        patterns = []
        
        if len(data) < self.min_pattern_bars * 3:
            return patterns
        
        # 杯柄形态需要足够的数据
        recent_data = data.tail(self.min_pattern_bars * 3)
        closes = recent_data['Close'].values
        highs = recent_data['High'].values
        lows = recent_data['Low'].values
        
        # 查找杯子的左边缘（高点）
        left_rim_idx = 0
        left_rim_price = highs[0]
        
        # 查找杯底（最低点）
        cup_bottom_idx = np.argmin(lows[:len(recent_data) * 2 // 3])
        cup_bottom_price = lows[cup_bottom_idx]
        
        # 查找杯子的右边缘（接近左边缘价格的高点）
        right_rim_start = cup_bottom_idx + 1
        right_rim_candidates = []
        for i in range(right_rim_start, len(recent_data) * 2 // 3):
            if abs(highs[i] - left_rim_price) / left_rim_price <= self.price_tolerance:
                right_rim_candidates.append((i, highs[i]))
        
        if not right_rim_candidates:
            return patterns
        
        # 选择最接近左边缘价格的右边缘
        right_rim_idx, right_rim_price = min(right_rim_candidates, key=lambda x: abs(x[1] - left_rim_price))
        
        # 检查杯子深度（至少20%）
        cup_depth = (left_rim_price - cup_bottom_price) / left_rim_price
        if cup_depth < 0.15:  # 杯子深度至少15%
            return patterns
        
        # 查找柄部（杯子右边缘后的整理）
        handle_start = right_rim_idx + 1
        if handle_start >= len(recent_data) - 5:
            return patterns
        
        handle_data = recent_data.iloc[handle_start:]
        handle_highs = handle_data['High'].values
        handle_lows = handle_data['Low'].values
        
        # 柄部应该是一个小的下降或横盘整理
        handle_slope = (handle_highs[-1] - handle_highs[0]) / len(handle_highs) if len(handle_highs) > 1 else 0
        
        # 柄部不应该超过杯子高度的50%
        handle_depth = (handle_highs[0] - handle_lows.min()) / left_rim_price
        if handle_depth > cup_depth * 0.5:
            return patterns
        
        # 如果满足条件，识别为杯柄形态
        confidence = 0.7 * min(1.0, cup_depth / 0.3)  # 杯子越深，置信度越高
        
        patterns.append({
            'start_date': recent_data.index[0],
            'end_date': recent_data.index[-1],
            'cup': {
                'left_rim_price': left_rim_price,
                'right_rim_price': right_rim_price,
                'bottom_price': cup_bottom_price,
                'depth': cup_depth,
            },
            'handle': {
                'start_price': handle_highs[0],
                'end_price': handle_highs[-1],
                'depth': handle_depth,
                'slope': handle_slope,
            },
            'confidence': confidence,
        })
        
        return patterns

