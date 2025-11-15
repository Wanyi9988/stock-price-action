# 前端使用说明

## 安装依赖

```bash
cd front
npm install
npm install react-plotly.js plotly.js
```

## 运行开发服务器

```bash
npm run dev
```

## 功能说明

### 主要组件

1. **AnalysisPage** (`src/pages/AnalysisPage.tsx`)
   - 主页面，包含输入表单和图表展示
   - 使用浅色背景（不是黑色）
   - 参考front文件夹的样式系统

2. **PriceActionChart** (`src/components/PriceActionChart.tsx`)
   - K线图组件，使用plotly.js
   - 支持所有模式标注功能：
     - 多bar模式：矩形框标注
     - 单bar模式：引导线标注
     - 支撑阻力线：浅灰色，半透明
     - EMA20显示
     - Hover信息显示模式定义和含义

## API接口

前端需要调用后端API获取分析数据。API格式：

```
POST /api/analyze
{
  "symbol": "BABA",
  "start_date": "2024-10-01",
  "end_date": "2024-11-15",
  "interval": "1d"
}

返回格式：
{
  "data": [
    {
      "time": "2024-10-01",
      "open": 100.0,
      "high": 105.0,
      "low": 99.0,
      "close": 103.0,
      "volume": 1000000
    }
  ],
  "patterns": {
    "reversal_patterns": [...],
    "continuation_patterns": [...],
    "candlestick_patterns": [...],
    "breakouts": [...]
  },
  "support_resistance": {
    "support": [...],
    "resistance": [...]
  },
  "trend": {
    "trend": "up",
    "strength": 0.8
  }
}
```

## 样式特点

- 使用Tailwind CSS
- 浅色背景（slate-50, blue-50渐变）
- 现代化的卡片设计
- 响应式布局
- 参考front文件夹的组件样式

