# 快速开始

## 1. 安装依赖

### 后端
```bash
pip install flask flask-cors
```

### 前端
```bash
cd front
npm install
npm install react-plotly.js plotly.js
```

## 2. 启动服务

### 启动后端API服务器
```bash
python api_server.py
```
后端将在 `http://localhost:5000` 启动

### 启动前端开发服务器
```bash
cd front
npm run dev
```
前端将在 `http://localhost:5173` 启动

## 3. 使用

1. 打开浏览器访问前端地址
2. 输入股票代码（如：BABA）
3. 选择日期范围和周期
4. 点击"开始分析"
5. 查看图表和模式标注

## 功能特点

✅ 使用front文件夹的样式系统（浅色背景）
✅ 多bar模式：矩形框标注
✅ 单bar模式：引导线标注
✅ 支撑阻力线：浅灰色，半透明
✅ Hover信息：显示模式定义和含义
✅ 时间轴无gap
✅ 颜色逻辑：看涨红色，看跌绿色

