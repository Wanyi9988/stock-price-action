"""
可视化模块测试
"""

import unittest
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.visualization import ChartVisualizer, PatternAnnotator


class TestChartVisualizer(unittest.TestCase):
    """图表可视化器测试"""
    
    def setUp(self):
        """测试前准备"""
        # 创建测试数据
        dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
        prices = np.linspace(100, 130, 30) + np.random.randn(30) * 2
        
        self.data = pd.DataFrame({
            'Open': prices,
            'High': prices + 1,
            'Low': prices - 1,
            'Close': prices,
            'Volume': np.random.randint(1000, 2000, 30)
        }, index=dates)
    
    def test_plot_candlestick_plotly(self):
        """测试plotly K线图绘制"""
        try:
            visualizer = ChartVisualizer(backend='plotly')
            fig = visualizer.plot_candlestick(
                self.data,
                title="测试图表",
                show_volume=True,
                show_ema20=True
            )
            
            self.assertIsNotNone(fig)
        except ImportError:
            self.skipTest("plotly未安装，跳过测试")
    
    def test_ema_calculation(self):
        """测试EMA计算"""
        try:
            visualizer = ChartVisualizer(backend='plotly')
            ema20 = visualizer._calculate_ema(self.data, period=20)
            
            self.assertIsNotNone(ema20)
            self.assertEqual(len(ema20), len(self.data))
        except ImportError:
            self.skipTest("plotly未安装，跳过测试")


class TestPatternAnnotator(unittest.TestCase):
    """模式标注器测试"""
    
    def setUp(self):
        """测试前准备"""
        self.annotator = PatternAnnotator()
        # 创建测试数据
        dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
        prices = np.linspace(100, 130, 30)
        
        self.data = pd.DataFrame({
            'Open': prices,
            'High': prices + 1,
            'Low': prices - 1,
            'Close': prices,
            'Volume': np.random.randint(1000, 2000, 30)
        }, index=dates)
        
        self.patterns = {
            'support_resistance': {
                'support': [{'price': 100, 'strength': 0.8}],
                'resistance': [{'price': 130, 'strength': 0.8}],
                'dynamic': {}
            },
            'trend': {
                'trend_lines': []
            },
            'reversal_patterns': [],
            'continuation_patterns': [],
            'candlestick_patterns': [],
            'breakouts': []
        }
    
    def test_prepare_mplfinance_annotations(self):
        """测试mplfinance标注准备"""
        try:
            addplot = self.annotator.prepare_mplfinance_annotations(self.data, self.patterns)
            self.assertIsInstance(addplot, list)
        except ImportError:
            self.skipTest("mplfinance未安装，跳过测试")


if __name__ == '__main__':
    unittest.main()

