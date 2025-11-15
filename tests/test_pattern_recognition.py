"""
模式识别模块测试
"""

import unittest
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.pattern_recognition import (
    PatternRecognizer,
    TrendAnalyzer,
    SupportResistanceAnalyzer,
    ReversalPatternDetector,
    ContinuationPatternDetector,
    BreakoutDetector,
    CandlestickPatternDetector
)


class TestTrendAnalyzer(unittest.TestCase):
    """趋势分析器测试"""
    
    def setUp(self):
        """测试前准备"""
        self.analyzer = TrendAnalyzer()
        # 创建测试数据
        dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
        # 上升趋势数据
        self.uptrend_data = pd.DataFrame({
            'Open': np.linspace(100, 130, 30),
            'High': np.linspace(102, 132, 30),
            'Low': np.linspace(99, 129, 30),
            'Close': np.linspace(101, 131, 30),
            'Volume': np.random.randint(1000, 2000, 30)
        }, index=dates)
    
    def test_identify_trend(self):
        """测试趋势识别"""
        result = self.analyzer.identify_trend(self.uptrend_data)
        
        self.assertIn('trend', result)
        self.assertIn('strength', result)
        self.assertIn('trend_lines', result)
        self.assertIn(result['trend'], ['up', 'down', 'sideways'])


class TestSupportResistanceAnalyzer(unittest.TestCase):
    """支撑阻力分析器测试"""
    
    def setUp(self):
        """测试前准备"""
        self.analyzer = SupportResistanceAnalyzer()
        # 创建测试数据（有明确支撑阻力）
        dates = pd.date_range(start='2024-01-01', periods=50, freq='D')
        prices = []
        for i in range(50):
            # 在100-110之间震荡
            price = 105 + 5 * np.sin(i * 0.2)
            prices.append(price)
        
        self.data = pd.DataFrame({
            'Open': prices,
            'High': [p + 1 for p in prices],
            'Low': [p - 1 for p in prices],
            'Close': prices,
            'Volume': np.random.randint(1000, 2000, 50)
        }, index=dates)
    
    def test_find_levels(self):
        """测试支撑阻力识别"""
        result = self.analyzer.find_levels(self.data)
        
        self.assertIn('support', result)
        self.assertIn('resistance', result)
        self.assertIsInstance(result['support'], list)
        self.assertIsInstance(result['resistance'], list)


class TestReversalPatternDetector(unittest.TestCase):
    """反转模式检测器测试"""
    
    def setUp(self):
        """测试前准备"""
        self.detector = ReversalPatternDetector()
        # 创建双顶模式数据
        dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
        prices = []
        for i in range(30):
            if i < 10:
                prices.append(100 + i * 2)  # 上升
            elif i < 20:
                prices.append(120 - (i - 10) * 2)  # 下降
            else:
                prices.append(100 + (i - 20) * 2)  # 再次上升
        
        self.data = pd.DataFrame({
            'Open': prices,
            'High': [p + 1 for p in prices],
            'Low': [p - 1 for p in prices],
            'Close': prices,
            'Volume': np.random.randint(1000, 2000, 30)
        }, index=dates)
    
    def test_detect_all(self):
        """测试反转模式检测"""
        patterns = self.detector.detect_all(self.data)
        
        self.assertIsInstance(patterns, list)
        for pattern in patterns:
            self.assertIn('pattern', pattern)
            self.assertIn('type', pattern)
            self.assertEqual(pattern['type'], 'reversal')


class TestCandlestickPatternDetector(unittest.TestCase):
    """K线形态检测器测试"""
    
    def setUp(self):
        """测试前准备"""
        self.detector = CandlestickPatternDetector()
        # 创建包含Doji的数据
        dates = pd.date_range(start='2024-01-01', periods=5, freq='D')
        self.data = pd.DataFrame({
            'Open': [100, 101, 102, 101, 100],
            'High': [101, 102, 103, 102, 101],
            'Low': [99, 100, 101, 100, 99],
            'Close': [100, 101, 102, 101, 100],  # 包含Doji
            'Volume': [1000, 1100, 1200, 1100, 1000]
        }, index=dates)
    
    def test_detect_all(self):
        """测试K线形态检测"""
        patterns = self.detector.detect_all(self.data)
        
        self.assertIsInstance(patterns, list)


class TestPatternRecognizer(unittest.TestCase):
    """模式识别器测试"""
    
    def setUp(self):
        """测试前准备"""
        self.recognizer = PatternRecognizer()
        # 创建测试数据
        dates = pd.date_range(start='2024-01-01', periods=50, freq='D')
        prices = np.linspace(100, 150, 50) + np.random.randn(50) * 2
        
        self.data = pd.DataFrame({
            'Open': prices,
            'High': prices + 1,
            'Low': prices - 1,
            'Close': prices,
            'Volume': np.random.randint(1000, 2000, 50)
        }, index=dates)
    
    def test_analyze(self):
        """测试综合分析"""
        result = self.recognizer.analyze(self.data)
        
        self.assertIn('trend', result)
        self.assertIn('support_resistance', result)
        self.assertIn('reversal_patterns', result)
        self.assertIn('continuation_patterns', result)
        self.assertIn('breakouts', result)
        self.assertIn('candlestick_patterns', result)


if __name__ == '__main__':
    unittest.main()

