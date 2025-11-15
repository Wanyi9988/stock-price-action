"""
反转模式检测模块
检测双顶/双底、头肩顶/头肩底、三重顶/三重底、楔形反转等
"""

from typing import Dict, List, Optional, Tuple
import pandas as pd
import numpy as np
from scipy.signal import find_peaks


class ReversalPatternDetector:
    """反转模式检测器"""
    
    def __init__(
        self,
        min_pattern_bars: int = 10,
        peak_prominence: Optional[float] = None,
        trough_prominence: Optional[float] = None,
        price_tolerance: float = 0.02,
    ):
        """
        初始化反转模式检测器
        
        Args:
            min_pattern_bars: 形成模式所需的最少K线数量
            peak_prominence: 峰值突出度（如果为None则自动计算）
            trough_prominence: 谷值突出度（如果为None则自动计算）
            price_tolerance: 价格容差（百分比），用于判断价格是否接近
        """
        self.min_pattern_bars = min_pattern_bars
        self.peak_prominence = peak_prominence
        self.trough_prominence = trough_prominence
        self.price_tolerance = price_tolerance
    
    def detect_all(self, data: pd.DataFrame) -> List[Dict]:
        """
        检测所有反转模式
        
        Args:
            data: K线数据
        
        Returns:
            反转模式列表，每个元素包含:
            {
                'pattern': str,  # 模式类型
                'type': 'reversal',
                'direction': 'bearish' | 'bullish',
                'confidence': float,  # 0-1
                'start_date': datetime,
                'end_date': datetime,
                'details': {...},  # 模式特定详情
            }
        """
        if len(data) < self.min_pattern_bars:
            return []
        
        patterns = []
        
        # 检测双顶/双底
        patterns.extend(self.detect_double_top_bottom(data))
        
        # 检测头肩顶/头肩底
        patterns.extend(self.detect_head_shoulders(data))
        
        # 检测三重顶/三重底
        patterns.extend(self.detect_triple_top_bottom(data))
        
        # 检测楔形反转
        patterns.extend(self.detect_wedge_reversal(data))
        
        # 检测价格行为反转模式
        patterns.extend(self.detect_reversal_bars(data))
        
        # 检测圆顶/圆底
        patterns.extend(self.detect_rounding_top_bottom(data))
        
        # 检测岛形反转
        patterns.extend(self.detect_island_reversal(data))
        
        return patterns
    
    def detect_double_top_bottom(self, data: pd.DataFrame) -> List[Dict]:
        """检测双顶和双底"""
        patterns = []
        
        if len(data) < self.min_pattern_bars:
            return patterns
        
        # 查找峰值和谷值
        highs = data['High'].values
        lows = data['Low'].values
        
        peaks = self._find_peaks(highs)
        troughs = self._find_troughs(lows)
        
        # 检测双顶
        double_tops = self._find_double_tops(data, peaks)
        for dt in double_tops:
            patterns.append({
                'pattern': 'double_top',
                'type': 'reversal',
                'direction': 'bearish',
                'confidence': dt['confidence'],
                'start_date': dt['start_date'],
                'end_date': dt['end_date'],
                'details': {
                    'left_peak_price': dt['left_peak_price'],
                    'right_peak_price': dt['right_peak_price'],
                    'neckline': dt['neckline'],
                },
            })
        
        # 检测双底
        double_bottoms = self._find_double_bottoms(data, troughs)
        for db in double_bottoms:
            patterns.append({
                'pattern': 'double_bottom',
                'type': 'reversal',
                'direction': 'bullish',
                'confidence': db['confidence'],
                'start_date': db['start_date'],
                'end_date': db['end_date'],
                'details': {
                    'left_trough_price': db['left_trough_price'],
                    'right_trough_price': db['right_trough_price'],
                    'neckline': db['neckline'],
                },
            })
        
        return patterns
    
    def detect_head_shoulders(self, data: pd.DataFrame) -> List[Dict]:
        """检测头肩顶和头肩底"""
        patterns = []
        
        if len(data) < self.min_pattern_bars * 2:
            return patterns
        
        highs = data['High'].values
        lows = data['Low'].values
        
        peaks = self._find_peaks(highs)
        troughs = self._find_troughs(lows)
        
        # 检测头肩顶
        hs_tops = self._find_head_shoulders_top(data, peaks, troughs)
        for hst in hs_tops:
            patterns.append({
                'pattern': 'head_shoulders_top',
                'type': 'reversal',
                'direction': 'bearish',
                'confidence': hst['confidence'],
                'start_date': hst['start_date'],
                'end_date': hst['end_date'],
                'details': {
                    'left_shoulder': hst['left_shoulder'],
                    'head': hst['head'],
                    'right_shoulder': hst['right_shoulder'],
                    'neckline': hst['neckline'],
                },
            })
        
        # 检测头肩底
        hs_bottoms = self._find_head_shoulders_bottom(data, peaks, troughs)
        for hsb in hs_bottoms:
            patterns.append({
                'pattern': 'head_shoulders_bottom',
                'type': 'reversal',
                'direction': 'bullish',
                'confidence': hsb['confidence'],
                'start_date': hsb['start_date'],
                'end_date': hsb['end_date'],
                'details': {
                    'left_shoulder': hsb['left_shoulder'],
                    'head': hsb['head'],
                    'right_shoulder': hsb['right_shoulder'],
                    'neckline': hsb['neckline'],
                },
            })
        
        return patterns
    
    def detect_triple_top_bottom(self, data: pd.DataFrame) -> List[Dict]:
        """检测三重顶和三重底"""
        patterns = []
        
        if len(data) < self.min_pattern_bars * 2:
            return patterns
        
        highs = data['High'].values
        lows = data['Low'].values
        
        peaks = self._find_peaks(highs)
        troughs = self._find_troughs(lows)
        
        # 检测三重顶
        triple_tops = self._find_triple_tops(data, peaks)
        for tt in triple_tops:
            patterns.append({
                'pattern': 'triple_top',
                'type': 'reversal',
                'direction': 'bearish',
                'confidence': tt['confidence'],
                'start_date': tt['start_date'],
                'end_date': tt['end_date'],
                'details': {
                    'peaks': tt['peaks'],
                    'neckline': tt['neckline'],
                },
            })
        
        # 检测三重底
        triple_bottoms = self._find_triple_bottoms(data, troughs)
        for tb in triple_bottoms:
            patterns.append({
                'pattern': 'triple_bottom',
                'type': 'reversal',
                'direction': 'bullish',
                'confidence': tb['confidence'],
                'start_date': tb['start_date'],
                'end_date': tb['end_date'],
                'details': {
                    'troughs': tb['troughs'],
                    'neckline': tb['neckline'],
                },
            })
        
        return patterns
    
    def detect_wedge_reversal(self, data: pd.DataFrame) -> List[Dict]:
        """检测楔形反转"""
        patterns = []
        
        if len(data) < self.min_pattern_bars * 2:
            return patterns
        
        # 检测上升楔形（看跌）
        rising_wedges = self._find_rising_wedge(data)
        for rw in rising_wedges:
            patterns.append({
                'pattern': 'rising_wedge',
                'type': 'reversal',
                'direction': 'bearish',
                'confidence': rw['confidence'],
                'start_date': rw['start_date'],
                'end_date': rw['end_date'],
                'details': {
                    'upper_line': rw['upper_line'],
                    'lower_line': rw['lower_line'],
                },
            })
        
        # 检测下降楔形（看涨）
        falling_wedges = self._find_falling_wedge(data)
        for fw in falling_wedges:
            patterns.append({
                'pattern': 'falling_wedge',
                'type': 'reversal',
                'direction': 'bullish',
                'confidence': fw['confidence'],
                'start_date': fw['start_date'],
                'end_date': fw['end_date'],
                'details': {
                    'upper_line': fw['upper_line'],
                    'lower_line': fw['lower_line'],
                },
            })
        
        return patterns
    
    def _find_peaks(self, values: np.ndarray) -> List[int]:
        """查找峰值点"""
        if len(values) < 3:
            return []
        
        prominence = self.peak_prominence
        if prominence is None:
            prominence = np.std(values) * 0.3
        
        peaks, _ = find_peaks(values, prominence=prominence)
        return peaks.tolist()
    
    def _find_troughs(self, values: np.ndarray) -> List[int]:
        """查找谷值点"""
        if len(values) < 3:
            return []
        
        prominence = self.trough_prominence
        if prominence is None:
            prominence = np.std(values) * 0.3
        
        inverted = -values
        peaks, _ = find_peaks(inverted, prominence=prominence)
        return peaks.tolist()
    
    def _find_double_tops(self, data: pd.DataFrame, peaks: List[int]) -> List[Dict]:
        """查找双顶模式"""
        double_tops = []
        
        if len(peaks) < 2:
            return double_tops
        
        # 检查最近的峰值对
        for i in range(len(peaks) - 1):
            left_idx = peaks[i]
            right_idx = peaks[i + 1]
            
            # 检查两个峰值是否接近
            left_price = data['High'].iloc[left_idx]
            right_price = data['High'].iloc[right_idx]
            
            price_diff = abs(left_price - right_price) / left_price
            if price_diff <= self.price_tolerance:
                # 找到两个峰值之间的最低点（颈线）
                between_data = data.iloc[left_idx:right_idx + 1]
                neckline = between_data['Low'].min()
                
                # 计算置信度
                confidence = 1.0 - price_diff / self.price_tolerance
                
                double_tops.append({
                    'start_date': data.index[left_idx],
                    'end_date': data.index[right_idx],
                    'left_peak_price': left_price,
                    'right_peak_price': right_price,
                    'neckline': neckline,
                    'confidence': confidence,
                })
        
        return double_tops
    
    def _find_double_bottoms(self, data: pd.DataFrame, troughs: List[int]) -> List[Dict]:
        """查找双底模式"""
        double_bottoms = []
        
        if len(troughs) < 2:
            return double_bottoms
        
        # 检查最近的谷值对
        for i in range(len(troughs) - 1):
            left_idx = troughs[i]
            right_idx = troughs[i + 1]
            
            # 检查两个谷值是否接近
            left_price = data['Low'].iloc[left_idx]
            right_price = data['Low'].iloc[right_idx]
            
            price_diff = abs(left_price - right_price) / left_price
            if price_diff <= self.price_tolerance:
                # 找到两个谷值之间的最高点（颈线）
                between_data = data.iloc[left_idx:right_idx + 1]
                neckline = between_data['High'].max()
                
                # 计算置信度
                confidence = 1.0 - price_diff / self.price_tolerance
                
                double_bottoms.append({
                    'start_date': data.index[left_idx],
                    'end_date': data.index[right_idx],
                    'left_trough_price': left_price,
                    'right_trough_price': right_price,
                    'neckline': neckline,
                    'confidence': confidence,
                })
        
        return double_bottoms
    
    def _find_head_shoulders_top(
        self,
        data: pd.DataFrame,
        peaks: List[int],
        troughs: List[int]
    ) -> List[Dict]:
        """查找头肩顶模式"""
        patterns = []
        
        if len(peaks) < 3 or len(troughs) < 2:
            return patterns
        
        # 查找三个峰值，中间的最高
        for i in range(len(peaks) - 2):
            left_shoulder_idx = peaks[i]
            head_idx = peaks[i + 1]
            right_shoulder_idx = peaks[i + 2]
            
            left_shoulder_price = data['High'].iloc[left_shoulder_idx]
            head_price = data['High'].iloc[head_idx]
            right_shoulder_price = data['High'].iloc[right_shoulder_idx]
            
            # 检查头是否高于两个肩
            if head_price > left_shoulder_price and head_price > right_shoulder_price:
                # 检查两个肩是否接近
                shoulder_diff = abs(left_shoulder_price - right_shoulder_price) / left_shoulder_price
                if shoulder_diff <= self.price_tolerance:
                    # 找到颈线（两个肩之间的最低点）
                    between_data = data.iloc[left_shoulder_idx:right_shoulder_idx + 1]
                    neckline = between_data['Low'].min()
                    
                    confidence = 0.7 * (1.0 - shoulder_diff / self.price_tolerance)
                    
                    patterns.append({
                        'start_date': data.index[left_shoulder_idx],
                        'end_date': data.index[right_shoulder_idx],
                        'left_shoulder': left_shoulder_price,
                        'head': head_price,
                        'right_shoulder': right_shoulder_price,
                        'neckline': neckline,
                        'confidence': confidence,
                    })
        
        return patterns
    
    def _find_head_shoulders_bottom(
        self,
        data: pd.DataFrame,
        peaks: List[int],
        troughs: List[int]
    ) -> List[Dict]:
        """查找头肩底模式"""
        patterns = []
        
        if len(troughs) < 3 or len(peaks) < 2:
            return patterns
        
        # 查找三个谷值，中间的最低
        for i in range(len(troughs) - 2):
            left_shoulder_idx = troughs[i]
            head_idx = troughs[i + 1]
            right_shoulder_idx = troughs[i + 2]
            
            left_shoulder_price = data['Low'].iloc[left_shoulder_idx]
            head_price = data['Low'].iloc[head_idx]
            right_shoulder_price = data['Low'].iloc[right_shoulder_idx]
            
            # 检查头是否低于两个肩
            if head_price < left_shoulder_price and head_price < right_shoulder_price:
                # 检查两个肩是否接近
                shoulder_diff = abs(left_shoulder_price - right_shoulder_price) / left_shoulder_price
                if shoulder_diff <= self.price_tolerance:
                    # 找到颈线（两个肩之间的最高点）
                    between_data = data.iloc[left_shoulder_idx:right_shoulder_idx + 1]
                    neckline = between_data['High'].max()
                    
                    confidence = 0.7 * (1.0 - shoulder_diff / self.price_tolerance)
                    
                    patterns.append({
                        'start_date': data.index[left_shoulder_idx],
                        'end_date': data.index[right_shoulder_idx],
                        'left_shoulder': left_shoulder_price,
                        'head': head_price,
                        'right_shoulder': right_shoulder_price,
                        'neckline': neckline,
                        'confidence': confidence,
                    })
        
        return patterns
    
    def _find_triple_tops(self, data: pd.DataFrame, peaks: List[int]) -> List[Dict]:
        """查找三重顶模式"""
        patterns = []
        
        if len(peaks) < 3:
            return patterns
        
        # 查找三个接近的峰值
        for i in range(len(peaks) - 2):
            p1_idx = peaks[i]
            p2_idx = peaks[i + 1]
            p3_idx = peaks[i + 2]
            
            p1_price = data['High'].iloc[p1_idx]
            p2_price = data['High'].iloc[p2_idx]
            p3_price = data['High'].iloc[p3_idx]
            
            # 检查三个峰值是否都接近
            max_price = max(p1_price, p2_price, p3_price)
            min_price = min(p1_price, p2_price, p3_price)
            price_range = (max_price - min_price) / max_price
            
            if price_range <= self.price_tolerance:
                # 找到颈线
                between_data = data.iloc[p1_idx:p3_idx + 1]
                neckline = between_data['Low'].min()
                
                confidence = 0.8 * (1.0 - price_range / self.price_tolerance)
                
                patterns.append({
                    'start_date': data.index[p1_idx],
                    'end_date': data.index[p3_idx],
                    'peaks': [p1_price, p2_price, p3_price],
                    'neckline': neckline,
                    'confidence': confidence,
                })
        
        return patterns
    
    def _find_triple_bottoms(self, data: pd.DataFrame, troughs: List[int]) -> List[Dict]:
        """查找三重底模式"""
        patterns = []
        
        if len(troughs) < 3:
            return patterns
        
        # 查找三个接近的谷值
        for i in range(len(troughs) - 2):
            t1_idx = troughs[i]
            t2_idx = troughs[i + 1]
            t3_idx = troughs[i + 2]
            
            t1_price = data['Low'].iloc[t1_idx]
            t2_price = data['Low'].iloc[t2_idx]
            t3_price = data['Low'].iloc[t3_idx]
            
            # 检查三个谷值是否都接近
            max_price = max(t1_price, t2_price, t3_price)
            min_price = min(t1_price, t2_price, t3_price)
            price_range = (max_price - min_price) / max_price
            
            if price_range <= self.price_tolerance:
                # 找到颈线
                between_data = data.iloc[t1_idx:t3_idx + 1]
                neckline = between_data['High'].max()
                
                confidence = 0.8 * (1.0 - price_range / self.price_tolerance)
                
                patterns.append({
                    'start_date': data.index[t1_idx],
                    'end_date': data.index[t3_idx],
                    'troughs': [t1_price, t2_price, t3_price],
                    'neckline': neckline,
                    'confidence': confidence,
                })
        
        return patterns
    
    def _find_rising_wedge(self, data: pd.DataFrame) -> List[Dict]:
        """查找上升楔形（看跌反转）"""
        patterns = []
        
        if len(data) < self.min_pattern_bars * 2:
            return patterns
        
        # 使用最近的数据
        recent_data = data.tail(self.min_pattern_bars * 2)
        
        # 计算高点和低点的趋势线
        highs = recent_data['High'].values
        lows = recent_data['Low'].values
        indices = np.arange(len(recent_data))
        
        # 拟合趋势线
        high_slope, high_intercept = np.polyfit(indices, highs, 1)
        low_slope, low_intercept = np.polyfit(indices, lows, 1)
        
        # 上升楔形：两条线都上升，但上方的线斜率更大（收敛）
        if high_slope > 0 and low_slope > 0 and high_slope > low_slope:
            # 检查是否收敛（两条线之间的距离在缩小）
            start_dist = (high_intercept + high_slope * 0) - (low_intercept + low_slope * 0)
            end_dist = (high_intercept + high_slope * len(indices)) - (low_intercept + low_slope * len(indices))
            
            if end_dist < start_dist * 0.7:  # 距离缩小至少30%
                confidence = min(0.7, abs(start_dist - end_dist) / start_dist)
                
                patterns.append({
                    'start_date': recent_data.index[0],
                    'end_date': recent_data.index[-1],
                    'upper_line': {'slope': high_slope, 'intercept': high_intercept},
                    'lower_line': {'slope': low_slope, 'intercept': low_intercept},
                    'confidence': confidence,
                })
        
        return patterns
    
    def _find_falling_wedge(self, data: pd.DataFrame) -> List[Dict]:
        """查找下降楔形（看涨反转）"""
        patterns = []
        
        if len(data) < self.min_pattern_bars * 2:
            return patterns
        
        # 使用最近的数据
        recent_data = data.tail(self.min_pattern_bars * 2)
        
        # 计算高点和低点的趋势线
        highs = recent_data['High'].values
        lows = recent_data['Low'].values
        indices = np.arange(len(recent_data))
        
        # 拟合趋势线
        high_slope, high_intercept = np.polyfit(indices, highs, 1)
        low_slope, low_intercept = np.polyfit(indices, lows, 1)
        
        # 下降楔形：两条线都下降，但上方的线斜率更小（收敛）
        if high_slope < 0 and low_slope < 0 and high_slope > low_slope:
            # 检查是否收敛
            start_dist = (high_intercept + high_slope * 0) - (low_intercept + low_slope * 0)
            end_dist = (high_intercept + high_slope * len(indices)) - (low_intercept + low_slope * len(indices))
            
            if end_dist < start_dist * 0.7:  # 距离缩小至少30%
                confidence = min(0.7, abs(start_dist - end_dist) / start_dist)
                
                patterns.append({
                    'start_date': recent_data.index[0],
                    'end_date': recent_data.index[-1],
                    'upper_line': {'slope': high_slope, 'intercept': high_intercept},
                    'lower_line': {'slope': low_slope, 'intercept': low_intercept},
                    'confidence': confidence,
                })
        
        return patterns
    
    def detect_reversal_bars(self, data: pd.DataFrame) -> List[Dict]:
        """检测价格行为反转K线模式"""
        patterns = []
        
        if len(data) < 2:
            return patterns
        
        for i in range(1, len(data)):
            prev = data.iloc[i - 1]
            curr = data.iloc[i]
            
            # Reversal Bar: 当前K线反转前一根K线的方向
            if prev['Close'] > prev['Open']:  # 前一根是阳线
                if curr['Close'] < curr['Open'] and curr['Close'] < prev['Low']:
                    patterns.append({
                        'pattern': 'reversal_bar_bearish',
                        'type': 'reversal',
                        'direction': 'bearish',
                        'confidence': 0.6,
                        'start_date': data.index[i],
                        'end_date': data.index[i],
                        'details': {
                            'prev_close': prev['Close'],
                            'curr_close': curr['Close'],
                        },
                    })
            elif prev['Close'] < prev['Open']:  # 前一根是阴线
                if curr['Close'] > curr['Open'] and curr['Close'] > prev['High']:
                    patterns.append({
                        'pattern': 'reversal_bar_bullish',
                        'type': 'reversal',
                        'direction': 'bullish',
                        'confidence': 0.6,
                        'start_date': data.index[i],
                        'end_date': data.index[i],
                        'details': {
                            'prev_close': prev['Close'],
                            'curr_close': curr['Close'],
                        },
                    })
            
            # Key Reversal Bar: 反转K线创出新高/新低后反转
            if i >= 2:
                lookback = data.iloc[max(0, i - 10):i]
                if len(lookback) > 0:
                    recent_high = lookback['High'].max()
                    recent_low = lookback['Low'].min()
                    
                    # 看跌关键反转：创出新高后反转
                    if curr['High'] > recent_high and curr['Close'] < prev['Close']:
                        patterns.append({
                            'pattern': 'key_reversal_bar_bearish',
                            'type': 'reversal',
                            'direction': 'bearish',
                            'confidence': 0.7,
                            'start_date': data.index[i],
                            'end_date': data.index[i],
                            'details': {
                                'new_high': curr['High'],
                                'reversal_close': curr['Close'],
                            },
                        })
                    
                    # 看涨关键反转：创出新低后反转
                    if curr['Low'] < recent_low and curr['Close'] > prev['Close']:
                        patterns.append({
                            'pattern': 'key_reversal_bar_bullish',
                            'type': 'reversal',
                            'direction': 'bullish',
                            'confidence': 0.7,
                            'start_date': data.index[i],
                            'end_date': data.index[i],
                            'details': {
                                'new_low': curr['Low'],
                                'reversal_close': curr['Close'],
                            },
                        })
            
            # Exhaustion Bar: 大幅波动后的小实体K线
            prev_range = prev['High'] - prev['Low']
            curr_range = curr['High'] - curr['Low']
            curr_body = abs(curr['Close'] - curr['Open'])
            
            if prev_range > 0 and curr_range > 0:
                if (prev_range / curr_range > 2.0 and  # 前一根范围大
                    curr_body / curr_range < 0.3):  # 当前实体小
                    
                    direction = 'bearish' if prev['Close'] > prev['Open'] else 'bullish'
                    patterns.append({
                        'pattern': 'exhaustion_bar',
                        'type': 'reversal',
                        'direction': direction,
                        'confidence': 0.6,
                        'start_date': data.index[i],
                        'end_date': data.index[i],
                        'details': {
                            'prev_range': prev_range,
                            'curr_range': curr_range,
                            'body_ratio': curr_body / curr_range,
                        },
                    })
            
            # Pinocchio Bar: 长影线但收盘价回到开盘价附近
            total_range = curr['High'] - curr['Low']
            upper_shadow = curr['High'] - max(curr['Open'], curr['Close'])
            lower_shadow = min(curr['Open'], curr['Close']) - curr['Low']
            body = abs(curr['Close'] - curr['Open'])
            
            if total_range > 0:
                if (upper_shadow / total_range > 0.6 and body / total_range < 0.2):
                    patterns.append({
                        'pattern': 'pinocchio_bar_bearish',
                        'type': 'reversal',
                        'direction': 'bearish',
                        'confidence': 0.65,
                        'start_date': data.index[i],
                        'end_date': data.index[i],
                        'details': {
                            'upper_shadow_ratio': upper_shadow / total_range,
                            'body_ratio': body / total_range,
                        },
                    })
                
                if (lower_shadow / total_range > 0.6 and body / total_range < 0.2):
                    patterns.append({
                        'pattern': 'pinocchio_bar_bullish',
                        'type': 'reversal',
                        'direction': 'bullish',
                        'confidence': 0.65,
                        'start_date': data.index[i],
                        'end_date': data.index[i],
                        'details': {
                            'lower_shadow_ratio': lower_shadow / total_range,
                            'body_ratio': body / total_range,
                        },
                    })
        
        return patterns
    
    def detect_rounding_top_bottom(self, data: pd.DataFrame) -> List[Dict]:
        """检测圆顶/圆底"""
        patterns = []
        
        if len(data) < self.min_pattern_bars * 2:
            return patterns
        
        # 使用最近的数据
        recent_data = data.tail(self.min_pattern_bars * 2)
        closes = recent_data['Close'].values
        indices = np.arange(len(recent_data))
        
        # 拟合二次曲线来检测圆弧形态
        try:
            # 圆顶：拟合向下的抛物线
            coeffs_top = np.polyfit(indices, closes, 2)
            if coeffs_top[0] < 0:  # 二次项系数为负（向下开口）
                # 检查是否形成圆顶
                peak_idx = -coeffs_top[1] / (2 * coeffs_top[0])
                if 0 < peak_idx < len(recent_data):
                    # 检查左右两侧是否对称下降
                    left_slope = (closes[int(peak_idx)] - closes[0]) / peak_idx if peak_idx > 0 else 0
                    right_slope = (closes[-1] - closes[int(peak_idx)]) / (len(recent_data) - peak_idx) if peak_idx < len(recent_data) - 1 else 0
                    
                    if abs(left_slope + right_slope) < abs(left_slope) * 0.3:  # 大致对称
                        patterns.append({
                            'pattern': 'rounding_top',
                            'type': 'reversal',
                            'direction': 'bearish',
                            'confidence': 0.65,
                            'start_date': recent_data.index[0],
                            'end_date': recent_data.index[-1],
                            'details': {
                                'peak_price': closes[int(peak_idx)],
                                'peak_date': recent_data.index[int(peak_idx)],
                            },
                        })
        except:
            pass
        
        try:
            # 圆底：拟合向上的抛物线
            coeffs_bottom = np.polyfit(indices, closes, 2)
            if coeffs_bottom[0] > 0:  # 二次项系数为正（向上开口）
                # 检查是否形成圆底
                trough_idx = -coeffs_bottom[1] / (2 * coeffs_bottom[0])
                if 0 < trough_idx < len(recent_data):
                    # 检查左右两侧是否对称上升
                    left_slope = (closes[int(trough_idx)] - closes[0]) / trough_idx if trough_idx > 0 else 0
                    right_slope = (closes[-1] - closes[int(trough_idx)]) / (len(recent_data) - trough_idx) if trough_idx < len(recent_data) - 1 else 0
                    
                    if abs(left_slope + right_slope) < abs(left_slope) * 0.3:  # 大致对称
                        patterns.append({
                            'pattern': 'rounding_bottom',
                            'type': 'reversal',
                            'direction': 'bullish',
                            'confidence': 0.65,
                            'start_date': recent_data.index[0],
                            'end_date': recent_data.index[-1],
                            'details': {
                                'trough_price': closes[int(trough_idx)],
                                'trough_date': recent_data.index[int(trough_idx)],
                            },
                        })
        except:
            pass
        
        return patterns
    
    def detect_island_reversal(self, data: pd.DataFrame) -> List[Dict]:
        """检测岛形反转"""
        patterns = []
        
        if len(data) < 3:
            return patterns
        
        for i in range(1, len(data) - 1):
            prev = data.iloc[i - 1]
            curr = data.iloc[i]
            next_bar = data.iloc[i + 1]
            
            # 检查是否有跳空
            gap_down = prev['Low'] - curr['High']  # 向下跳空
            gap_up = curr['Low'] - next_bar['High']  # 向上跳空（相对于下一根）
            
            # 看跌岛形反转：向上跳空后，向下跳空
            if gap_down > 0 and gap_up > 0:
                # 检查中间K线是否形成"岛"
                if (curr['High'] < prev['Low'] and curr['Low'] > next_bar['High']):
                    patterns.append({
                        'pattern': 'island_reversal_bearish',
                        'type': 'reversal',
                        'direction': 'bearish',
                        'confidence': 0.7,
                        'start_date': data.index[i - 1],
                        'end_date': data.index[i + 1],
                        'details': {
                            'gap_up': gap_down,
                            'gap_down': gap_up,
                            'island_high': curr['High'],
                            'island_low': curr['Low'],
                        },
                    })
            
            # 看涨岛形反转：向下跳空后，向上跳空
            gap_up_prev = curr['High'] - prev['Low']  # 向上跳空（相对于前一根）
            gap_down_next = next_bar['Low'] - curr['High']  # 向下跳空（相对于下一根）
            
            if gap_up_prev > 0 and gap_down_next > 0:
                # 检查中间K线是否形成"岛"
                if (curr['Low'] > prev['High'] and curr['High'] < next_bar['Low']):
                    patterns.append({
                        'pattern': 'island_reversal_bullish',
                        'type': 'reversal',
                        'direction': 'bullish',
                        'confidence': 0.7,
                        'start_date': data.index[i - 1],
                        'end_date': data.index[i + 1],
                        'details': {
                            'gap_down': gap_up_prev,
                            'gap_up': gap_down_next,
                            'island_high': curr['High'],
                            'island_low': curr['Low'],
                        },
                    })
        
        return patterns

