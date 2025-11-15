"""
不依赖外部API的演示
使用模拟数据展示模式识别和可视化功能
"""

import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.pattern_recognition import PatternRecognizer
from src.visualization import ChartVisualizer


def generate_sample_data(days=90):
    """生成模拟的股票数据"""
    dates = pd.date_range(start=datetime.now() - timedelta(days=days), periods=days, freq='D')
    
    # 生成价格序列（带趋势和波动）
    base_price = 100
    trend = np.linspace(0, 20, days)  # 上升趋势
    noise = np.random.randn(days) * 3  # 随机波动
    prices = base_price + trend + noise
    
    # 生成OHLC数据
    data = pd.DataFrame(index=dates)
    data['Close'] = prices
    data['Open'] = prices + np.random.randn(days) * 0.5
    data['High'] = data[['Open', 'Close']].max(axis=1) + abs(np.random.randn(days) * 1)
    data['Low'] = data[['Open', 'Close']].min(axis=1) - abs(np.random.randn(days) * 1)
    data['Volume'] = np.random.randint(1000000, 5000000, days)
    
    # 确保High >= max(Open, Close) 和 Low <= min(Open, Close)
    data['High'] = data[['High', 'Open', 'Close']].max(axis=1)
    data['Low'] = data[['Low', 'Open', 'Close']].min(axis=1)
    
    return data


def demo_pattern_recognition_only():
    """仅演示模式识别功能（不依赖外部API）"""
    print("\n" + "=" * 70)
    print("  Stock Price Action Analysis - 模式识别演示")
    print("=" * 70)
    
    print("\n生成模拟股票数据...")
    data = generate_sample_data(days=90)
    print(f"✓ 生成了 {len(data)} 天的模拟数据")
    print(f"  价格范围: ${data['Low'].min():.2f} - ${data['High'].max():.2f}")
    
    print("\n" + "-" * 70)
    print("开始模式识别分析...")
    print("-" * 70)
    
    try:
        recognizer = PatternRecognizer()
        patterns = recognizer.analyze(data, lookback=90)
        
        # 趋势分析
        trend = patterns['trend']
        print(f"\n✓ 趋势分析:")
        print(f"  当前趋势: {trend['trend']}")
        print(f"  趋势强度: {trend['strength']:.2f}")
        print(f"  更高高点: {trend['higher_highs']}")
        print(f"  更高低点: {trend['higher_lows']}")
        print(f"  更低高点: {trend['lower_highs']}")
        print(f"  更低低点: {trend['lower_lows']}")
        print(f"  趋势线数量: {len(trend['trend_lines'])}")
        
        # 支撑阻力
        sr = patterns['support_resistance']
        print(f"\n✓ 支撑阻力分析:")
        print(f"  支撑位数量: {len(sr['support'])}")
        if sr['support']:
            for i, s in enumerate(sr['support'][:3], 1):
                print(f"    {i}. ${s['price']:.2f} (强度: {s['strength']:.2f}, 触及: {s['touches']}次)")
        print(f"  阻力位数量: {len(sr['resistance'])}")
        if sr['resistance']:
            for i, r in enumerate(sr['resistance'][:3], 1):
                print(f"    {i}. ${r['price']:.2f} (强度: {r['strength']:.2f}, 触及: {r['touches']}次)")
        
        # 反转模式
        reversal = patterns['reversal_patterns']
        print(f"\n✓ 反转模式:")
        print(f"  检测到 {len(reversal)} 个反转模式")
        if reversal:
            for i, pattern in enumerate(reversal[:5], 1):
                print(f"    {i}. {pattern['pattern']} ({pattern['direction']}, 置信度: {pattern['confidence']:.2f})")
        
        # 持续模式
        continuation = patterns['continuation_patterns']
        print(f"\n✓ 持续模式:")
        print(f"  检测到 {len(continuation)} 个持续模式")
        if continuation:
            for i, pattern in enumerate(continuation[:5], 1):
                print(f"    {i}. {pattern['pattern']} ({pattern['direction']}, 置信度: {pattern['confidence']:.2f})")
        
        # K线形态
        candlestick = patterns['candlestick_patterns']
        print(f"\n✓ K线形态:")
        print(f"  检测到 {len(candlestick)} 个K线形态")
        if candlestick:
            pattern_types = {}
            for pattern in candlestick:
                ptype = pattern['pattern']
                pattern_types[ptype] = pattern_types.get(ptype, 0) + 1
            
            print("  形态分布（前10）:")
            for ptype, count in sorted(pattern_types.items(), key=lambda x: x[1], reverse=True)[:10]:
                print(f"    - {ptype}: {count} 次")
        
        # 突破
        breakouts = patterns['breakouts']
        print(f"\n✓ 突破检测:")
        print(f"  检测到 {len(breakouts)} 个突破")
        if breakouts:
            for i, breakout in enumerate(breakouts[:5], 1):
                print(f"    {i}. {breakout['type']} ({breakout['direction']}, 置信度: {breakout['confidence']:.2f})")
        
        # 可视化
        print("\n" + "-" * 70)
        print("生成可视化图表...")
        print("-" * 70)
        
        try:
            visualizer = ChartVisualizer(backend='plotly')
            fig = visualizer.plot_candlestick(
                data,
                title="模拟股票数据 - 模式识别分析",
                patterns=patterns,
                show_volume=True,
                show_ema20=True
            )
            
            output_file = "demo_pattern_recognition.html"
            visualizer.export_chart(fig, output_file, format='html')
            print(f"✓ 图表已保存到 {output_file}")
            print(f"  可以在浏览器中打开查看")
            
        except ImportError:
            print("⚠ plotly未安装，跳过可视化")
            print("  安装命令: pip install plotly")
        except Exception as e:
            print(f"⚠ 可视化失败: {e}")
        
        print("\n" + "=" * 70)
        print("  演示完成！")
        print("=" * 70)
        
    except Exception as e:
        print(f"✗ 模式识别失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    demo_pattern_recognition_only()

