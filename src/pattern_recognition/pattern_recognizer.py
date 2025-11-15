"""
主模式识别器
整合所有价格行为模式识别功能
"""

from typing import Dict, List, Optional
import pandas as pd

from .trend import TrendAnalyzer
from .support_resistance import SupportResistanceAnalyzer
from .reversal import ReversalPatternDetector
from .continuation import ContinuationPatternDetector
from .breakout import BreakoutDetector
from .candlestick import CandlestickPatternDetector


class PatternRecognizer:
    """价格行为模式识别器"""
    
    def __init__(
        self,
        min_trend_bars: int = 5,
        support_resistance_window: int = 20,
        support_resistance_min_touches: int = 2,
        support_resistance_tolerance: float = 0.02,
    ):
        """
        初始化模式识别器
        
        Args:
            min_trend_bars: 形成趋势所需的最少K线数量
            support_resistance_window: 支撑阻力分析窗口大小
            support_resistance_min_touches: 形成支撑/阻力所需的最少触及次数
            support_resistance_tolerance: 价格容差（百分比）
        """
        self.trend_analyzer = TrendAnalyzer(min_trend_bars=min_trend_bars)
        self.sr_analyzer = SupportResistanceAnalyzer(
            window=support_resistance_window,
            min_touches=support_resistance_min_touches,
            tolerance=support_resistance_tolerance,
        )
        self.reversal_detector = ReversalPatternDetector()
        self.continuation_detector = ContinuationPatternDetector()
        self.breakout_detector = BreakoutDetector()
        self.candlestick_detector = CandlestickPatternDetector()
    
    def analyze(
        self,
        data: pd.DataFrame,
        lookback: Optional[int] = None
    ) -> Dict:
        """
        综合分析价格行为模式
        
        Args:
            data: K线数据，必须包含 'Open', 'High', 'Low', 'Close', 'Volume' 列
            lookback: 回看周期，如果为None则使用全部数据
        
        Returns:
            包含所有分析结果的字典:
            {
                'trend': {...},  # 趋势分析结果
                'support_resistance': {...},  # 支撑阻力分析结果
                'reversal_patterns': [...],  # 反转模式列表
                'continuation_patterns': [...],  # 持续模式列表
                'breakouts': [...],  # 突破列表
            }
        """
        if data.empty:
            return self._empty_result()
        
        # 确保数据按时间排序
        data = data.sort_index()
        
        # 确定回看周期
        if lookback is None:
            lookback = len(data)
        recent_data = data.tail(lookback).copy()
        
        # 趋势分析
        trend_result = self.trend_analyzer.identify_trend(recent_data, lookback=lookback)
        
        # 支撑阻力分析
        sr_result = self.sr_analyzer.find_levels(recent_data, lookback=lookback)
        dynamic_levels = self.sr_analyzer.find_dynamic_levels(recent_data)
        
        # 反转模式检测
        reversal_patterns = self.reversal_detector.detect_all(recent_data)
        
        # 持续模式检测
        continuation_patterns = self.continuation_detector.detect_all(recent_data)
        
        # 突破检测
        breakouts = self.breakout_detector.detect_all(
            recent_data,
            support_levels=sr_result['support'],
            resistance_levels=sr_result['resistance'],
            trend_lines=trend_result.get('trend_lines', [])
        )
        
        # K线形态检测
        candlestick_patterns = self.candlestick_detector.detect_all(recent_data)
        
        return {
            'trend': trend_result,
            'support_resistance': {
                'support': sr_result['support'],
                'resistance': sr_result['resistance'],
                'dynamic': dynamic_levels,
            },
            'reversal_patterns': reversal_patterns,
            'continuation_patterns': continuation_patterns,
            'breakouts': breakouts,
            'candlestick_patterns': candlestick_patterns,
        }
    
    def identify_trend(
        self,
        data: pd.DataFrame,
        lookback: int = 20
    ) -> Dict:
        """识别趋势"""
        return self.trend_analyzer.identify_trend(data, lookback=lookback)
    
    def find_support_resistance(
        self,
        data: pd.DataFrame,
        lookback: Optional[int] = None
    ) -> Dict:
        """识别支撑阻力位"""
        return self.sr_analyzer.find_levels(data, lookback=lookback)
    
    def detect_reversal_patterns(
        self,
        data: pd.DataFrame
    ) -> List[Dict]:
        """检测反转模式"""
        return self.reversal_detector.detect_all(data)
    
    def detect_continuation_patterns(
        self,
        data: pd.DataFrame
    ) -> List[Dict]:
        """检测持续模式"""
        return self.continuation_detector.detect_all(data)
    
    def detect_breakouts(
        self,
        data: pd.DataFrame,
        support_levels: Optional[List[Dict]] = None,
        resistance_levels: Optional[List[Dict]] = None,
        trend_lines: Optional[List[Dict]] = None
    ) -> List[Dict]:
        """检测突破"""
        return self.breakout_detector.detect_all(
            data,
            support_levels=support_levels,
            resistance_levels=resistance_levels,
            trend_lines=trend_lines
        )
    
    def _empty_result(self) -> Dict:
        """返回空结果"""
        return {
            'trend': {
                'trend': 'sideways',
                'strength': 0.0,
                'higher_highs': False,
                'higher_lows': False,
                'lower_highs': False,
                'lower_lows': False,
                'trend_lines': [],
            },
            'support_resistance': {
                'support': [],
                'resistance': [],
                'dynamic': {
                    'ma_support': None,
                    'ma_resistance': None,
                    'ma_middle': None,
                },
            },
            'reversal_patterns': [],
            'continuation_patterns': [],
            'breakouts': [],
            'candlestick_patterns': [],
        }

