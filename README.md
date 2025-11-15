# Stock Price Action Analysis

基于Al Brooks价格行为理论的股票K线数据分析和可视化系统。

## 功能特性

- 📊 支持美股和A股实时/历史K线数据获取
- ⏱️ 支持多种时间周期（1分钟、3分钟、5分钟等）
- 🔍 价格行为模式自动识别（趋势、支撑阻力、反转模式等）
- 📈 交互式K线图可视化
- 🎯 模式标注和可视化展示

## 技术方案

详细的技术方案请参考 [TECHNICAL_PLAN.md](./TECHNICAL_PLAN.md)

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 基础使用

```python
from datetime import datetime, timedelta
from src.data_provider import USStockDataProvider, CNStockDataProvider

# 美股数据获取
us_provider = USStockDataProvider()
df = us_provider.get_historical_data(
    symbol='AAPL',
    start_date=datetime.now() - timedelta(days=30),
    interval='1d'
)
print(df.head())

# A股数据获取
cn_provider = CNStockDataProvider()
df = cn_provider.get_historical_data(
    symbol='000001',
    start_date=datetime.now() - timedelta(days=30),
    interval='1d'
)
print(df.head())
```

### 快速使用（推荐）

**命令行方式** - 直接运行主程序：

```bash
# 查看BABA在11月14日附近的数据
python main.py --symbol BABA --start-date 2024-10-01 --end-date 2024-11-15

# 查看其他股票
python main.py --symbol AAPL --start-date 2024-10-01

# 查看A股
python main.py --symbol 000001 --market CN --start-date 2024-10-01

# 交互式模式（不提供参数）
python main.py
```

**命令行参数说明**：
- `--symbol, -s`: 股票代码（必需）
- `--start-date`: 开始日期（YYYY-MM-DD）
- `--end-date`: 结束日期（YYYY-MM-DD），默认今天
- `--interval, -i`: 时间周期（1m, 5m, 15m, 30m, 1h, 1d, 1wk），默认1d
- `--market, -m`: 市场类型（US/CN），默认US
- `--output, -o`: 输出文件名
- `--no-viz`: 不生成可视化图表

### 运行示例

```bash
# 运行基础示例
python examples/basic_usage.py

# 运行可视化示例
python examples/visualization_example.py

# 运行快速测试
python test_quick.py

# 运行单元测试
python -m pytest tests/
# 或
python -m unittest discover tests
```

### 使用方式

#### 方式1：命令行（最简单）

```bash
# 查看BABA在11月14日附近的数据
python main.py --symbol BABA --start-date 2024-10-01 --end-date 2024-11-15

# 交互式模式
python main.py
```

#### 方式2：Python代码

```python
from datetime import datetime, timedelta
from src.data_provider import USStockDataProvider
from src.pattern_recognition import PatternRecognizer
from src.visualization import ChartVisualizer

# 1. 获取数据（自动使用缓存和重试机制）
provider = USStockDataProvider(enable_cache=True, cache_ttl=3600)
data = provider.get_historical_data(
    symbol='AAPL',
    start_date=datetime.now() - timedelta(days=90),
    interval='1d'
)

# 2. 模式识别
recognizer = PatternRecognizer()
patterns = recognizer.analyze(data, lookback=90)

print(f"趋势: {patterns['trend']['trend']}")
print(f"支撑位: {len(patterns['support_resistance']['support'])} 个")
print(f"阻力位: {len(patterns['support_resistance']['resistance'])} 个")
print(f"反转模式: {len(patterns['reversal_patterns'])} 个")
print(f"K线形态: {len(patterns['candlestick_patterns'])} 个")

# 3. 可视化
visualizer = ChartVisualizer(backend='plotly')
fig = visualizer.plot_candlestick(
    data,
    title="AAPL 价格行为分析",
    patterns=patterns,
    show_volume=True,
    show_ema20=True
)

# 显示图表
visualizer.show(fig)

# 导出图表
visualizer.export_chart(fig, 'aapl_analysis.html', format='html')
```

## 功能特性详情

### 数据获取
- ✅ 美股数据（yfinance）
- ✅ A股数据（akshare）
- ✅ 多种时间周期（1m, 3m, 5m, 15m, 30m, 60m, 1h, 1d, 1wk, 1mo）
- ✅ 数据缓存（减少API调用）
- ✅ 自动重试机制（提高稳定性）

### 模式识别
- ✅ **趋势识别**: 上升趋势、下降趋势、横盘整理
- ✅ **支撑阻力**: 水平支撑/阻力、动态支撑/阻力（移动平均）
- ✅ **反转模式**: 双顶/双底、头肩顶/底、三重顶/底、楔形反转、圆顶/底、岛形反转
- ✅ **持续模式**: 旗形、三角整理、通道、矩形整理、杯柄形态
- ✅ **K线形态**: 30+种K线形态（Doji、Hammer、Engulfing、Harami、Morning Star等）
- ✅ **价格行为**: Reversal Bar、Key Reversal Bar、Exhaustion Bar、Pinocchio Bar等
- ✅ **突破检测**: 支撑/阻力突破、趋势线突破、形态突破

### 可视化
- ✅ 交互式K线图（plotly）
- ✅ 专业K线图（mplfinance）
- ✅ EMA20指标
- ✅ 模式自动标注
- ✅ 支撑阻力线标注
- ✅ 趋势线标注
- ✅ 图表导出（HTML、PNG、PDF、SVG）

## 测试

项目包含完整的单元测试：

```bash
# 运行所有测试
python -m pytest tests/

# 运行特定测试模块
python -m pytest tests/test_data_provider.py
python -m pytest tests/test_pattern_recognition.py
python -m pytest tests/test_visualization.py
```

## 项目状态

✅ **Phase 1 完成**: 数据获取模块
- [x] 美股数据获取（yfinance）
- [x] A股数据获取（akshare）
- [x] 支持多种时间周期
- [x] 数据缓存机制
- [x] 重试和错误处理机制
- [x] 基础工具函数

✅ **Phase 2 完成**: 价格行为模式识别
- [x] 趋势识别（上升、下降、横盘）
- [x] 支撑阻力识别（水平、动态）
- [x] 反转模式识别（双顶/双底、头肩、三重顶/底、楔形、圆顶/底、岛形反转等）
- [x] 持续模式识别（旗形、三角、通道、矩形、杯柄等）
- [x] K线形态识别（Doji、Hammer、Engulfing、Harami等30+种形态）
- [x] 突破检测
- [x] 模式置信度评分

✅ **Phase 3 完成**: 可视化模块
- [x] K线图绘制（plotly + mplfinance）
- [x] 模式标注功能
- [x] 交互式图表
- [x] EMA20指标显示
- [x] 图表导出功能（HTML、PNG、PDF、SVG）

✅ **Phase 4 完成**: 测试和文档
- [x] 单元测试套件
- [x] 示例代码
- [x] 文档完善

## 许可证

待定
