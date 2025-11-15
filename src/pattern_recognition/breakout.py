"""
突破检测模块
检测价格突破支撑/阻力位、趋势线、形态边界等
"""

from typing import Dict, List, Optional
import pandas as pd
import numpy as np


class BreakoutDetector:
    """突破检测器"""
    
    def __init__(
        self,
        breakout_threshold: float = 0.01,
        volume_multiplier: float = 1.5,
        confirmation_bars: int = 2,
    ):
        """
        初始化突破检测器
        
        Args:
            breakout_threshold: 突破阈值（百分比），价格需要超过这个百分比才算突破
            volume_multiplier: 成交量倍数，突破时成交量应该是平均成交量的倍数
            confirmation_bars: 确认K线数量，需要连续N根K线确认突破
        """
        self.breakout_threshold = breakout_threshold
        self.volume_multiplier = volume_multiplier
        self.confirmation_bars = confirmation_bars
    
    def detect_all(
        self,
        data: pd.DataFrame,
        support_levels: Optional[List[Dict]] = None,
        resistance_levels: Optional[List[Dict]] = None,
        trend_lines: Optional[List[Dict]] = None
    ) -> List[Dict]:
        """
        检测所有类型的突破
        
        Args:
            data: K线数据
            support_levels: 支撑位列表
            resistance_levels: 阻力位列表
            trend_lines: 趋势线列表
        
        Returns:
            突破列表，每个元素包含:
            {
                'type': 'resistance_breakout' | 'support_breakout' | 'trendline_breakout' | 'pattern_breakout',
                'direction': 'bullish' | 'bearish',
                'confidence': float,  # 0-1
                'date': datetime,
                'price': float,
                'level': float,  # 被突破的价位
                'volume_confirmed': bool,
                'details': {...},
            }
        """
        if data.empty:
            return []
        
        breakouts = []
        
        # 检测支撑位突破
        if support_levels:
            breakouts.extend(self.detect_support_breakouts(data, support_levels))
        
        # 检测阻力位突破
        if resistance_levels:
            breakouts.extend(self.detect_resistance_breakouts(data, resistance_levels))
        
        # 检测趋势线突破
        if trend_lines:
            breakouts.extend(self.detect_trendline_breakouts(data, trend_lines))
        
        return breakouts
    
    def detect_support_breakouts(
        self,
        data: pd.DataFrame,
        support_levels: List[Dict]
    ) -> List[Dict]:
        """检测支撑位突破（看跌）"""
        breakouts = []
        
        if len(data) < self.confirmation_bars:
            return breakouts
        
        # 计算平均成交量
        avg_volume = data['Volume'].tail(20).mean()
        
        # 检查最近的K线
        recent_data = data.tail(self.confirmation_bars + 5)
        
        for support in support_levels:
            support_price = support['price']
            
            # 检查是否突破支撑位
            for i in range(len(recent_data) - self.confirmation_bars + 1):
                window = recent_data.iloc[i:i + self.confirmation_bars]
                
                # 检查是否连续跌破支撑位
                below_count = 0
                for _, row in window.iterrows():
                    if row['Close'] < support_price * (1 - self.breakout_threshold):
                        below_count += 1
                
                if below_count >= self.confirmation_bars:
                    # 确认突破
                    breakout_date = window.index[-1]
                    breakout_price = window['Close'].iloc[-1]
                    
                    # 检查成交量
                    volume_confirmed = False
                    if 'Volume' in window.columns:
                        breakout_volume = window['Volume'].iloc[-1]
                        volume_confirmed = breakout_volume >= avg_volume * self.volume_multiplier
                    
                    # 计算置信度
                    confidence = 0.5
                    if volume_confirmed:
                        confidence += 0.3
                    if below_count == self.confirmation_bars:
                        confidence += 0.2
                    
                    breakouts.append({
                        'type': 'support_breakout',
                        'direction': 'bearish',
                        'confidence': min(1.0, confidence),
                        'date': breakout_date,
                        'price': breakout_price,
                        'level': support_price,
                        'volume_confirmed': volume_confirmed,
                        'details': {
                            'support_strength': support.get('strength', 0.5),
                            'touches': support.get('touches', 0),
                        },
                    })
                    break  # 只记录第一次突破
        
        return breakouts
    
    def detect_resistance_breakouts(
        self,
        data: pd.DataFrame,
        resistance_levels: List[Dict]
    ) -> List[Dict]:
        """检测阻力位突破（看涨）"""
        breakouts = []
        
        if len(data) < self.confirmation_bars:
            return breakouts
        
        # 计算平均成交量
        avg_volume = data['Volume'].tail(20).mean()
        
        # 检查最近的K线
        recent_data = data.tail(self.confirmation_bars + 5)
        
        for resistance in resistance_levels:
            resistance_price = resistance['price']
            
            # 检查是否突破阻力位
            for i in range(len(recent_data) - self.confirmation_bars + 1):
                window = recent_data.iloc[i:i + self.confirmation_bars]
                
                # 检查是否连续突破阻力位
                above_count = 0
                for _, row in window.iterrows():
                    if row['Close'] > resistance_price * (1 + self.breakout_threshold):
                        above_count += 1
                
                if above_count >= self.confirmation_bars:
                    # 确认突破
                    breakout_date = window.index[-1]
                    breakout_price = window['Close'].iloc[-1]
                    
                    # 检查成交量
                    volume_confirmed = False
                    if 'Volume' in window.columns:
                        breakout_volume = window['Volume'].iloc[-1]
                        volume_confirmed = breakout_volume >= avg_volume * self.volume_multiplier
                    
                    # 计算置信度
                    confidence = 0.5
                    if volume_confirmed:
                        confidence += 0.3
                    if above_count == self.confirmation_bars:
                        confidence += 0.2
                    
                    breakouts.append({
                        'type': 'resistance_breakout',
                        'direction': 'bullish',
                        'confidence': min(1.0, confidence),
                        'date': breakout_date,
                        'price': breakout_price,
                        'level': resistance_price,
                        'volume_confirmed': volume_confirmed,
                        'details': {
                            'resistance_strength': resistance.get('strength', 0.5),
                            'touches': resistance.get('touches', 0),
                        },
                    })
                    break  # 只记录第一次突破
        
        return breakouts
    
    def detect_trendline_breakouts(
        self,
        data: pd.DataFrame,
        trend_lines: List[Dict]
    ) -> List[Dict]:
        """检测趋势线突破"""
        breakouts = []
        
        if len(data) < self.confirmation_bars:
            return breakouts
        
        # 计算平均成交量
        avg_volume = data['Volume'].tail(20).mean()
        
        # 检查最近的K线
        recent_data = data.tail(self.confirmation_bars + 5)
        recent_indices = np.arange(len(recent_data))
        
        for trend_line in trend_lines:
            line_type = trend_line.get('type', 'support')
            start_idx = trend_line.get('start_idx', 0)
            end_idx = trend_line.get('end_idx', len(data) - 1)
            start_price = trend_line.get('start_price', 0)
            end_price = trend_line.get('end_price', 0)
            slope = trend_line.get('slope', 0)
            
            # 计算趋势线在当前数据中的位置
            # 需要将趋势线的索引映射到recent_data的索引
            data_start_idx = len(data) - len(recent_data)
            
            # 检查是否突破趋势线
            for i in range(len(recent_data) - self.confirmation_bars + 1):
                window = recent_data.iloc[i:i + self.confirmation_bars]
                window_indices = np.arange(i, i + len(window))
                
                # 计算趋势线在窗口中的价格
                trendline_prices = []
                for idx in window_indices:
                    # 将窗口索引转换为原始数据索引
                    original_idx = data_start_idx + idx
                    # 计算趋势线在该位置的价格
                    if slope != 0:
                        price = start_price + slope * (original_idx - start_idx)
                    else:
                        price = start_price
                    trendline_prices.append(price)
                
                # 检查是否突破
                if line_type == 'support':
                    # 支撑线突破：价格跌破趋势线
                    below_count = 0
                    for j, (_, row) in enumerate(window.iterrows()):
                        if row['Close'] < trendline_prices[j] * (1 - self.breakout_threshold):
                            below_count += 1
                    
                    if below_count >= self.confirmation_bars:
                        breakout_date = window.index[-1]
                        breakout_price = window['Close'].iloc[-1]
                        trendline_price = trendline_prices[-1]
                        
                        volume_confirmed = False
                        if 'Volume' in window.columns:
                            breakout_volume = window['Volume'].iloc[-1]
                            volume_confirmed = breakout_volume >= avg_volume * self.volume_multiplier
                        
                        confidence = 0.5
                        if volume_confirmed:
                            confidence += 0.3
                        if below_count == self.confirmation_bars:
                            confidence += 0.2
                        
                        breakouts.append({
                            'type': 'trendline_breakout',
                            'direction': 'bearish',
                            'confidence': min(1.0, confidence),
                            'date': breakout_date,
                            'price': breakout_price,
                            'level': trendline_price,
                            'volume_confirmed': volume_confirmed,
                            'details': {
                                'trendline_type': line_type,
                                'slope': slope,
                            },
                        })
                        break
                
                elif line_type == 'resistance':
                    # 阻力线突破：价格突破趋势线
                    above_count = 0
                    for j, (_, row) in enumerate(window.iterrows()):
                        if row['Close'] > trendline_prices[j] * (1 + self.breakout_threshold):
                            above_count += 1
                    
                    if above_count >= self.confirmation_bars:
                        breakout_date = window.index[-1]
                        breakout_price = window['Close'].iloc[-1]
                        trendline_price = trendline_prices[-1]
                        
                        volume_confirmed = False
                        if 'Volume' in window.columns:
                            breakout_volume = window['Volume'].iloc[-1]
                            volume_confirmed = breakout_volume >= avg_volume * self.volume_multiplier
                        
                        confidence = 0.5
                        if volume_confirmed:
                            confidence += 0.3
                        if above_count == self.confirmation_bars:
                            confidence += 0.2
                        
                        breakouts.append({
                            'type': 'trendline_breakout',
                            'direction': 'bullish',
                            'confidence': min(1.0, confidence),
                            'date': breakout_date,
                            'price': breakout_price,
                            'level': trendline_price,
                            'volume_confirmed': volume_confirmed,
                            'details': {
                                'trendline_type': line_type,
                                'slope': slope,
                            },
                        })
                        break
        
        return breakouts
    
    def detect_pattern_breakout(
        self,
        data: pd.DataFrame,
        pattern: Dict
    ) -> Optional[Dict]:
        """
        检测形态突破
        
        Args:
            data: K线数据
            pattern: 形态信息（来自反转或持续模式检测）
        
        Returns:
            突破信息，如果未突破则返回None
        """
        if len(data) < self.confirmation_bars:
            return None
        
        pattern_type = pattern.get('pattern', '')
        pattern_end = pattern.get('end_date')
        
        # 找到形态结束后的数据
        if pattern_end not in data.index:
            return None
        
        pattern_end_idx = data.index.get_loc(pattern_end)
        if pattern_end_idx >= len(data) - self.confirmation_bars:
            return None
        
        post_pattern_data = data.iloc[pattern_end_idx + 1:pattern_end_idx + self.confirmation_bars + 1]
        
        # 根据形态类型判断突破方向
        direction = pattern.get('direction', 'neutral')
        details = pattern.get('details', {})
        
        # 计算平均成交量
        avg_volume = data['Volume'].tail(20).mean()
        
        if pattern_type in ['double_top', 'head_shoulders_top', 'triple_top', 'rising_wedge']:
            # 看跌形态，检查是否跌破颈线
            neckline = details.get('neckline', 0)
            if neckline > 0:
                below_count = 0
                for _, row in post_pattern_data.iterrows():
                    if row['Close'] < neckline * (1 - self.breakout_threshold):
                        below_count += 1
                
                if below_count >= self.confirmation_bars:
                    breakout_date = post_pattern_data.index[-1]
                    breakout_price = post_pattern_data['Close'].iloc[-1]
                    
                    volume_confirmed = False
                    if 'Volume' in post_pattern_data.columns:
                        breakout_volume = post_pattern_data['Volume'].iloc[-1]
                        volume_confirmed = breakout_volume >= avg_volume * self.volume_multiplier
                    
                    confidence = 0.6
                    if volume_confirmed:
                        confidence += 0.3
                    
                    return {
                        'type': 'pattern_breakout',
                        'direction': 'bearish',
                        'confidence': min(1.0, confidence),
                        'date': breakout_date,
                        'price': breakout_price,
                        'level': neckline,
                        'volume_confirmed': volume_confirmed,
                        'details': {
                            'pattern_type': pattern_type,
                        },
                    }
        
        elif pattern_type in ['double_bottom', 'head_shoulders_bottom', 'triple_bottom', 'falling_wedge']:
            # 看涨形态，检查是否突破颈线
            neckline = details.get('neckline', 0)
            if neckline > 0:
                above_count = 0
                for _, row in post_pattern_data.iterrows():
                    if row['Close'] > neckline * (1 + self.breakout_threshold):
                        above_count += 1
                
                if above_count >= self.confirmation_bars:
                    breakout_date = post_pattern_data.index[-1]
                    breakout_price = post_pattern_data['Close'].iloc[-1]
                    
                    volume_confirmed = False
                    if 'Volume' in post_pattern_data.columns:
                        breakout_volume = post_pattern_data['Volume'].iloc[-1]
                        volume_confirmed = breakout_volume >= avg_volume * self.volume_multiplier
                    
                    confidence = 0.6
                    if volume_confirmed:
                        confidence += 0.3
                    
                    return {
                        'type': 'pattern_breakout',
                        'direction': 'bullish',
                        'confidence': min(1.0, confidence),
                        'date': breakout_date,
                        'price': breakout_price,
                        'level': neckline,
                        'volume_confirmed': volume_confirmed,
                        'details': {
                            'pattern_type': pattern_type,
                        },
                    }
        
        elif pattern_type in ['ascending_triangle', 'bullish_flag']:
            # 看涨持续形态，检查是否向上突破
            if 'resistance' in details:
                resistance = details['resistance']
            elif 'flag' in details and 'upper_line' in details['flag']:
                # 计算旗形上边界在当前的价格
                upper_line = details['flag']['upper_line']
                # 简化处理：使用最近的高点
                resistance = data['High'].tail(10).max()
            else:
                return None
            
            above_count = 0
            for _, row in post_pattern_data.iterrows():
                if row['Close'] > resistance * (1 + self.breakout_threshold):
                    above_count += 1
            
            if above_count >= self.confirmation_bars:
                breakout_date = post_pattern_data.index[-1]
                breakout_price = post_pattern_data['Close'].iloc[-1]
                
                volume_confirmed = False
                if 'Volume' in post_pattern_data.columns:
                    breakout_volume = post_pattern_data['Volume'].iloc[-1]
                    volume_confirmed = breakout_volume >= avg_volume * self.volume_multiplier
                
                confidence = 0.6
                if volume_confirmed:
                    confidence += 0.3
                
                return {
                    'type': 'pattern_breakout',
                    'direction': 'bullish',
                    'confidence': min(1.0, confidence),
                    'date': breakout_date,
                    'price': breakout_price,
                    'level': resistance,
                    'volume_confirmed': volume_confirmed,
                    'details': {
                        'pattern_type': pattern_type,
                    },
                }
        
        elif pattern_type in ['descending_triangle', 'bearish_flag']:
            # 看跌持续形态，检查是否向下突破
            if 'support' in details:
                support = details['support']
            elif 'flag' in details and 'lower_line' in details['flag']:
                # 计算旗形下边界在当前的价格
                lower_line = details['flag']['lower_line']
                # 简化处理：使用最近的低点
                support = data['Low'].tail(10).min()
            else:
                return None
            
            below_count = 0
            for _, row in post_pattern_data.iterrows():
                if row['Close'] < support * (1 - self.breakout_threshold):
                    below_count += 1
            
            if below_count >= self.confirmation_bars:
                breakout_date = post_pattern_data.index[-1]
                breakout_price = post_pattern_data['Close'].iloc[-1]
                
                volume_confirmed = False
                if 'Volume' in post_pattern_data.columns:
                    breakout_volume = post_pattern_data['Volume'].iloc[-1]
                    volume_confirmed = breakout_volume >= avg_volume * self.volume_multiplier
                
                confidence = 0.6
                if volume_confirmed:
                    confidence += 0.3
                
                return {
                    'type': 'pattern_breakout',
                    'direction': 'bearish',
                    'confidence': min(1.0, confidence),
                    'date': breakout_date,
                    'price': breakout_price,
                    'level': support,
                    'volume_confirmed': volume_confirmed,
                    'details': {
                        'pattern_type': pattern_type,
                    },
                }
        
        return None

