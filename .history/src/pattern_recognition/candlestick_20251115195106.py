"""
K线形态识别模块
识别各种单根和多根K线形态
"""

from typing import Dict, List, Optional, Tuple
import pandas as pd
import numpy as np


class CandlestickPatternDetector:
    """K线形态检测器"""
    
    def __init__(
        self,
        body_ratio: float = 0.3,
        shadow_ratio: float = 0.5,
        doji_threshold: float = 0.1,
    ):
        """
        初始化K线形态检测器
        
        Args:
            body_ratio: 实体比例阈值（用于判断实体大小）
            shadow_ratio: 影线比例阈值（用于判断影线长度）
            doji_threshold: Doji形态的实体比例阈值（实体/总范围）
        """
        self.body_ratio = body_ratio
        self.shadow_ratio = shadow_ratio
        self.doji_threshold = doji_threshold
    
    def detect_all(self, data: pd.DataFrame) -> List[Dict]:
        """
        检测所有K线形态
        
        Args:
            data: K线数据，必须包含 'Open', 'High', 'Low', 'Close' 列
        
        Returns:
            K线形态列表
        """
        if len(data) < 1:
            return []
        
        patterns = []
        
        # 单根K线形态
        patterns.extend(self.detect_single_candlestick(data))
        
        # 双根K线形态
        if len(data) >= 2:
            patterns.extend(self.detect_two_candlestick(data))
        
        # 三根K线形态
        if len(data) >= 3:
            patterns.extend(self.detect_three_candlestick(data))
        
        # 特殊形态
        patterns.extend(self.detect_special_patterns(data))
        
        return patterns
    
    def detect_single_candlestick(self, data: pd.DataFrame) -> List[Dict]:
        """检测单根K线形态"""
        patterns = []
        
        for i in range(len(data)):
            row = data.iloc[i]
            pattern = self._analyze_single_candle(row, data.index[i])
            if pattern:
                patterns.append(pattern)
        
        return patterns
    
    def detect_two_candlestick(self, data: pd.DataFrame) -> List[Dict]:
        """检测双根K线形态"""
        patterns = []
        
        for i in range(len(data) - 1):
            first = data.iloc[i]
            second = data.iloc[i + 1]
            
            # Engulfing
            engulfing = self._detect_engulfing(first, second, data.index[i])
            if engulfing:
                patterns.append(engulfing)
            
            # Harami
            harami = self._detect_harami(first, second, data.index[i])
            if harami:
                patterns.append(harami)
            
            # Piercing Line / Dark Cloud Cover
            piercing = self._detect_piercing_dark_cloud(first, second, data.index[i])
            if piercing:
                patterns.append(piercing)
            
            # Inside Bar / Outside Bar
            inside_outside = self._detect_inside_outside_bar(first, second, data.index[i])
            if inside_outside:
                patterns.append(inside_outside)
        
        return patterns
    
    def detect_three_candlestick(self, data: pd.DataFrame) -> List[Dict]:
        """检测三根K线形态"""
        patterns = []
        
        for i in range(len(data) - 2):
            first = data.iloc[i]
            second = data.iloc[i + 1]
            third = data.iloc[i + 2]
            
            # Morning Star / Evening Star
            star = self._detect_morning_evening_star(first, second, third, data.index[i])
            if star:
                patterns.append(star)
            
            # Three White Soldiers / Three Black Crows
            soldiers = self._detect_three_soldiers_crows(first, second, third, data.index[i])
            if soldiers:
                patterns.append(soldiers)
            
            # Three Bar Reversal
            reversal = self._detect_three_bar_reversal(first, second, third, data.index[i])
            if reversal:
                patterns.append(reversal)
        
        return patterns
    
    def detect_special_patterns(self, data: pd.DataFrame) -> List[Dict]:
        """检测特殊形态"""
        patterns = []
        
        # NR7 (Narrowest Range of 7 bars)
        if len(data) >= 7:
            patterns.extend(self._detect_nr7(data))
        
        # Hikkake
        if len(data) >= 4:
            patterns.extend(self._detect_hikkake(data))
        
        # Two-Bar Reversal
        if len(data) >= 2:
            patterns.extend(self._detect_two_bar_reversal(data))
        
        return patterns
    
    def _analyze_single_candle(self, row: pd.Series, date: pd.Timestamp) -> Optional[Dict]:
        """分析单根K线"""
        open_price = row['Open']
        high_price = row['High']
        low_price = row['Low']
        close_price = row['Close']
        
        body = abs(close_price - open_price)
        total_range = high_price - low_price
        upper_shadow = high_price - max(open_price, close_price)
        lower_shadow = min(open_price, close_price) - low_price
        
        is_bullish = close_price > open_price
        
        # Doji
        if total_range > 0 and body / total_range <= self.doji_threshold:
            return {
                'pattern': 'doji',
                'type': 'reversal',
                'direction': 'neutral',
                'confidence': 0.5,
                'date': date,
                'details': {
                    'body_ratio': body / total_range if total_range > 0 else 0,
                },
            }
        
        # Marubozu (实体很大，几乎没有影线)
        if total_range > 0 and body / total_range >= 0.9:
            direction = 'bullish' if is_bullish else 'bearish'
            return {
                'pattern': 'marubozu',
                'type': 'continuation',
                'direction': direction,
                'confidence': 0.6,
                'date': date,
                'details': {
                    'body_ratio': body / total_range,
                },
            }
        
        # Hammer / Hanging Man (下影线很长，实体在上方)
        if total_range > 0:
            lower_shadow_ratio = lower_shadow / total_range
            upper_shadow_ratio = upper_shadow / total_range
            body_ratio = body / total_range
            
            if lower_shadow_ratio >= 0.6 and upper_shadow_ratio <= 0.1 and body_ratio <= 0.3:
                # 需要结合趋势判断是Hammer还是Hanging Man
                pattern_name = 'hanging_man' if is_bullish else 'hammer'
                direction = 'bullish' if not is_bullish else 'bearish'
                return {
                    'pattern': pattern_name,
                    'type': 'reversal',
                    'direction': direction,
                    'confidence': 0.6,
                    'date': date,
                    'details': {
                        'lower_shadow_ratio': lower_shadow_ratio,
                        'body_ratio': body_ratio,
                    },
                }
        
        # Inverted Hammer / Shooting Star (上影线很长，实体在下方)
        if total_range > 0:
            lower_shadow_ratio = lower_shadow / total_range
            upper_shadow_ratio = upper_shadow / total_range
            body_ratio = body / total_range
            
            if upper_shadow_ratio >= 0.6 and lower_shadow_ratio <= 0.1 and body_ratio <= 0.3:
                pattern_name = 'shooting_star' if is_bullish else 'inverted_hammer'
                direction = 'bearish' if is_bullish else 'bullish'
                return {
                    'pattern': pattern_name,
                    'type': 'reversal',
                    'direction': direction,
                    'confidence': 0.6,
                    'date': date,
                    'details': {
                        'upper_shadow_ratio': upper_shadow_ratio,
                        'body_ratio': body_ratio,
                    },
                }
        
        return None
    
    def _detect_engulfing(
        self,
        first: pd.Series,
        second: pd.Series,
        date: pd.Timestamp
    ) -> Optional[Dict]:
        """检测吞没形态"""
        first_open = first['Open']
        first_close = first['Close']
        second_open = second['Open']
        second_close = second['Close']
        
        first_body = abs(first_close - first_open)
        second_body = abs(second_close - second_open)
        
        # 看涨吞没：第一根是阴线，第二根是阳线，且第二根实体完全包含第一根
        if (first_close < first_open and  # 第一根阴线
            second_close > second_open and  # 第二根阳线
            second_open < first_close and  # 第二根开盘价低于第一根收盘价
            second_close > first_open):  # 第二根收盘价高于第一根开盘价
            
            if second_body > first_body * 1.2:  # 第二根实体明显更大
                return {
                    'pattern': 'bullish_engulfing',
                    'type': 'reversal',
                    'direction': 'bullish',
                    'confidence': 0.7,
                    'date': date,
                    'details': {
                        'first_body': first_body,
                        'second_body': second_body,
                    },
                }
        
        # 看跌吞没：第一根是阳线，第二根是阴线，且第二根实体完全包含第一根
        if (first_close > first_open and  # 第一根阳线
            second_close < second_open and  # 第二根阴线
            second_open > first_close and  # 第二根开盘价高于第一根收盘价
            second_close < first_open):  # 第二根收盘价低于第一根开盘价
            
            if second_body > first_body * 1.2:  # 第二根实体明显更大
                return {
                    'pattern': 'bearish_engulfing',
                    'type': 'reversal',
                    'direction': 'bearish',
                    'confidence': 0.7,
                    'date': date,
                    'details': {
                        'first_body': first_body,
                        'second_body': second_body,
                    },
                }
        
        return None
    
    def _detect_harami(
        self,
        first: pd.Series,
        second: pd.Series,
        date: pd.Timestamp
    ) -> Optional[Dict]:
        """检测孕线形态"""
        first_high = first['High']
        first_low = first['Low']
        second_high = second['High']
        second_low = second['Low']
        
        # 第二根K线完全包含在第一根K线内
        if (second_high < first_high and
            second_low > first_low):
            
            first_body = abs(first['Close'] - first['Open'])
            second_body = abs(second['Close'] - second['Open'])
            
            # 判断方向
            if first['Close'] < first['Open']:  # 第一根是阴线
                if second['Close'] > second['Open']:  # 第二根是阳线
                    return {
                        'pattern': 'bullish_harami',
                        'type': 'reversal',
                        'direction': 'bullish',
                        'confidence': 0.6,
                        'date': date,
                        'details': {
                            'first_body': first_body,
                            'second_body': second_body,
                        },
                    }
            else:  # 第一根是阳线
                if second['Close'] < second['Open']:  # 第二根是阴线
                    return {
                        'pattern': 'bearish_harami',
                        'type': 'reversal',
                        'direction': 'bearish',
                        'confidence': 0.6,
                        'date': date,
                        'details': {
                            'first_body': first_body,
                            'second_body': second_body,
                        },
                    }
        
        return None
    
    def _detect_piercing_dark_cloud(
        self,
        first: pd.Series,
        second: pd.Series,
        date: pd.Timestamp
    ) -> Optional[Dict]:
        """检测刺透形态/乌云盖顶"""
        first_open = first['Open']
        first_close = first['Close']
        second_open = second['Open']
        second_close = second['Close']
        first_mid = (first_open + first_close) / 2
        
        # 刺透形态（看涨）：第一根阴线，第二根阳线，第二根开盘价低于第一根最低价，收盘价超过第一根中点
        if (first_close < first_open and  # 第一根阴线
            second_close > second_open and  # 第二根阳线
            second_open < first['Low'] and  # 第二根开盘价低于第一根最低价
            second_close > first_mid):  # 第二根收盘价超过第一根中点
            
            return {
                'pattern': 'piercing_line',
                'type': 'reversal',
                'direction': 'bullish',
                'confidence': 0.65,
                'date': date,
                'details': {
                    'pierce_ratio': (second_close - first_mid) / (first_open - first_close),
                },
            }
        
        # 乌云盖顶（看跌）：第一根阳线，第二根阴线，第二根开盘价高于第一根最高价，收盘价低于第一根中点
        if (first_close > first_open and  # 第一根阳线
            second_close < second_open and  # 第二根阴线
            second_open > first['High'] and  # 第二根开盘价高于第一根最高价
            second_close < first_mid):  # 第二根收盘价低于第一根中点
            
            return {
                'pattern': 'dark_cloud_cover',
                'type': 'reversal',
                'direction': 'bearish',
                'confidence': 0.65,
                'date': date,
                'details': {
                    'cover_ratio': (first_mid - second_close) / (first_close - first_open),
                },
            }
        
        return None
    
    def _detect_inside_outside_bar(
        self,
        first: pd.Series,
        second: pd.Series,
        date: pd.Timestamp
    ) -> Optional[Dict]:
        """检测内包线/外包线"""
        first_high = first['High']
        first_low = first['Low']
        second_high = second['High']
        second_low = second['Low']
        
        # Inside Bar：第二根K线完全包含在第一根K线内
        if (second_high < first_high and
            second_low > first_low):
            return {
                'pattern': 'inside_bar',
                'type': 'continuation',
                'direction': 'neutral',
                'confidence': 0.5,
                'date': date,
                'details': {
                    'first_range': first_high - first_low,
                    'second_range': second_high - second_low,
                },
            }
        
        # Outside Bar：第二根K线完全包含第一根K线
        if (second_high > first_high and
            second_low < first_low):
            direction = 'bullish' if second['Close'] > first['Close'] else 'bearish'
            return {
                'pattern': 'outside_bar',
                'type': 'reversal',
                'direction': direction,
                'confidence': 0.6,
                'date': date,
                'details': {
                    'first_range': first_high - first_low,
                    'second_range': second_high - second_low,
                },
            }
        
        return None
    
    def _detect_morning_evening_star(
        self,
        first: pd.Series,
        second: pd.Series,
        third: pd.Series,
        date: pd.Timestamp
    ) -> Optional[Dict]:
        """检测晨星/暮星"""
        first_body = abs(first['Close'] - first['Open'])
        second_body = abs(second['Close'] - second['Open'])
        third_body = abs(third['Close'] - third['Open'])
        
        # 晨星（看涨）：第一根阴线，第二根小实体（可能是Doji），第三根阳线
        if (first['Close'] < first['Open'] and  # 第一根阴线
            second_body < first_body * 0.3 and  # 第二根小实体
            third['Close'] > third['Open'] and  # 第三根阳线
            third['Close'] > first['Close']):  # 第三根收盘价高于第一根收盘价
            
            return {
                'pattern': 'morning_star',
                'type': 'reversal',
                'direction': 'bullish',
                'confidence': 0.7,
                'date': date,
                'details': {
                    'gap_down': first['Low'] - second['High'],
                    'gap_up': third['Low'] - second['High'],
                },
            }
        
        # 暮星（看跌）：第一根阳线，第二根小实体（可能是Doji），第三根阴线
        if (first['Close'] > first['Open'] and  # 第一根阳线
            second_body < first_body * 0.3 and  # 第二根小实体
            third['Close'] < third['Open'] and  # 第三根阴线
            third['Close'] < first['Close']):  # 第三根收盘价低于第一根收盘价
            
            return {
                'pattern': 'evening_star',
                'type': 'reversal',
                'direction': 'bearish',
                'confidence': 0.7,
                'date': date,
                'details': {
                    'gap_up': second['Low'] - first['High'],
                    'gap_down': second['Low'] - third['High'],
                },
            }
        
        return None
    
    def _detect_three_soldiers_crows(
        self,
        first: pd.Series,
        second: pd.Series,
        third: pd.Series,
        date: pd.Timestamp
    ) -> Optional[Dict]:
        """检测三白兵/三只乌鸦"""
        # 三白兵（看涨）：连续三根阳线，每根收盘价都高于前一根
        if (first['Close'] > first['Open'] and
            second['Close'] > second['Open'] and
            third['Close'] > third['Open'] and
            second['Close'] > first['Close'] and
            third['Close'] > second['Close']):
            
            return {
                'pattern': 'three_white_soldiers',
                'type': 'continuation',
                'direction': 'bullish',
                'confidence': 0.7,
                'date': date,
                'details': {
                    'strength': (third['Close'] - first['Open']) / first['Open'],
                },
            }
        
        # 三只乌鸦（看跌）：连续三根阴线，每根收盘价都低于前一根
        if (first['Close'] < first['Open'] and
            second['Close'] < second['Open'] and
            third['Close'] < third['Open'] and
            second['Close'] < first['Close'] and
            third['Close'] < second['Close']):
            
            return {
                'pattern': 'three_black_crows',
                'type': 'continuation',
                'direction': 'bearish',
                'confidence': 0.7,
                'date': date,
                'details': {
                    'strength': (first['Open'] - third['Close']) / first['Open'],
                },
            }
        
        return None
    
    def _detect_three_bar_reversal(
        self,
        first: pd.Series,
        second: pd.Series,
        third: pd.Series,
        date: pd.Timestamp
    ) -> Optional[Dict]:
        """检测三根K线反转"""
        # 看涨反转：第一根和第二根下跌，第三根上涨并超过第一根
        if (first['Close'] < first['Open'] and
            second['Close'] < second['Open'] and
            third['Close'] > third['Open'] and
            third['Close'] > first['Open']):
            
            return {
                'pattern': 'three_bar_bullish_reversal',
                'type': 'reversal',
                'direction': 'bullish',
                'confidence': 0.65,
                'date': date,
                'details': {
                    'reversal_strength': (third['Close'] - second['Low']) / second['Low'],
                },
            }
        
        # 看跌反转：第一根和第二根上涨，第三根下跌并低于第一根
        if (first['Close'] > first['Open'] and
            second['Close'] > second['Open'] and
            third['Close'] < third['Open'] and
            third['Close'] < first['Open']):
            
            return {
                'pattern': 'three_bar_bearish_reversal',
                'type': 'reversal',
                'direction': 'bearish',
                'confidence': 0.65,
                'date': date,
                'details': {
                    'reversal_strength': (second['High'] - third['Close']) / second['High'],
                },
            }
        
        return None
    
    def _detect_two_bar_reversal(self, data: pd.DataFrame) -> List[Dict]:
        """检测两根K线反转"""
        patterns = []
        
        for i in range(len(data) - 1):
            first = data.iloc[i]
            second = data.iloc[i + 1]
            
            # 看涨反转：第一根下跌，第二根上涨并超过第一根高点
            if (first['Close'] < first['Open'] and
                second['Close'] > second['Open'] and
                second['Close'] > first['High']):
                
                patterns.append({
                    'pattern': 'two_bar_bullish_reversal',
                    'type': 'reversal',
                    'direction': 'bullish',
                    'confidence': 0.6,
                    'date': data.index[i],
                    'details': {
                        'reversal_strength': (second['Close'] - first['Low']) / first['Low'],
                    },
                })
            
            # 看跌反转：第一根上涨，第二根下跌并低于第一根低点
            if (first['Close'] > first['Open'] and
                second['Close'] < second['Open'] and
                second['Close'] < first['Low']):
                
                patterns.append({
                    'pattern': 'two_bar_bearish_reversal',
                    'type': 'reversal',
                    'direction': 'bearish',
                    'confidence': 0.6,
                    'date': data.index[i],
                    'details': {
                        'reversal_strength': (first['High'] - second['Close']) / first['High'],
                    },
                })
        
        return patterns
    
    def _detect_nr7(self, data: pd.DataFrame) -> List[Dict]:
        """检测NR7（7根K线中范围最窄的）"""
        patterns = []
        
        for i in range(len(data) - 6):
            window = data.iloc[i:i + 7]
            ranges = []
            
            for _, row in window.iterrows():
                ranges.append(row['High'] - row['Low'])
            
            # 检查第7根（最后一根）是否是范围最窄的
            if ranges[-1] == min(ranges):
                # 检查是否有明显的方向
                direction = 'neutral'
                if window.iloc[-1]['Close'] > window.iloc[-1]['Open']:
                    direction = 'bullish'
                elif window.iloc[-1]['Close'] < window.iloc[-1]['Open']:
                    direction = 'bearish'
                
                patterns.append({
                    'pattern': 'nr7',
                    'type': 'reversal',
                    'direction': direction,
                    'confidence': 0.5,
                    'date': window.index[-1],
                    'details': {
                        'narrowest_range': ranges[-1],
                        'avg_range': np.mean(ranges[:-1]),
                    },
                })
        
        return patterns
    
    def _detect_hikkake(self, data: pd.DataFrame) -> List[Dict]:
        """检测Hikkake形态"""
        patterns = []
        
        for i in range(len(data) - 3):
            first = data.iloc[i]
            second = data.iloc[i + 1]
            third = data.iloc[i + 2]
            fourth = data.iloc[i + 3] if i + 3 < len(data) else None
            
            # Hikkake形态：第一根是Inside Bar，第二根突破，第三根反向突破
            # 检查第一根和第二根是否是Inside Bar
            if (second['High'] < first['High'] and
                second['Low'] > first['Low']):
                
                # 检查第三根是否突破
                if third['High'] > first['High'] or third['Low'] < first['Low']:
                    # 检查第四根是否反向突破（如果存在）
                    if fourth is not None:
                        if (third['High'] > first['High'] and  # 向上突破
                            fourth['Close'] < second['Low']):  # 反向向下突破
                            
                            patterns.append({
                                'pattern': 'hikkake_bearish',
                                'type': 'reversal',
                                'direction': 'bearish',
                                'confidence': 0.6,
                                'date': data.index[i],
                                'details': {
                                    'breakout_direction': 'up',
                                    'reversal_direction': 'down',
                                },
                            })
                        
                        elif (third['Low'] < first['Low'] and  # 向下突破
                              fourth['Close'] > second['High']):  # 反向向上突破
                            
                            patterns.append({
                                'pattern': 'hikkake_bullish',
                                'type': 'reversal',
                                'direction': 'bullish',
                                'confidence': 0.6,
                                'date': data.index[i],
                                'details': {
                                    'breakout_direction': 'down',
                                    'reversal_direction': 'up',
                                },
                            })
        
        return patterns

