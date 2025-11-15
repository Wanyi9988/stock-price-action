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
    
    # 模式定义和含义
    PATTERN_DEFINITIONS = {
        # 反转模式
        'double_top': {
            'name': '双顶',
            'definition': 'Double Top',
            'meaning': '两个相似的高点，中间有一个低点。通常表示上升趋势的结束，可能转为下跌。'
        },
        'double_bottom': {
            'name': '双底',
            'definition': 'Double Bottom',
            'meaning': '两个相似的低点，中间有一个高点。通常表示下降趋势的结束，可能转为上涨。'
        },
        'head_shoulders_top': {
            'name': '头肩顶',
            'definition': 'Head & Shoulders Top',
            'meaning': '三个高点，中间最高（头），两侧较低（肩）。强烈的看跌反转信号。'
        },
        'head_shoulders_bottom': {
            'name': '头肩底',
            'definition': 'Head & Shoulders Bottom',
            'meaning': '三个低点，中间最低（头），两侧较高（肩）。强烈的看涨反转信号。'
        },
        'triple_top': {
            'name': '三重顶',
            'definition': 'Triple Top',
            'meaning': '三个相似的高点。比双顶更强的阻力，反转信号更可靠。'
        },
        'triple_bottom': {
            'name': '三重底',
            'definition': 'Triple Bottom',
            'meaning': '三个相似的低点。比双底更强的支撑，反转信号更可靠。'
        },
        'wedge_reversal': {
            'name': '楔形反转',
            'definition': 'Wedge Reversal',
            'meaning': '价格在两条收敛的趋势线之间波动，最终突破。上升楔形看跌，下降楔形看涨。'
        },
        'rounding_top': {
            'name': '圆顶',
            'definition': 'Rounding Top',
            'meaning': '价格缓慢上升后缓慢下降，形成圆弧形顶部。表示趋势逐渐转弱。'
        },
        'rounding_bottom': {
            'name': '圆底',
            'definition': 'Rounding Bottom',
            'meaning': '价格缓慢下降后缓慢上升，形成圆弧形底部。表示趋势逐渐转强。'
        },
        'island_reversal': {
            'name': '岛形反转',
            'definition': 'Island Reversal',
            'meaning': '价格跳空后形成孤立的价格区域，然后反向跳空。强烈的反转信号。'
        },
        # 持续模式
        'ascending_triangle': {
            'name': '上升三角形',
            'definition': 'Ascending Triangle',
            'meaning': '水平阻力线和上升支撑线。通常向上突破，看涨持续形态。'
        },
        'descending_triangle': {
            'name': '下降三角形',
            'definition': 'Descending Triangle',
            'meaning': '水平支撑线和下降阻力线。通常向下突破，看跌持续形态。'
        },
        'symmetrical_triangle': {
            'name': '对称三角形',
            'definition': 'Symmetrical Triangle',
            'meaning': '两条收敛的趋势线。突破方向不确定，需要等待确认。'
        },
        'bullish_flag': {
            'name': '看涨旗形',
            'definition': 'Bullish Flag',
            'meaning': '快速上涨后的短暂整理，通常继续上涨。'
        },
        'bearish_flag': {
            'name': '看跌旗形',
            'definition': 'Bearish Flag',
            'meaning': '快速下跌后的短暂整理，通常继续下跌。'
        },
        'ascending_channel': {
            'name': '上升通道',
            'definition': 'Ascending Channel',
            'meaning': '价格在两条上升的平行线之间运行。上升趋势的持续形态。'
        },
        'descending_channel': {
            'name': '下降通道',
            'definition': 'Descending Channel',
            'meaning': '价格在两条下降的平行线之间运行。下降趋势的持续形态。'
        },
        'rectangle': {
            'name': '矩形整理',
            'definition': 'Rectangle',
            'meaning': '价格在水平支撑和阻力之间震荡。突破方向决定后续走势。'
        },
        'cup_handle': {
            'name': '杯柄形态',
            'definition': 'Cup & Handle',
            'meaning': '圆底（杯）后的小幅回调（柄）。强烈的看涨持续形态。'
        },
        # K线形态
        'doji': {
            'name': '十字星',
            'definition': 'Doji',
            'meaning': '开盘价和收盘价几乎相同，表示市场犹豫不决，可能出现反转。'
        },
        'hammer': {
            'name': '锤子线',
            'definition': 'Hammer',
            'meaning': '下影线很长，实体很小，位于K线上部。看涨反转信号。'
        },
        'hanging_man': {
            'name': '上吊线',
            'definition': 'Hanging Man',
            'meaning': '下影线很长，实体很小，位于K线上部。在上升趋势中出现时看跌。'
        },
        'shooting_star': {
            'name': '流星',
            'definition': 'Shooting Star',
            'meaning': '上影线很长，实体很小，位于K线下部。看跌反转信号。'
        },
        'inverted_hammer': {
            'name': '倒锤子',
            'definition': 'Inverted Hammer',
            'meaning': '上影线很长，实体很小，位于K线下部。在下降趋势中出现时看涨。'
        },
        'engulfing': {
            'name': '吞没形态',
            'definition': 'Engulfing',
            'meaning': '第二根K线完全包含第一根K线。看涨吞没看涨，看跌吞没看跌。'
        },
        'bullish_engulfing': {
            'name': '看涨吞没',
            'definition': 'Bullish Engulfing',
            'meaning': '第二根阳线完全包含第一根阴线。强烈的看涨反转信号。'
        },
        'bearish_engulfing': {
            'name': '看跌吞没',
            'definition': 'Bearish Engulfing',
            'meaning': '第二根阴线完全包含第一根阳线。强烈的看跌反转信号。'
        },
        'reversal_bar_bullish': {
            'name': '看涨反转K线',
            'definition': 'Bullish Reversal Bar',
            'meaning': '在下降趋势中，K线收盘价高于开盘价，可能表示趋势反转。'
        },
        'reversal_bar_bearish': {
            'name': '看跌反转K线',
            'definition': 'Bearish Reversal Bar',
            'meaning': '在上升趋势中，K线收盘价低于开盘价，可能表示趋势反转。'
        },
        'key_reversal_bar_bullish': {
            'name': '看涨关键反转',
            'definition': 'Bullish Key Reversal Bar',
            'meaning': '在下降趋势中，K线创出新低后反转收高。强烈的看涨反转信号。'
        },
        'key_reversal_bar_bearish': {
            'name': '看跌关键反转',
            'definition': 'Bearish Key Reversal Bar',
            'meaning': '在上升趋势中，K线创出新高后反转收低。强烈的看跌反转信号。'
        },
        'exhaustion_bar': {
            'name': '衰竭K线',
            'definition': 'Exhaustion Bar',
            'meaning': '趋势末期的极端K线，通常带有长影线，表示趋势可能即将结束。'
        },
        'pinocchio_bar_bullish': {
            'name': '看涨匹诺曹K线',
            'definition': 'Bullish Pinocchio Bar',
            'meaning': '带有长上影线的K线，但收盘价接近高点。可能表示假突破后的反转。'
        },
        'pinocchio_bar_bearish': {
            'name': '看跌匹诺曹K线',
            'definition': 'Bearish Pinocchio Bar',
            'meaning': '带有长下影线的K线，但收盘价接近低点。可能表示假突破后的反转。'
        },
        'harami': {
            'name': '孕线',
            'definition': 'Harami',
            'meaning': '第二根K线完全包含在第一根K线内。表示趋势可能反转。'
        },
        'morning_star': {
            'name': '晨星',
            'definition': 'Morning Star',
            'meaning': '三根K线组合：大阴线、小实体（跳空）、大阳线。强烈的看涨反转信号。'
        },
        'evening_star': {
            'name': '暮星',
            'definition': 'Evening Star',
            'meaning': '三根K线组合：大阳线、小实体（跳空）、大阴线。强烈的看跌反转信号。'
        },
        'three_white_soldiers': {
            'name': '三白兵',
            'definition': 'Three White Soldiers',
            'meaning': '连续三根大阳线，每根都创新高。强烈的看涨信号。'
        },
        'three_black_crows': {
            'name': '三只乌鸦',
            'definition': 'Three Black Crows',
            'meaning': '连续三根大阴线，每根都创新低。强烈的看跌信号。'
        },
        'hikkake': {
            'name': '陷阱形态',
            'definition': 'Hikkake',
            'meaning': '假突破后的反转。先突破然后反向突破，形成交易陷阱。'
        },
        'inside_bar': {
            'name': '内包线',
            'definition': 'Inside Bar',
            'meaning': 'K线完全包含在前一根K线内。表示市场犹豫，可能突破。'
        },
        'outside_bar': {
            'name': '外包线',
            'definition': 'Outside Bar',
            'meaning': 'K线完全包含前一根K线。表示波动性增加，可能反转。'
        },
    }
    
    def __init__(self):
        """初始化标注器"""
        pass
    
    def _get_pattern_info(self, pattern_type: str) -> Dict:
        """获取模式信息"""
        return self.PATTERN_DEFINITIONS.get(pattern_type, {
            'name': pattern_type.replace('_', ' ').title(),
            'definition': pattern_type.replace('_', ' ').title(),
            'meaning': '价格行为模式'
        })
    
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
        """添加支撑阻力线（浅灰色，半透明）"""
        # 支撑位 - 使用浅灰色
        for support in sr_data.get('support', []):
            price = support['price']
            strength = support.get('strength', 0.5)
            
            fig.add_hline(
                y=price,
                line_dash="dash",
                line_color="lightgray",
                opacity=0.3 + strength * 0.2,  # 透明度0.3-0.5
                annotation_text=f"支撑 {price:.2f}",
                annotation_position="right",
                annotation_font_size=9,
                annotation_font_color="gray",
                row=row,
            )
        
        # 阻力位 - 使用浅灰色
        for resistance in sr_data.get('resistance', []):
            price = resistance['price']
            strength = resistance.get('strength', 0.5)
            
            fig.add_hline(
                y=price,
                line_dash="dash",
                line_color="lightgray",
                opacity=0.3 + strength * 0.2,  # 透明度0.3-0.5
                annotation_text=f"阻力 {price:.2f}",
                annotation_position="right",
                annotation_font_size=9,
                annotation_font_color="gray",
                row=row,
            )
        
        # 动态支撑阻力（移动平均）- 更浅的灰色
        if 'dynamic' in sr_data:
            dynamic = sr_data['dynamic']
            if dynamic.get('ma_support'):
                fig.add_hline(
                    y=dynamic['ma_support'],
                    line_dash="dot",
                    line_color="lightgray",
                    opacity=0.2,
                    annotation_text="MA支撑",
                    annotation_font_size=8,
                    annotation_font_color="gray",
                    row=row,
                )
            if dynamic.get('ma_resistance'):
                fig.add_hline(
                    y=dynamic['ma_resistance'],
                    line_dash="dot",
                    line_color="lightgray",
                    opacity=0.2,
                    annotation_text="MA阻力",
                    annotation_font_size=8,
                    annotation_font_color="gray",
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
            
            # 使用浅灰色，半透明
            color = 'lightgray'
            
            fig.add_trace(
                go.Scatter(
                    x=x_coords,
                    y=y_coords,
                    mode='lines',
                    name=f'{line_type}趋势线',
                    line=dict(color=color, width=1.5, dash='dash'),
                    opacity=0.4,
                    showlegend=False,
                    hoverinfo='skip',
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
        """添加反转模式标注（使用矩形框和hover信息）"""
        for pattern in patterns:
            pattern_type = pattern.get('pattern', '')
            start_date = pattern.get('start_date')
            end_date = pattern.get('end_date', start_date)
            direction = pattern.get('direction', 'neutral')
            confidence = pattern.get('confidence', 0.5)
            
            if start_date not in data.index:
                continue
            
            # 获取模式信息
            pattern_info = self._get_pattern_info(pattern_type)
            pattern_name = pattern_info['name']
            pattern_def = pattern_info['definition']
            pattern_meaning = pattern_info['meaning']
            
            # 判断是否为多bar模式（有start_date和end_date且不同）
            is_multi_bar = end_date != start_date and end_date in data.index
            
            if is_multi_bar:
                # 多bar模式：用矩形框起来
                start_idx = data.index.get_loc(start_date)
                end_idx = data.index.get_loc(end_date)
                
                # 获取矩形区域的价格范围
                pattern_data = data.loc[start_date:end_date]
                rect_high = pattern_data['High'].max()
                rect_low = pattern_data['Low'].min()
                
                # 根据方向选择颜色（红色=看涨，绿色=看跌）
                if direction == 'bullish':
                    color = '#FF4444'  # 红色（看涨）
                    border_color = '#CC0000'
                elif direction == 'bearish':
                    color = '#00AA00'  # 绿色（看跌）
                    border_color = '#006600'
                else:
                    color = '#FFAA00'  # 橙色
                    border_color = '#CC8800'
                
                # 绘制矩形框（使用Scatter填充）
                dates = data.loc[start_date:end_date].index
                x_rect = list(dates) + list(reversed(dates))
                y_rect = [rect_high] * len(dates) + [rect_low] * len(dates)
                
                # 添加矩形填充（半透明）
                fig.add_trace(
                    go.Scatter(
                        x=x_rect,
                        y=y_rect,
                        fill='toself',
                        fillcolor=f'rgba({int(color[1:3], 16)}, {int(color[3:5], 16)}, {int(color[5:7], 16)}, 0.1)',
                        line=dict(color=border_color, width=2, dash='solid'),
                        mode='lines',
                        name=pattern_name,
                        showlegend=False,
                        hoverinfo='text',
                        hovertext=f"<b>{pattern_name}</b><br>" +
                                 f"定义: {pattern_def}<br>" +
                                 f"含义: {pattern_meaning}<br>" +
                                 f"置信度: {confidence:.1%}<br>" +
                                 f"日期: {start_date.strftime('%Y-%m-%d')} 至 {end_date.strftime('%Y-%m-%d')}",
                    ),
                    row=row,
                    col=1,
                )
                
                # 在矩形旁边添加文本标注
                mid_date = data.index[start_idx + (end_idx - start_idx) // 2]
                text_x = end_date
                price_range = data['High'].max() - data['Low'].min()
                text_y = rect_high + 0.02 * price_range
                
                fig.add_trace(
                    go.Scatter(
                        x=[text_x],
                        y=[text_y],
                        mode='text',
                        text=[pattern_name],
                        textposition='middle left',
                        textfont=dict(
                            color=border_color,
                            size=11,
                            family='Arial Black'
                        ),
                        showlegend=False,
                        hoverinfo='text',
                        hovertext=f"<b>{pattern_name}</b><br>" +
                                 f"定义: {pattern_def}<br>" +
                                 f"含义: {pattern_meaning}<br>" +
                                 f"置信度: {confidence:.1%}",
                    ),
                    row=row,
                    col=1,
                )
            else:
                # 单bar模式：使用引导线
                if pattern_type in ['double_top', 'head_shoulders_top', 'triple_top']:
                    price = data.loc[start_date, 'High']
                    color = '#00AA00'  # 绿色（看跌信号）
                    offset_y = 0.02
                elif pattern_type in ['double_bottom', 'head_shoulders_bottom', 'triple_bottom']:
                    price = data.loc[start_date, 'Low']
                    color = '#FF4444'  # 红色（看涨信号）
                    offset_y = -0.02
                else:
                    price = data.loc[start_date, 'Close']
                    color = '#FFAA00' if direction == 'bullish' else '#AA00FF'
                    offset_y = 0.02 if direction == 'bullish' else -0.02
                
                price_range = data['High'].max() - data['Low'].min()
                text_y = price + offset_y * price_range
                
                # 添加引导线
                fig.add_trace(
                    go.Scatter(
                        x=[start_date, start_date],
                        y=[price, text_y],
                        mode='lines',
                        line=dict(color=color, width=1, dash='dot'),
                        showlegend=False,
                        hoverinfo='skip',
                    ),
                    row=row,
                    col=1,
                )
                
                # 添加文本标注（带hover信息）
                fig.add_trace(
                    go.Scatter(
                        x=[start_date],
                        y=[text_y],
                        mode='text+markers',
                        text=[pattern_name],
                        textposition='middle center',
                        marker=dict(
                            symbol='circle',
                            size=8,
                            color=color,
                            opacity=0.7,
                        ),
                        textfont=dict(
                            color=color,
                            size=10,
                            family='Arial Black'
                        ),
                        showlegend=False,
                        hoverinfo='text',
                        hovertext=f"<b>{pattern_name}</b><br>" +
                                 f"定义: {pattern_def}<br>" +
                                 f"含义: {pattern_meaning}<br>" +
                                 f"置信度: {confidence:.1%}<br>" +
                                 f"日期: {start_date.strftime('%Y-%m-%d')}",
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
        """添加持续模式标注（使用矩形框和hover信息）"""
        # 只显示高置信度的持续模式
        for pattern in patterns:
            pattern_type = pattern.get('pattern', '')
            start_date = pattern.get('start_date')
            end_date = pattern.get('end_date', start_date)
            confidence = pattern.get('confidence', 0.5)
            direction = pattern.get('direction', 'neutral')
            
            if start_date not in data.index or confidence < 0.6:
                continue
            
            # 获取模式信息
            pattern_info = self._get_pattern_info(pattern_type)
            pattern_name = pattern_info['name']
            pattern_def = pattern_info['definition']
            pattern_meaning = pattern_info['meaning']
            
            # 判断是否为多bar模式
            is_multi_bar = end_date != start_date and end_date in data.index
            
            if is_multi_bar:
                # 多bar模式：用矩形框起来
                start_idx = data.index.get_loc(start_date)
                end_idx = data.index.get_loc(end_date)
                
                # 获取矩形区域的价格范围
                pattern_data = data.loc[start_date:end_date]
                rect_high = pattern_data['High'].max()
                rect_low = pattern_data['Low'].min()
                
                # 根据方向选择颜色
                if 'bullish' in pattern_type or direction == 'bullish':
                    color = '#0066CC'  # 蓝色
                    border_color = '#004499'
                elif 'bearish' in pattern_type or direction == 'bearish':
                    color = '#CC0066'  # 紫红色
                    border_color = '#990044'
                else:
                    color = '#6666CC'  # 紫色
                    border_color = '#444499'
                
                # 绘制矩形框
                dates = data.loc[start_date:end_date].index
                x_rect = list(dates) + list(reversed(dates))
                y_rect = [rect_high] * len(dates) + [rect_low] * len(dates)
                
                # 添加矩形填充（半透明）
                fig.add_trace(
                    go.Scatter(
                        x=x_rect,
                        y=y_rect,
                        fill='toself',
                        fillcolor=f'rgba({int(color[1:3], 16)}, {int(color[3:5], 16)}, {int(color[5:7], 16)}, 0.1)',
                        line=dict(color=border_color, width=2, dash='solid'),
                        mode='lines',
                        name=pattern_name,
                        showlegend=False,
                        hoverinfo='text',
                        hovertext=f"<b>{pattern_name}</b><br>" +
                                 f"定义: {pattern_def}<br>" +
                                 f"含义: {pattern_meaning}<br>" +
                                 f"置信度: {confidence:.1%}<br>" +
                                 f"日期: {start_date.strftime('%Y-%m-%d')} 至 {end_date.strftime('%Y-%m-%d')}",
                    ),
                    row=row,
                    col=1,
                )
                
                # 在矩形旁边添加文本标注
                text_x = end_date
                price_range = data['High'].max() - data['Low'].min()
                text_y = rect_high + 0.02 * price_range
                
                fig.add_trace(
                    go.Scatter(
                        x=[text_x],
                        y=[text_y],
                        mode='text',
                        text=[pattern_name],
                        textposition='middle left',
                        textfont=dict(
                            color=border_color,
                            size=11,
                            family='Arial Black'
                        ),
                        showlegend=False,
                        hoverinfo='text',
                        hovertext=f"<b>{pattern_name}</b><br>" +
                                 f"定义: {pattern_def}<br>" +
                                 f"含义: {pattern_meaning}<br>" +
                                 f"置信度: {confidence:.1%}",
                    ),
                    row=row,
                    col=1,
                )
            else:
                # 单bar模式：使用引导线
                price = data.loc[start_date, 'Close']
                price_range = data['High'].max() - data['Low'].min()
                text_y = price + 0.03 * price_range
                
                # 添加引导线
                fig.add_trace(
                    go.Scatter(
                        x=[start_date, start_date],
                        y=[price, text_y],
                        mode='lines',
                        line=dict(color='#0066CC', width=1, dash='dot'),
                        showlegend=False,
                        hoverinfo='skip',
                    ),
                    row=row,
                    col=1,
                )
                
                # 添加文本标注（带hover信息）
                fig.add_trace(
                    go.Scatter(
                        x=[start_date],
                        y=[text_y],
                        mode='text+markers',
                        text=[pattern_name],
                        textposition='middle center',
                        marker=dict(
                            symbol='circle',
                            size=8,
                            color='#0066CC',
                            opacity=0.7,
                        ),
                        textfont=dict(color='#0066CC', size=10),
                        showlegend=False,
                        hoverinfo='text',
                        hovertext=f"<b>{pattern_name}</b><br>" +
                                 f"定义: {pattern_def}<br>" +
                                 f"含义: {pattern_meaning}<br>" +
                                 f"置信度: {confidence:.1%}<br>" +
                                 f"日期: {start_date.strftime('%Y-%m-%d')}",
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
        """添加K线形态标注（使用引导线，只显示重要形态）"""
        # 只显示置信度较高的形态，避免过于杂乱
        important_patterns = [
            'doji', 'hammer', 'hanging_man', 'shooting_star', 'inverted_hammer',
            'engulfing', 'harami', 'morning_star', 'evening_star',
            'three_white_soldiers', 'three_black_crows', 'hikkake'
        ]
        
        # 按日期分组，每个日期只显示最重要的一个形态
        patterns_by_date = {}
        for pattern in patterns:
            date = pattern.get('date')
            pattern_type = pattern.get('pattern', '')
            confidence = pattern.get('confidence', 0.5)
            
            if date not in data.index:
                continue
            
            # 只显示重要形态且置信度>0.6的
            if pattern_type not in important_patterns or confidence < 0.6:
                continue
            
            if date not in patterns_by_date:
                patterns_by_date[date] = pattern
            else:
                # 如果同一天有多个形态，保留置信度最高的
                if confidence > patterns_by_date[date].get('confidence', 0):
                    patterns_by_date[date] = pattern
        
        # 绘制标注
        for date, pattern in patterns_by_date.items():
            pattern_type = pattern.get('pattern', '')
            direction = pattern.get('direction', 'neutral')
            confidence = pattern.get('confidence', 0.5)
            
            price = data.loc[date, 'High'] if direction == 'bearish' else data.loc[date, 'Low']
            
            # 选择符号和颜色（红色=看涨，绿色=看跌）
            if 'bullish' in pattern_type or direction == 'bullish':
                symbol = 'triangle-up'
                color = '#FF4444'  # 红色（看涨）
                offset_y = 0.015
            elif 'bearish' in pattern_type or direction == 'bearish':
                symbol = 'triangle-down'
                color = '#00AA00'  # 绿色（看跌）
                offset_y = -0.015
            else:
                symbol = 'diamond'
                color = '#666666'  # 灰色
                offset_y = 0.015
            
            # 计算文本位置
            price_range = data['High'].max() - data['Low'].min()
            text_y = price + offset_y * price_range
            
            # 添加引导线
            fig.add_trace(
                go.Scatter(
                    x=[date, date],
                    y=[price, text_y],
                    mode='lines',
                    line=dict(color=color, width=1, dash='dot'),
                    showlegend=False,
                    hoverinfo='skip',
                ),
                row=row,
                col=1,
            )
            
            # 添加价格点标记
            fig.add_trace(
                go.Scatter(
                    x=[date],
                    y=[price],
                    mode='markers',
                    marker=dict(
                        symbol=symbol,
                        size=6,
                        color=color,
                        opacity=0.6,
                        line=dict(width=0.5, color='white'),
                    ),
                    showlegend=False,
                    hoverinfo='skip',
                ),
                row=row,
                col=1,
            )
            
            # 获取模式信息
            pattern_info = self._get_pattern_info(pattern_type)
            pattern_name = pattern_info['name']
            pattern_def = pattern_info['definition']
            pattern_meaning = pattern_info['meaning']
            
            # 添加文本标注（带hover信息）
            fig.add_trace(
                go.Scatter(
                    x=[date],
                    y=[text_y],
                    mode='text+markers',
                    text=[pattern_name],
                    textposition='middle center',
                    marker=dict(
                        symbol=symbol,
                        size=8,
                        color=color,
                        opacity=0.7,
                    ),
                    textfont=dict(
                        color=color,
                        size=9,
                        family='Arial'
                    ),
                    showlegend=False,
                    hoverinfo='text',
                    hovertext=f"<b>{pattern_name}</b><br>" +
                             f"定义: {pattern_def}<br>" +
                             f"含义: {pattern_meaning}<br>" +
                             f"置信度: {confidence:.1%}<br>" +
                             f"日期: {date.strftime('%Y-%m-%d')}",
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
        """添加突破标注（使用引导线）"""
        for breakout in breakouts:
            date = breakout.get('date')
            direction = breakout.get('direction', 'neutral')
            price = breakout.get('price', 0)
            level = breakout.get('level', 0)
            confidence = breakout.get('confidence', 0.5)
            
            if date not in data.index:
                continue
            
            # 只显示高置信度的突破
            if confidence < 0.7:
                continue
            
            # 绘制突破线（浅色）
            if level > 0:
                fig.add_hline(
                    y=level,
                    line_dash="dot",
                    line_color="lightgray",
                    opacity=0.2,
                    row=row,
                )
            
            # 计算文本位置
            price_range = data['High'].max() - data['Low'].min()
            offset_y = 0.02 if direction == 'bullish' else -0.02
            text_y = price + offset_y * price_range
            
            # 选择颜色
            color = '#FFD700' if direction == 'bullish' else '#FF8C00'  # 金色/橙色
            
            # 添加引导线
            fig.add_trace(
                go.Scatter(
                    x=[date, date],
                    y=[price, text_y],
                    mode='lines',
                    line=dict(color=color, width=1.5, dash='dot'),
                    showlegend=False,
                    hoverinfo='skip',
                ),
                row=row,
                col=1,
            )
            
            # 添加突破点标记
            symbol = 'star' if direction == 'bullish' else 'star-triangle-down'
            fig.add_trace(
                go.Scatter(
                    x=[date],
                    y=[price],
                    mode='markers',
                    marker=dict(
                        symbol=symbol,
                        size=12,
                        color=color,
                        opacity=0.8,
                        line=dict(width=1.5, color='white'),
                    ),
                    showlegend=False,
                    hoverinfo='skip',
                ),
                row=row,
                col=1,
            )
            
            # 添加文本标注
            breakout_text = '突破↑' if direction == 'bullish' else '突破↓'
            fig.add_trace(
                go.Scatter(
                    x=[date],
                    y=[text_y],
                    mode='text',
                    text=[breakout_text],
                    textposition='middle center',
                    textfont=dict(
                        color=color,
                        size=10,
                        family='Arial Black'
                    ),
                    showlegend=False,
                    hoverinfo='skip',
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
        """绘制形态边界（浅色，半透明）"""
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
                # 绘制矩形（浅色，半透明）
                x_coords = [start_date, end_date, end_date, start_date, start_date]
                y_coords = [support, support, resistance, resistance, support]
                
                fig.add_trace(
                    go.Scatter(
                        x=x_coords,
                        y=y_coords,
                        mode='lines',
                        fill='toself',
                        fillcolor='rgba(200,200,200,0.05)',  # 非常浅的灰色填充
                        line=dict(color='lightgray', width=1, dash='dot'),
                        opacity=0.3,
                        showlegend=False,
                        hoverinfo='skip',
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

