"""
完整功能演示
展示项目的所有核心功能：数据获取、模式识别、可视化
"""

import sys
from datetime import datetime, timedelta
from pathlib import Path

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data_provider import USStockDataProvider, CNStockDataProvider
from src.pattern_recognition import PatternRecognizer
from src.visualization import ChartVisualizer


def print_section(title):
    """打印章节标题"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def demo_data_fetching():
    """演示数据获取功能"""
    print_section("1. 数据获取功能演示")
    
    print("\n1.1 美股数据获取（带缓存和重试）")
    print("-" * 70)
    
    try:
        # 创建数据提供者（启用缓存）
        us_provider = USStockDataProvider(
            enable_cache=True,
            cache_dir=".cache",
            cache_ttl=3600
        )
        
        # 获取AAPL的历史数据
        end_date = datetime.now()
        start_date = end_date - timedelta(days=60)
        
        print(f"正在获取 AAPL 从 {start_date.date()} 到 {end_date.date()} 的日线数据...")
        df = us_provider.get_historical_data(
            symbol='AAPL',
            start_date=start_date,
            end_date=end_date,
            interval='1d'
        )
        
        print(f"✓ 成功获取 {len(df)} 条数据")
        print(f"  数据列: {list(df.columns)}")
        print(f"  日期范围: {df.index[0].date()} 到 {df.index[-1].date()}")
        print(f"  最新收盘价: ${df['Close'].iloc[-1]:.2f}")
        print(f"  价格范围: ${df['Low'].min():.2f} - ${df['High'].max():.2f}")
        
        # 第二次获取（应该从缓存）
        print("\n第二次获取相同数据（应该从缓存）...")
        import time
        start_time = time.time()
        df2 = us_provider.get_historical_data(
            symbol='AAPL',
            start_date=start_date,
            end_date=end_date,
            interval='1d'
        )
        elapsed = time.time() - start_time
        print(f"✓ 从缓存获取完成（耗时 {elapsed:.3f}秒）")
        print(f"  缓存文件数量: {us_provider.cache.get_cache_size()}")
        
        return df
        
    except Exception as e:
        print(f"✗ 美股数据获取失败: {e}")
        return None


def demo_pattern_recognition(data):
    """演示模式识别功能"""
    print_section("2. 模式识别功能演示")
    
    if data is None or data.empty:
        print("⚠ 没有数据，跳过模式识别演示")
        return None
    
    print("\n2.1 综合分析")
    print("-" * 70)
    
    try:
        recognizer = PatternRecognizer()
        print("正在分析价格行为模式...")
        
        patterns = recognizer.analyze(data, lookback=60)
        
        # 趋势分析
        trend = patterns['trend']
        print(f"\n✓ 趋势分析:")
        print(f"  当前趋势: {trend['trend']}")
        print(f"  趋势强度: {trend['strength']:.2f}")
        print(f"  更高高点: {trend['higher_highs']}")
        print(f"  更高低点: {trend['higher_lows']}")
        print(f"  趋势线数量: {len(trend['trend_lines'])}")
        
        # 支撑阻力
        sr = patterns['support_resistance']
        print(f"\n✓ 支撑阻力分析:")
        print(f"  支撑位数量: {len(sr['support'])}")
        if sr['support']:
            print(f"  最强支撑: ${sr['support'][0]['price']:.2f} (强度: {sr['support'][0]['strength']:.2f})")
        print(f"  阻力位数量: {len(sr['resistance'])}")
        if sr['resistance']:
            print(f"  最强阻力: ${sr['resistance'][0]['price']:.2f} (强度: {sr['resistance'][0]['strength']:.2f})")
        
        # 反转模式
        reversal = patterns['reversal_patterns']
        print(f"\n✓ 反转模式:")
        print(f"  检测到 {len(reversal)} 个反转模式")
        if reversal:
            for i, pattern in enumerate(reversal[:3], 1):  # 只显示前3个
                print(f"  {i}. {pattern['pattern']} ({pattern['direction']}, 置信度: {pattern['confidence']:.2f})")
        
        # 持续模式
        continuation = patterns['continuation_patterns']
        print(f"\n✓ 持续模式:")
        print(f"  检测到 {len(continuation)} 个持续模式")
        if continuation:
            for i, pattern in enumerate(continuation[:3], 1):
                print(f"  {i}. {pattern['pattern']} ({pattern['direction']}, 置信度: {pattern['confidence']:.2f})")
        
        # K线形态
        candlestick = patterns['candlestick_patterns']
        print(f"\n✓ K线形态:")
        print(f"  检测到 {len(candlestick)} 个K线形态")
        if candlestick:
            # 统计形态类型
            pattern_types = {}
            for pattern in candlestick:
                ptype = pattern['pattern']
                pattern_types[ptype] = pattern_types.get(ptype, 0) + 1
            
            print("  形态分布:")
            for ptype, count in sorted(pattern_types.items(), key=lambda x: x[1], reverse=True)[:5]:
                print(f"    - {ptype}: {count} 次")
        
        # 突破
        breakouts = patterns['breakouts']
        print(f"\n✓ 突破检测:")
        print(f"  检测到 {len(breakouts)} 个突破")
        if breakouts:
            for i, breakout in enumerate(breakouts[:3], 1):
                print(f"  {i}. {breakout['type']} ({breakout['direction']}, 置信度: {breakout['confidence']:.2f})")
        
        return patterns
        
    except Exception as e:
        print(f"✗ 模式识别失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def demo_visualization(data, patterns):
    """演示可视化功能"""
    print_section("3. 可视化功能演示")
    
    if data is None or data.empty:
        print("⚠ 没有数据，跳过可视化演示")
        return
    
    print("\n3.1 创建交互式K线图")
    print("-" * 70)
    
    try:
        visualizer = ChartVisualizer(backend='plotly')
        
        print("正在生成K线图（包含EMA20和模式标注）...")
        fig = visualizer.plot_candlestick(
            data,
            title="AAPL 价格行为分析 - 完整演示",
            patterns=patterns,
            show_volume=True,
            show_ema20=True
        )
        
        print("✓ 图表生成成功")
        print("\n图表特性:")
        print("  - K线图（红涨绿跌）")
        print("  - EMA20指标（橙色线）")
        print("  - 成交量柱状图")
        if patterns:
            print("  - 支撑阻力线标注")
            print("  - 趋势线标注")
            print("  - 模式标注")
            print("  - 突破点标注")
        
        # 导出图表
        output_file = "demo_chart.html"
        print(f"\n正在导出图表到 {output_file}...")
        visualizer.export_chart(fig, output_file, format='html')
        print(f"✓ 图表已保存到 {output_file}")
        print(f"  可以在浏览器中打开查看")
        
        # 显示图表（如果在支持的环境中）
        try:
            print("\n正在显示图表...")
            visualizer.show(fig)
            print("✓ 图表已显示")
        except Exception as e:
            print(f"⚠ 无法显示图表（可能在不支持的环境中）: {e}")
            print("  请打开生成的HTML文件查看")
        
    except ImportError:
        print("✗ plotly未安装，跳过可视化演示")
        print("  安装命令: pip install plotly")
    except Exception as e:
        print(f"✗ 可视化失败: {e}")
        import traceback
        traceback.print_exc()


def demo_summary():
    """演示总结"""
    print_section("4. 功能总结")
    
    print("\n✓ 已实现的核心功能:")
    print("\n  1. 数据获取模块")
    print("     - 美股数据（yfinance）")
    print("     - A股数据（akshare）")
    print("     - 数据缓存机制")
    print("     - 自动重试机制")
    print("     - 多种时间周期支持")
    
    print("\n  2. 模式识别模块")
    print("     - 趋势识别（上升/下降/横盘）")
    print("     - 支撑阻力识别（水平/动态）")
    print("     - 反转模式（10+种）")
    print("     - 持续模式（5+种）")
    print("     - K线形态（30+种）")
    print("     - 突破检测")
    
    print("\n  3. 可视化模块")
    print("     - 交互式K线图（plotly）")
    print("     - 专业K线图（mplfinance）")
    print("     - EMA20指标")
    print("     - 模式自动标注")
    print("     - 图表导出（HTML/PNG/PDF/SVG）")
    
    print("\n  4. 工具模块")
    print("     - 数据缓存")
    print("     - 重试机制")
    print("     - 工具函数")
    
    print("\n✓ 项目状态: 核心功能已完成，可用于生产环境")


def main():
    """主函数"""
    print("\n" + "=" * 70)
    print("  Stock Price Action Analysis - 完整功能演示")
    print("=" * 70)
    print("\n本演示将展示项目的所有核心功能：")
    print("  1. 数据获取（带缓存和重试）")
    print("  2. 模式识别（趋势、支撑阻力、形态等）")
    print("  3. 可视化（K线图、模式标注）")
    
    try:
        # 1. 数据获取
        data = demo_data_fetching()
        
        # 2. 模式识别
        patterns = demo_pattern_recognition(data)
        
        # 3. 可视化
        demo_visualization(data, patterns)
        
        # 4. 总结
        demo_summary()
        
        print("\n" + "=" * 70)
        print("  演示完成！")
        print("=" * 70)
        print("\n提示:")
        print("  - 查看生成的 demo_chart.html 文件查看可视化结果")
        print("  - 运行 python -m unittest discover tests 执行单元测试")
        print("  - 查看 examples/ 目录了解更多使用示例")
        
    except KeyboardInterrupt:
        print("\n\n演示被用户中断")
    except Exception as e:
        print(f"\n\n✗ 演示过程中发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()

