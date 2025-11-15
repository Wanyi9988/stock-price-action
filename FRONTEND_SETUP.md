# 前端独立版本使用说明

## 概述

已创建独立的前端代码，使用front文件夹的样式系统，结合所有现有功能需求。

## 文件结构

```
front/
├── src/
│   ├── components/
│   │   └── PriceActionChart.tsx    # 主图表组件（使用plotly.js）
│   ├── pages/
│   │   └── AnalysisPage.tsx        # 分析页面（输入表单+图表展示）
│   ├── api/
│   │   └── analyze.ts              # API接口封装
│   └── App.tsx                     # 主应用入口
├── api_server.py                   # 后端API服务器
└── README_FRONTEND.md             # 前端详细说明
```

## 安装和运行

### 1. 安装前端依赖

```bash
cd front
npm install
npm install react-plotly.js plotly.js
```

### 2. 安装后端依赖

```bash
pip install flask flask-cors
```

### 3. 启动后端API服务器

```bash
python api_server.py
```

后端将在 `http://localhost:5000` 启动

### 4. 启动前端开发服务器

```bash
cd front
npm run dev
```

前端将在 `http://localhost:5173` 启动（Vite默认端口）

## 功能特点

### 1. 样式系统
- ✅ 使用front文件夹的Tailwind CSS样式
- ✅ 浅色背景（不是黑色）
- ✅ 现代化的卡片设计
- ✅ 响应式布局

### 2. 图表功能
- ✅ K线图显示（红涨绿跌）
- ✅ EMA20指标
- ✅ 成交量显示
- ✅ 时间轴无gap（使用category类型）

### 3. 模式标注
- ✅ 多bar模式：矩形框标注
- ✅ 单bar模式：引导线标注
- ✅ 支撑阻力线：浅灰色，半透明
- ✅ Hover信息：显示模式定义和含义
- ✅ 颜色逻辑：看涨红色，看跌绿色

### 4. 用户界面
- ✅ 输入表单：股票代码、日期范围、周期
- ✅ 分析结果统计卡片
- ✅ 图例说明
- ✅ 加载状态和错误提示

## API接口

### POST /api/analyze

请求：
```json
{
  "symbol": "BABA",
  "start_date": "2024-10-01",
  "end_date": "2024-11-15",
  "interval": "1d",
  "market": "US"
}
```

响应：
```json
{
  "data": [...],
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

## 使用流程

1. 启动后端API服务器：`python api_server.py`
2. 启动前端开发服务器：`cd front && npm run dev`
3. 在浏览器中打开前端地址
4. 输入股票代码、日期范围、周期
5. 点击"开始分析"
6. 查看图表和模式标注

## 注意事项

- 确保后端服务已启动，前端才能获取数据
- 如果遇到CORS错误，检查flask-cors配置
- 时间轴使用category类型，避免非交易日的gap
- 所有模式标注都支持hover查看详细信息

