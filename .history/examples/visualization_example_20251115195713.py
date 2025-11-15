"""
可视化示例
演示如何使用可视化功能绘制K线图并标注模式
"""

import sys
from datetime import datetime, timedelta

# 添加src到路径
sys.path.insert(0, 'src')

from data_provider import USStockDataProvider
from pattern_recognition import PatternRecognizer
from visualization import ChartVisualizer


def example_basic_chart():
    """基础K线图示例"""
    print("=" * 60)
    print("基础K线图示例")
    print("=" * 60)
    
    # 获取数据
    provider = USStockDataProvider()
    data = provider.get_historical_data(
        symbol='AAPL',
        start_date=datetime.now() - timedelta(days=60),
        interval='1d'
    )
    
    print(f"获取到 {len(data)} 条数据")
    
    # 创建可视化器
    visualizer = ChartVisualizer(backend='plotly')
    
    # 绘制K线图（包含EMA20）
    fig = visualizer.plot_candlestick(
        data,
        title="AAPL 日线图",
        show_volume=True,
        show_ema20=True  # 显示EMA20
    )
    
    # 显示图表
    visualizer.show(fig)
    
    # 导出为HTML
    visualizer.export_chart(fig, 'aapl_chart.html', format='html')
    print("图表已保存为 aapl_chart.html")


def example_pattern_annotation():
    """模式标注示例"""
    print("\n" + "=" * 60)
    print("模式标注示例")
    print("=" * 60)
    
    # 获取数据
    provider = USStockDataProvider()
    data = provider.get_historical_data(
        symbol='TSLA',
        start_date=datetime.now() - timedelta(days=90),
        interval='1d'
    )
    
    print(f"获取到 {len(data)} 条数据")
    
    # 模式识别
    recognizer = PatternRecognizer()
    patterns = recognizer.analyze(data, lookback=90)
    
    print(f"\n识别到:")
    print(f"  - 反转模式: {len(patterns['reversal_patterns'])} 个")
    print(f"  - 持续模式: {len(patterns['continuation_patterns'])} 个")
    print(f"  - K线形态: {len(patterns['candlestick_patterns'])} 个")
    print(f"  - 支撑位: {len(patterns['support_resistance']['support'])} 个")
    print(f"  - 阻力位: {len(patterns['support_resistance']['resistance'])} 个")
    print(f"  - 突破: {len(patterns['breakouts'])} 个")
    
    # 创建可视化器
    visualizer = ChartVisualizer(backend='plotly')
    
    # 绘制带标注的K线图（包含EMA20）
    fig = visualizer.plot_candlestick(
        data,
        title="TSLA 日线图 - 模式识别",
        patterns=patterns,
        show_volume=True,
        show_ema20=True  # 显示EMA20
    )
    
    # 显示图表
    visualizer.show(fig)
    
    # 导出为HTML
    visualizer.export_chart(fig, 'tsla_patterns.html', format='html')
    print("\n图表已保存为 tsla_patterns.html")


def example_mplfinance():
    """使用mplfinance绘制K线图"""
    print("\n" + "=" * 60)
    print("mplfinance K线图示例")
    print("=" * 60)
    
    try:
        # 获取数据
        provider = USStockDataProvider()
        data = provider.get_historical_data(
            symbol='MSFT',
            start_date=datetime.now() - timedelta(days=60),
            interval='1d'
        )
        
        print(f"获取到 {len(data)} 条数据")
        
        # 创建可视化器（使用mplfinance）
        visualizer = ChartVisualizer(backend='mplfinance')
        
        # 绘制K线图（mplfinance会直接显示，包含EMA20）
        visualizer.plot_candlestick(
            data,
            title="MSFT 日线图 (mplfinance)",
            show_volume=True,
            figsize=(15, 10),
            show_ema20=True  # 显示EMA20
        )
        
        print("图表已显示（mplfinance直接显示）")
        
    except ImportError:
        print("mplfinance未安装，跳过此示例")
        print("安装命令: pip install mplfinance")


if __name__ == '__main__':
    # 运行基础示例
    example_basic_chart()
    
    # 运行模式标注示例
    example_pattern_annotation()
    
    # 运行mplfinance示例
    example_mplfinance()

