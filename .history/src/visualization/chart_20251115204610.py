"""
K线图绘制模块
使用plotly和mplfinance绘制K线图
"""

from typing import Dict, List, Optional, Union
import pandas as pd
import numpy as np
import re

try:
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
    go = None

try:
    import mplfinance as mpf
    MPLFINANCE_AVAILABLE = True
except ImportError:
    MPLFINANCE_AVAILABLE = False
    mpf = None

from .annotation import PatternAnnotator


class ChartVisualizer:
    """K线图可视化器"""
    
    def __init__(self, backend: str = 'plotly'):
        """
        初始化可视化器
        
        Args:
            backend: 后端引擎，'plotly' 或 'mplfinance'
        """
        self.backend = backend
        
        if backend == 'plotly' and not PLOTLY_AVAILABLE:
            raise ImportError("请安装plotly: pip install plotly")
        if backend == 'mplfinance' and not MPLFINANCE_AVAILABLE:
            raise ImportError("请安装mplfinance: pip install mplfinance")
    
    def plot_candlestick(
        self,
        data: pd.DataFrame,
        title: str = "K线图",
        patterns: Optional[Dict] = None,
        show_volume: bool = True,
        figsize: Optional[tuple] = None,
        show_ema20: bool = True,
    ):
        """
        绘制K线图
        
        Args:
            data: K线数据，必须包含 'Open', 'High', 'Low', 'Close', 'Volume' 列
            title: 图表标题
            patterns: 模式识别结果（可选）
            show_volume: 是否显示成交量
            figsize: 图表大小（仅mplfinance）
            show_ema20: 是否显示EMA20
        
        Returns:
            plotly Figure对象或None（mplfinance直接显示）
        """
        if self.backend == 'plotly':
            return self._plot_plotly(data, title, patterns, show_volume, show_ema20)
        elif self.backend == 'mplfinance':
            return self._plot_mplfinance(data, title, patterns, show_volume, figsize, show_ema20)
        else:
            raise ValueError(f"不支持的后端: {self.backend}")
    
    def _calculate_ema(self, data: pd.DataFrame, period: int = 20) -> pd.Series:
        """
        计算EMA（指数移动平均）
        
        Args:
            data: K线数据
            period: 周期，默认20
        
        Returns:
            EMA序列
        """
        return data['Close'].ewm(span=period, adjust=False).mean()
    
    def _plot_plotly(
        self,
        data: pd.DataFrame,
        title: str,
        patterns: Optional[Dict],
        show_volume: bool,
        show_ema20: bool
    ):
        """使用plotly绘制K线图"""
        # 创建子图
        if show_volume and 'Volume' in data.columns:
            fig = make_subplots(
                rows=2, cols=1,
                shared_xaxes=True,
                vertical_spacing=0.03,
                row_heights=[0.7, 0.3],
                subplot_titles=(title, '成交量')
            )
        else:
            fig = go.Figure()
            fig.update_layout(title=title)
        
        # 绘制K线
        candlestick = go.Candlestick(
            x=data.index,
            open=data['Open'],
            high=data['High'],
            low=data['Low'],
            close=data['Close'],
            name='K线',
            increasing_line_color='red',
            increasing_fillcolor='red',
            decreasing_line_color='green',
            decreasing_fillcolor='green',
        )
        
        if show_volume and 'Volume' in data.columns:
            fig.add_trace(candlestick, row=1, col=1)
            
            # 绘制成交量
            colors = ['red' if data['Close'].iloc[i] >= data['Open'].iloc[i] else 'green'
                     for i in range(len(data))]
            volume_bar = go.Bar(
                x=data.index,
                y=data['Volume'],
                name='成交量',
                marker_color=colors,
                opacity=0.5,
            )
            fig.add_trace(volume_bar, row=2, col=1)
        else:
            fig.add_trace(candlestick)
        
        # 添加EMA20
        if show_ema20:
            ema20 = self._calculate_ema(data, period=20)
            ema20_trace = go.Scatter(
                x=data.index,
                y=ema20,
                mode='lines',
                name='EMA20',
                line=dict(color='orange', width=2),
                hovertemplate='EMA20: %{y:.2f}<extra></extra>',
            )
            if show_volume and 'Volume' in data.columns:
                fig.add_trace(ema20_trace, row=1, col=1)
            else:
                fig.add_trace(ema20_trace)
        
        # 添加模式标注
        if patterns:
            annotator = PatternAnnotator()
            annotator.annotate_plotly(fig, data, patterns, show_volume, show_ema20)
        
        # 更新布局
        fig.update_layout(
            xaxis_rangeslider_visible=False,
            hovermode='x unified',
            template='plotly_white',
            height=800 if show_volume else 600,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1,
                # 在图例中添加颜色说明
                title=dict(
                    text="<b>图例</b> | 🔴 红涨 🟢 绿跌",
                    font=dict(size=11, color="#666")
                )
            ),
        )
        
        # 修复时间轴gap问题 - 使用rangebreaks隐藏非交易日，使用tickmode='array'精确控制显示的日期
        # 根据数据量选择要显示的日期标签
        num_points = len(data)
        if num_points <= 30:
            step = 1  # 每天显示
        elif num_points <= 60:
            step = 2  # 每2天显示
        elif num_points <= 120:
            step = 5  # 每5天显示
        else:
            step = max(1, num_points // 20)  # 大约20个标签
        
        # 选择要显示的日期
        tick_indices = list(range(0, num_points, step))
        if tick_indices[-1] != num_points - 1:
            tick_indices.append(num_points - 1)  # 确保最后一个日期显示
        
        tickvals = [data.index[i] for i in tick_indices]
        ticktext = [data.index[i].strftime('%Y-%m-%d') if hasattr(data.index[i], 'strftime') else str(data.index[i]) 
                   for i in tick_indices]
        
        # 计算数据范围，用于rangebreaks - 隐藏非交易日
        rangebreaks = []
        if len(data) > 0:
            min_date = data.index[0]
            max_date = data.index[-1]
            
            # 创建所有可能的日期范围（从最小到最大）
            all_dates = pd.date_range(start=min_date, end=max_date, freq='D')
            # 找出不在数据中的日期（非交易日）
            data_index_set = set(data.index)
            missing_dates = [d for d in all_dates if d not in data_index_set]
            
            # 创建rangebreaks来隐藏非交易日
            if missing_dates:
                # 将连续的缺失日期合并为范围
                missing_dates = sorted(missing_dates)
                if len(missing_dates) > 0:
                    start_break = missing_dates[0]
                    for i in range(1, len(missing_dates)):
                        if (missing_dates[i] - missing_dates[i-1]).days > 1:
                            # 发现不连续的日期，结束当前范围
                            rangebreaks.append({
                                'bounds': [
                                    start_break.strftime('%Y-%m-%d') if hasattr(start_break, 'strftime') else str(start_break),
                                    missing_dates[i-1].strftime('%Y-%m-%d') if hasattr(missing_dates[i-1], 'strftime') else str(missing_dates[i-1])
                                ]
                            })
                            start_break = missing_dates[i]
                    # 添加最后一个范围
                    rangebreaks.append({
                        'bounds': [
                            start_break.strftime('%Y-%m-%d') if hasattr(start_break, 'strftime') else str(start_break),
                            missing_dates[-1].strftime('%Y-%m-%d') if hasattr(missing_dates[-1], 'strftime') else str(missing_dates[-1])
                        ]
                    })
        
        # 设置日期格式（只显示日期，不显示时间）
        xaxis_config = {
            'type': 'date',
            'tickmode': 'array',
            'tickvals': tickvals,
            'ticktext': ticktext,
        }
        
        # 如果有rangebreaks，添加它们
        if rangebreaks:
            xaxis_config['rangebreaks'] = rangebreaks
        
        if show_volume and 'Volume' in data.columns:
            xaxis_config['title_text'] = "时间"
            fig.update_xaxes(**xaxis_config, row=2, col=1)
            fig.update_xaxes(**{k: v for k, v in xaxis_config.items() if k != 'title_text'}, row=1, col=1)
            fig.update_yaxes(title_text="价格", row=1, col=1)
            fig.update_yaxes(title_text="成交量", row=2, col=1)
        else:
            fig.update_xaxes(**xaxis_config)
        
        return fig
    
    def _plot_mplfinance(
        self,
        data: pd.DataFrame,
        title: str,
        patterns: Optional[Dict],
        show_volume: bool,
        figsize: Optional[tuple],
        show_ema20: bool
    ):
        """使用mplfinance绘制K线图"""
        # 准备数据（mplfinance需要特定的列名）
        plot_data = data.copy()
        
        # 设置样式
        style = mpf.make_mpf_style(
            base_mpf_style='yahoo',
            marketcolors=mpf.make_marketcolors(
                up='red',
                down='green',
                edge='inherit',
                wick={'upcolor': 'red', 'dowcolor': 'green'},
                volume='in'
            )
        )
        
        # 准备标注
        addplot = []
        
        # 添加EMA20
        if show_ema20:
            ema20 = self._calculate_ema(data, period=20)
            addplot.append(
                mpf.make_addplot(
                    ema20,
                    type='line',
                    color='orange',
                    width=2,
                    alpha=0.8,
                )
            )
        
        if patterns:
            annotator = PatternAnnotator()
            addplot_list = annotator.prepare_mplfinance_annotations(data, patterns)
            addplot.extend(addplot_list)
        
        # 绘制
        mpf.plot(
            plot_data,
            type='candle',
            style=style,
            volume=show_volume if 'Volume' in data.columns else False,
            title=title,
            figsize=figsize or (15, 10),
            addplot=addplot if addplot else None,
            show_nontrading=False,
        )
        
        return None  # mplfinance直接显示，不返回对象
    
    def _enhance_html_with_styles(self, filename: str):
        """增强HTML文件，添加现代化样式（类似Apple/Instagram风格）"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            # 提取标题
            title_match = re.search(r'<title>(.*?)</title>', html_content)
            chart_title = title_match.group(1) if title_match else "Stock Price Action Analysis"
            
            # 提取body内容
            body_match = re.search(r'<body[^>]*>(.*?)</body>', html_content, re.DOTALL)
            if not body_match:
                return
            
            body_content = body_match.group(1)
            
            # 现代化CSS样式（参考front文件夹的设计，但使用浅色背景）
            style_css = """
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 50%, #f1f5f9 100%);
            min-height: 100vh;
            padding: 24px;
            color: #0f172a;
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale;
        }
        
        .spaa-container {
            max-width: 1400px;
            margin: 0 auto;
            background: #ffffff;
            border-radius: 16px;
            box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
            overflow: hidden;
            border: 1px solid rgba(0, 0, 0, 0.05);
        }
        
        .spaa-header {
            background: linear-gradient(135deg, #10b981 0%, #059669 100%);
            color: white;
            padding: 32px 40px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 24px;
        }
        
        .spaa-header-content {
            display: flex;
            align-items: center;
            gap: 16px;
        }
        
        .spaa-header-icon {
            width: 48px;
            height: 48px;
            background: rgba(255, 255, 255, 0.2);
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 24px;
        }
        
        .spaa-header-text h1 {
            font-size: 28px;
            font-weight: 600;
            margin-bottom: 4px;
            letter-spacing: -0.5px;
            line-height: 1.2;
        }
        
        .spaa-header-text p {
            font-size: 14px;
            opacity: 0.9;
            font-weight: 400;
            line-height: 1.4;
        }
        
        .spaa-chart-wrapper {
            padding: 32px;
            background: #fafafa;
        }
        
        .spaa-chart-wrapper > div {
            background: white;
            border-radius: 12px;
            padding: 24px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
            border: 1px solid rgba(0, 0, 0, 0.05);
        }
        
        .spaa-footer {
            padding: 20px 40px;
            text-align: center;
            color: #64748b;
            font-size: 12px;
            background: #f8fafc;
            border-top: 1px solid rgba(0, 0, 0, 0.05);
        }
        
        @media (max-width: 768px) {
            body {
                padding: 12px;
            }
            
            .spaa-header {
                padding: 24px;
                flex-direction: column;
                align-items: flex-start;
            }
            
            .spaa-header-text h1 {
                font-size: 22px;
            }
            
            .spaa-chart-wrapper {
                padding: 16px;
            }
        }
    </style>
            """
            
            # 包装body内容
            new_body = f"""
    {style_css}
    <div class="spaa-container">
        <div class="spaa-header">
            <div class="spaa-header-content">
                <div class="spaa-header-icon">📈</div>
                <div class="spaa-header-text">
                    <h1>{chart_title}</h1>
                    <p>价格行为模式识别与分析 | Price Action Pattern Recognition</p>
                </div>
            </div>
        </div>
        <div class="spaa-chart-wrapper">
            {body_content}
        </div>
        <div class="spaa-footer">
            <p>Generated by Stock Price Action Analysis Tool</p>
        </div>
    </div>
            """
            
            # 替换body内容
            html_content = html_content.replace(body_match.group(0), f'<body>{new_body}</body>')
            
            # 更新title
            html_content = re.sub(r'<title>.*?</title>', f'<title>{chart_title}</title>', html_content)
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(html_content)
                
        except Exception as e:
            # 如果增强失败，至少保证原始HTML能正常显示
            print(f"Warning: Could not enhance HTML with custom styles: {e}")
    
    def export_chart(
        self,
        fig,
        filename: str,
        format: str = 'html'
    ):
        """
        导出图表
        
        Args:
            fig: plotly Figure对象
            filename: 文件名
            format: 导出格式 ('html', 'png', 'pdf', 'svg')
        """
        if self.backend != 'plotly':
            raise ValueError("导出功能仅支持plotly后端")
        
        if format == 'html':
            fig.write_html(
                filename,
                config={'displayModeBar': True, 'displaylogo': False},
                include_plotlyjs='cdn'
            )
            # 读取生成的HTML并添加自定义样式
            self._enhance_html_with_styles(filename)
        elif format == 'png':
            fig.write_image(filename)
        elif format == 'pdf':
            fig.write_image(filename)
        elif format == 'svg':
            fig.write_image(filename)
        else:
            raise ValueError(f"不支持的格式: {format}")
    
    def show(self, fig):
        """
        显示图表
        
        Args:
            fig: plotly Figure对象
        """
        if self.backend != 'plotly':
            raise ValueError("show方法仅支持plotly后端")
        
        fig.show()

