#!/usr/bin/env python3
"""
Stock Price Action Analysis - 主程序
命令行接口，支持通过参数或交互式输入查看股票K线图和模式识别
"""

import sys
import argparse
from datetime import datetime, timedelta
from pathlib import Path

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.data_provider import USStockDataProvider, CNStockDataProvider
from src.pattern_recognition import PatternRecognizer
from src.visualization import ChartVisualizer


def parse_date(date_str):
    """解析日期字符串"""
    try:
        return datetime.strptime(date_str, '%Y-%m-%d')
    except ValueError:
        try:
            return datetime.strptime(date_str, '%Y%m%d')
        except ValueError:
            raise argparse.ArgumentTypeError(f"无效的日期格式: {date_str}，请使用 YYYY-MM-DD 或 YYYYMMDD")


def get_stock_data(symbol, start_date, end_date, interval, market='US'):
    """获取股票数据"""
    print(f"\n正在获取 {symbol} 的数据...")
    print(f"  市场: {market}")
    print(f"  日期范围: {start_date.date()} 到 {end_date.date()}")
    print(f"  周期: {interval}")
    
    try:
        if market.upper() == 'US':
            provider = USStockDataProvider(enable_cache=True, cache_ttl=3600)
        else:
            provider = CNStockDataProvider(enable_cache=True, cache_ttl=3600)
        
        data = provider.get_historical_data(
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            interval=interval
        )
        
        print(f"✓ 成功获取 {len(data)} 条数据")
        print(f"  价格范围: ${data['Low'].min():.2f} - ${data['High'].max():.2f}")
        print(f"  最新收盘价: ${data['Close'].iloc[-1]:.2f}")
        
        return data, provider
        
    except Exception as e:
        print(f"✗ 数据获取失败: {e}")
        return None, None


def analyze_patterns(data, lookback=None):
    """分析价格行为模式"""
    print("\n正在分析价格行为模式...")
    
    try:
        recognizer = PatternRecognizer()
        patterns = recognizer.analyze(data, lookback=lookback)
        
        # 打印分析结果
        trend = patterns['trend']
        print(f"\n✓ 趋势分析:")
        print(f"  当前趋势: {trend['trend']}")
        print(f"  趋势强度: {trend['strength']:.2f}")
        
        sr = patterns['support_resistance']
        print(f"\n✓ 支撑阻力:")
        print(f"  支撑位: {len(sr['support'])} 个")
        if sr['support']:
            print(f"    最强支撑: ${sr['support'][0]['price']:.2f}")
        print(f"  阻力位: {len(sr['resistance'])} 个")
        if sr['resistance']:
            print(f"    最强阻力: ${sr['resistance'][0]['price']:.2f}")
        
        print(f"\n✓ 模式识别:")
        print(f"  反转模式: {len(patterns['reversal_patterns'])} 个")
        print(f"  持续模式: {len(patterns['continuation_patterns'])} 个")
        print(f"  K线形态: {len(patterns['candlestick_patterns'])} 个")
        print(f"  突破: {len(patterns['breakouts'])} 个")
        
        return patterns
        
    except Exception as e:
        print(f"✗ 模式识别失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def visualize(data, patterns, symbol, output_file=None, start_date=None, end_date=None, interval='1d'):
    """可视化K线图和模式"""
    print("\n正在生成K线图...")
    
    try:
        visualizer = ChartVisualizer(backend='plotly')
        
        # 构建标题，包含时间范围和周期
        title = f"{symbol} 价格行为分析"
        if start_date and end_date:
            start_str = start_date.strftime('%Y-%m-%d')
            end_str = end_date.strftime('%Y-%m-%d')
            interval_map = {
                '1m': '1分钟', '3m': '3分钟', '5m': '5分钟', '15m': '15分钟',
                '30m': '30分钟', '60m': '60分钟', '1h': '1小时',
                '1d': '日线', '1wk': '周线', '1mo': '月线'
            }
            interval_name = interval_map.get(interval, interval)
            title = f"{symbol} 价格行为分析 ({start_str} 至 {end_str}, {interval_name})"
        
        fig = visualizer.plot_candlestick(
            data,
            title=title,
            patterns=patterns,
            show_volume=True,
            show_ema20=True
        )
        
        if output_file is None:
            output_file = f"{symbol}_{datetime.now().strftime('%Y%m%d')}.html"
        
        visualizer.export_chart(fig, output_file, format='html')
        print(f"✓ 图表已保存到: {output_file}")
        
        # 尝试显示图表
        try:
            print("正在打开图表...")
            visualizer.show(fig)
        except Exception:
            print(f"  请在浏览器中打开 {output_file} 查看图表")
        
        return output_file
        
    except ImportError:
        print("✗ plotly未安装，无法生成图表")
        print("  安装命令: pip install plotly")
        return None
    except Exception as e:
        print(f"✗ 可视化失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def interactive_mode():
    """交互式模式"""
    print("\n" + "=" * 70)
    print("  Stock Price Action Analysis - 交互式模式")
    print("=" * 70)
    
    # 选择市场
    print("\n请选择市场:")
    print("  1. 美股 (US)")
    print("  2. A股 (CN)")
    market_choice = input("请输入选择 (1/2，默认1): ").strip() or "1"
    market = 'US' if market_choice == '1' else 'CN'
    
    # 输入股票代码
    symbol = input(f"\n请输入股票代码 (默认: BABA): ").strip() or "BABA"
    
    # 输入日期
    today = datetime.now()
    default_start = (today - timedelta(days=90)).strftime('%Y-%m-%d')
    start_date_str = input(f"请输入开始日期 (YYYY-MM-DD，默认: {default_start}): ").strip() or default_start
    
    # 检查是否有特定日期需求（11月14日）
    if '11-14' in start_date_str or '1114' in start_date_str:
        target_date = datetime(2024, 11, 14)
        start_date = target_date - timedelta(days=60)
        end_date = target_date + timedelta(days=1)
        print(f"\n检测到11月14日，将获取 {start_date.date()} 到 {end_date.date()} 的数据")
    else:
        try:
            start_date = parse_date(start_date_str)
        except:
            start_date = datetime.strptime(default_start, '%Y-%m-%d')
        
        end_date_str = input(f"请输入结束日期 (YYYY-MM-DD，默认: {today.strftime('%Y-%m-%d')}): ").strip()
        if end_date_str:
            try:
                end_date = parse_date(end_date_str)
            except:
                end_date = today
        else:
            end_date = today
    
    # 选择周期
    print("\n请选择时间周期:")
    print("  1. 1分钟 (1m)")
    print("  2. 5分钟 (5m)")
    print("  3. 15分钟 (15m)")
    print("  4. 30分钟 (30m)")
    print("  5. 1小时 (1h)")
    print("  6. 日线 (1d) - 推荐")
    print("  7. 周线 (1wk)")
    interval_choice = input("请输入选择 (1-7，默认6): ").strip() or "6"
    interval_map = {
        '1': '1m', '2': '5m', '3': '15m', '4': '30m',
        '5': '1h', '6': '1d', '7': '1wk'
    }
    interval = interval_map.get(interval_choice, '1d')
    
    return symbol, start_date, end_date, interval, market


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='Stock Price Action Analysis - 股票价格行为分析工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 查看BABA在11月14日附近的数据
  python main.py --symbol BABA --start-date 2024-10-01 --end-date 2024-11-15
  
  # 交互式模式
  python main.py
  
  # 查看A股
  python main.py --symbol 000001 --market CN --start-date 2024-10-01
        """
    )
    
    parser.add_argument('--symbol', '-s', type=str, help='股票代码 (如: BABA, AAPL, 000001)')
    parser.add_argument('--start-date', type=parse_date, help='开始日期 (YYYY-MM-DD)')
    parser.add_argument('--end-date', type=parse_date, help='结束日期 (YYYY-MM-DD)，默认今天')
    parser.add_argument('--interval', '-i', type=str, default='1d',
                       choices=['1m', '3m', '5m', '15m', '30m', '60m', '1h', '1d', '1wk', '1mo'],
                       help='时间周期，默认1d')
    parser.add_argument('--market', '-m', type=str, default='US', choices=['US', 'CN'],
                       help='市场类型，默认US')
    parser.add_argument('--lookback', type=int, help='模式识别回看周期，默认使用全部数据')
    parser.add_argument('--output', '-o', type=str, help='输出文件名')
    parser.add_argument('--no-viz', action='store_true', help='不生成可视化图表')
    
    args = parser.parse_args()
    
    # 如果没有提供参数，进入交互式模式
    if not args.symbol:
        symbol, start_date, end_date, interval, market = interactive_mode()
    else:
        symbol = args.symbol
        market = args.market
        
        if args.start_date:
            start_date = args.start_date
        else:
            # 如果指定了11月14日，自动设置日期范围
            if '11-14' in str(args.end_date) or args.end_date is None:
                target_date = datetime(2024, 11, 14)
                start_date = target_date - timedelta(days=60)
                end_date = target_date + timedelta(days=1)
            else:
                start_date = datetime.now() - timedelta(days=90)
        
        if args.end_date:
            end_date = args.end_date
        else:
            end_date = datetime.now()
        
        interval = args.interval
    
    # 获取数据
    data, provider = get_stock_data(symbol, start_date, end_date, interval, market)
    
    if data is None or data.empty:
        print("\n✗ 无法获取数据，程序退出")
        sys.exit(1)
    
    # 分析模式
    patterns = analyze_patterns(data, lookback=args.lookback)
    
    if patterns is None:
        print("\n⚠ 模式识别失败，但数据已获取")
    
    # 可视化
    if not args.no_viz:
        output_file = visualize(data, patterns, symbol, args.output, start_date, end_date, interval)
        if output_file:
            print(f"\n✓ 分析完成！图表已保存到: {output_file}")
    else:
        print("\n✓ 分析完成！（未生成图表）")
    
    print("\n" + "=" * 70)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n✗ 程序执行出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

