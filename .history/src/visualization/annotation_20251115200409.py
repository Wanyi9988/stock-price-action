"""
模式标注模块
在K线图上标注识别出的模式
"""

from typing import Dict, List, Optional, Tuple
import pandas as pd
import numpy as np

try:
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False

try:
    import mplfinance as mpf
    MPLFINANCE_AVAILABLE = True
except ImportError:
    MPLFINANCE_AVAILABLE = False


class PatternAnnotator:
    """模式标注器"""
    
    def __init__(self):
        """初始化标注器"""
        pass
    
    def annotate_plotly(
        self,
        fig,
        data: pd.DataFrame,
        patterns: Dict,
        show_volume: bool = True,
        show_ema20: bool = True
    ):
        """
        在plotly图表上标注模式
        
        Args:
            fig: plotly Figure对象
            data: K线数据
            patterns: 模式识别结果
        """
        row = 1 if show_volume else None
        
        # 标注支撑阻力
        if 'support_resistance' in patterns:
            self._add_support_resistance_plotly(fig, data, patterns['support_resistance'], row)
        
        # 标注趋势线
        if 'trend' in patterns and 'trend_lines' in patterns['trend']:
            self._add_trendlines_plotly(fig, data, patterns['trend']['trend_lines'], row)
        
        # 标注反转模式
        if 'reversal_patterns' in patterns:
            self._add_reversal_patterns_plotly(fig, data, patterns['reversal_patterns'], row)
        
        # 标注持续模式
        if 'continuation_patterns' in patterns:
            self._add_continuation_patterns_plotly(fig, data, patterns['continuation_patterns'], row)
        
        # 标注K线形态
        if 'candlestick_patterns' in patterns:
            self._add_candlestick_patterns_plotly(fig, data, patterns['candlestick_patterns'], row)
        
        # 标注突破
        if 'breakouts' in patterns:
            self._add_breakouts_plotly(fig, data, patterns['breakouts'], row)
    
    def prepare_mplfinance_annotations(
        self,
        data: pd.DataFrame,
        patterns: Dict
    ) -> List:
        """
        准备mplfinance的标注
        
        Args:
            data: K线数据
            patterns: 模式识别结果
        
        Returns:
            addplot列表
        """
        addplot = []
        
        # 标注支撑阻力
        if 'support_resistance' in patterns:
            sr_lines = self._prepare_support_resistance_mplfinance(
                data, patterns['support_resistance']
            )
            addplot.extend(sr_lines)
        
        # 标注趋势线
        if 'trend' in patterns and 'trend_lines' in patterns['trend']:
            trend_lines = self._prepare_trendlines_mplfinance(
                data, patterns['trend']['trend_lines']
            )
            addplot.extend(trend_lines)
        
        return addplot
    
    def _add_support_resistance_plotly(
        self,
        fig,
        data: pd.DataFrame,
        sr_data: Dict,
        row: Optional[int]
    ):
        """添加支撑阻力线"""
        # 支撑位
        for support in sr_data.get('support', []):
            price = support['price']
            strength = support.get('strength', 0.5)
            
            fig.add_hline(
                y=price,
                line_dash="dash",
                line_color="blue",
                opacity=strength,
                annotation_text=f"支撑 {price:.2f}",
                annotation_position="right",
                row=row,
            )
        
        # 阻力位
        for resistance in sr_data.get('resistance', []):
            price = resistance['price']
            strength = resistance.get('strength', 0.5)
            
            fig.add_hline(
                y=price,
                line_dash="dash",
                line_color="red",
                opacity=strength,
                annotation_text=f"阻力 {price:.2f}",
                annotation_position="right",
                row=row,
            )
        
        # 动态支撑阻力（移动平均）
        if 'dynamic' in sr_data:
            dynamic = sr_data['dynamic']
            if dynamic.get('ma_support'):
                fig.add_hline(
                    y=dynamic['ma_support'],
                    line_dash="dot",
                    line_color="lightblue",
                    annotation_text="MA支撑",
                    row=row,
                )
            if dynamic.get('ma_resistance'):
                fig.add_hline(
                    y=dynamic['ma_resistance'],
                    line_dash="dot",
                    line_color="lightcoral",
                    annotation_text="MA阻力",
                    row=row,
                )
    
    def _add_trendlines_plotly(
        self,
        fig,
        data: pd.DataFrame,
        trend_lines: List[Dict],
        row: Optional[int]
    ):
        """添加趋势线"""
        for trend_line in trend_lines:
            start_idx = trend_line.get('start_idx', 0)
            end_idx = trend_line.get('end_idx', len(data) - 1)
            start_price = trend_line.get('start_price', 0)
            end_price = trend_line.get('end_price', 0)
            line_type = trend_line.get('type', 'support')
            
            # 确保索引在数据范围内
            if start_idx >= len(data) or end_idx >= len(data):
                continue
            
            x_coords = [data.index[start_idx], data.index[end_idx]]
            y_coords = [start_price, end_price]
            
            color = 'green' if line_type == 'support' else 'red'
            
            fig.add_trace(
                go.Scatter(
                    x=x_coords,
                    y=y_coords,
                    mode='lines',
                    name=f'{line_type}趋势线',
                    line=dict(color=color, width=2, dash='dash'),
                    showlegend=True,
                ),
                row=row,
                col=1,
            )
    
    def _add_reversal_patterns_plotly(
        self,
        fig,
        data: pd.DataFrame,
        patterns: List[Dict],
        row: Optional[int]
    ):
        """添加反转模式标注"""
        for pattern in patterns:
            pattern_type = pattern.get('pattern', '')
            start_date = pattern.get('start_date')
            end_date = pattern.get('end_date', start_date)
            direction = pattern.get('direction', 'neutral')
            confidence = pattern.get('confidence', 0.5)
            
            if start_date not in data.index:
                continue
            
            # 根据模式类型选择标注位置
            if pattern_type in ['double_top', 'head_shoulders_top', 'triple_top']:
                price = data.loc[start_date, 'High']
                symbol = 'triangle-down'
                color = 'red'
            elif pattern_type in ['double_bottom', 'head_shoulders_bottom', 'triple_bottom']:
                price = data.loc[start_date, 'Low']
                symbol = 'triangle-up'
                color = 'green'
            else:
                price = data.loc[start_date, 'Close']
                symbol = 'circle'
                color = 'orange' if direction == 'bullish' else 'purple'
            
            # 添加标注
            fig.add_trace(
                go.Scatter(
                    x=[start_date],
                    y=[price],
                    mode='markers+text',
                    marker=dict(
                        symbol=symbol,
                        size=15,
                        color=color,
                        opacity=confidence,
                        line=dict(width=2, color='black'),
                    ),
                    text=[pattern_type.replace('_', ' ').title()],
                    textposition='top center',
                    name=pattern_type,
                    showlegend=False,
                ),
                row=row,
                col=1,
            )
    
    def _add_continuation_patterns_plotly(
        self,
        fig,
        data: pd.DataFrame,
        patterns: List[Dict],
        row: Optional[int]
    ):
        """添加持续模式标注"""
        for pattern in patterns:
            pattern_type = pattern.get('pattern', '')
            start_date = pattern.get('start_date')
            end_date = pattern.get('end_date', start_date)
            
            if start_date not in data.index:
                continue
            
            # 绘制形态边界
            if pattern_type in ['rectangle', 'ascending_triangle', 'descending_triangle']:
                self._draw_pattern_boundary_plotly(fig, data, pattern, row)
            
            # 添加文字标注
            mid_date = start_date + (end_date - start_date) / 2 if end_date != start_date else start_date
            if mid_date in data.index:
                price = data.loc[mid_date, 'Close']
                
                fig.add_trace(
                    go.Scatter(
                        x=[mid_date],
                        y=[price],
                        mode='text',
                        text=[pattern_type.replace('_', ' ').title()],
                        textposition='middle center',
                        textfont=dict(color='blue', size=10),
                        showlegend=False,
                    ),
                    row=row,
                    col=1,
                )
    
    def _add_candlestick_patterns_plotly(
        self,
        fig,
        data: pd.DataFrame,
        patterns: List[Dict],
        row: Optional[int]
    ):
        """添加K线形态标注"""
        for pattern in patterns:
            date = pattern.get('date')
            pattern_type = pattern.get('pattern', '')
            direction = pattern.get('direction', 'neutral')
            
            if date not in data.index:
                continue
            
            price = data.loc[date, 'High'] if direction == 'bearish' else data.loc[date, 'Low']
            
            # 选择符号和颜色
            if 'bullish' in pattern_type or direction == 'bullish':
                symbol = 'triangle-up'
                color = 'green'
            elif 'bearish' in pattern_type or direction == 'bearish':
                symbol = 'triangle-down'
                color = 'red'
            else:
                symbol = 'diamond'
                color = 'gray'
            
            fig.add_trace(
                go.Scatter(
                    x=[date],
                    y=[price],
                    mode='markers',
                    marker=dict(
                        symbol=symbol,
                        size=12,
                        color=color,
                        opacity=0.7,
                        line=dict(width=1, color='black'),
                    ),
                    name=pattern_type,
                    showlegend=False,
                ),
                row=row,
                col=1,
            )
    
    def _add_breakouts_plotly(
        self,
        fig,
        data: pd.DataFrame,
        breakouts: List[Dict],
        row: Optional[int]
    ):
        """添加突破标注"""
        for breakout in breakouts:
            date = breakout.get('date')
            direction = breakout.get('direction', 'neutral')
            price = breakout.get('price', 0)
            level = breakout.get('level', 0)
            
            if date not in data.index:
                continue
            
            # 绘制突破线
            if level > 0:
                fig.add_hline(
                    y=level,
                    line_dash="dot",
                    line_color="orange",
                    opacity=0.5,
                    row=row,
                )
            
            # 添加突破点标注
            symbol = 'star' if direction == 'bullish' else 'star-triangle-down'
            color = 'gold' if direction == 'bullish' else 'darkorange'
            
            fig.add_trace(
                go.Scatter(
                    x=[date],
                    y=[price],
                    mode='markers',
                    marker=dict(
                        symbol=symbol,
                        size=20,
                        color=color,
                        opacity=0.8,
                        line=dict(width=2, color='black'),
                    ),
                    name='突破',
                    showlegend=False,
                ),
                row=row,
                col=1,
            )
    
    def _draw_pattern_boundary_plotly(
        self,
        fig,
        data: pd.DataFrame,
        pattern: Dict,
        row: Optional[int]
    ):
        """绘制形态边界"""
        pattern_type = pattern.get('pattern', '')
        start_date = pattern.get('start_date')
        end_date = pattern.get('end_date', start_date)
        details = pattern.get('details', {})
        
        if start_date not in data.index or end_date not in data.index:
            return
        
        # 根据形态类型绘制边界
        if pattern_type == 'rectangle':
            support = details.get('support', 0)
            resistance = details.get('resistance', 0)
            
            if support > 0 and resistance > 0:
                # 绘制矩形
                x_coords = [start_date, end_date, end_date, start_date, start_date]
                y_coords = [support, support, resistance, resistance, support]
                
                fig.add_trace(
                    go.Scatter(
                        x=x_coords,
                        y=y_coords,
                        mode='lines',
                        fill='toself',
                        fillcolor='rgba(0,100,200,0.1)',
                        line=dict(color='blue', width=1, dash='dot'),
                        showlegend=False,
                    ),
                    row=row,
                    col=1,
                )
    
    def _prepare_support_resistance_mplfinance(
        self,
        data: pd.DataFrame,
        sr_data: Dict
    ) -> List:
        """准备支撑阻力的mplfinance标注"""
        if not MPLFINANCE_AVAILABLE:
            return []
        
        addplot = []
        
        # 支撑位
        for support in sr_data.get('support', []):
            price = support['price']
            support_line = pd.Series([price] * len(data), index=data.index)
            addplot.append(
                mpf.make_addplot(
                    support_line,
                    type='line',
                    color='blue',
                    linestyle='--',
                    width=1,
                )
            )
        
        # 阻力位
        for resistance in sr_data.get('resistance', []):
            price = resistance['price']
            resistance_line = pd.Series([price] * len(data), index=data.index)
            addplot.append(
                mpf.make_addplot(
                    resistance_line,
                    type='line',
                    color='red',
                    linestyle='--',
                    width=1,
                )
            )
        
        return addplot
    
    def _prepare_trendlines_mplfinance(
        self,
        data: pd.DataFrame,
        trend_lines: List[Dict]
    ) -> List:
        """准备趋势线的mplfinance标注"""
        if not MPLFINANCE_AVAILABLE:
            return []
        
        addplot = []
        
        for trend_line in trend_lines:
            start_idx = trend_line.get('start_idx', 0)
            end_idx = trend_line.get('end_idx', len(data) - 1)
            start_price = trend_line.get('start_price', 0)
            end_price = trend_line.get('end_price', 0)
            line_type = trend_line.get('type', 'support')
            
            if start_idx >= len(data) or end_idx >= len(data):
                continue
            
            # 创建趋势线数据
            trend_data = pd.Series(index=data.index, dtype=float)
            slope = (end_price - start_price) / (end_idx - start_idx) if end_idx != start_idx else 0
            
            for i in range(start_idx, min(end_idx + 1, len(data))):
                price = start_price + slope * (i - start_idx)
                trend_data.iloc[i] = price
            
            color = 'green' if line_type == 'support' else 'red'
            
            addplot.append(
                mpf.make_addplot(
                    trend_data,
                    type='line',
                    color=color,
                    linestyle='--',
                    width=2,
                )
            )
        
        return addplot

