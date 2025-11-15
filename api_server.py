"""
后端API服务器
提供RESTful API接口供前端调用
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from datetime import datetime
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import get_stock_data, analyze_patterns

app = Flask(__name__)
CORS(app)  # 允许跨域请求


@app.route('/api/analyze', methods=['POST'])
def analyze():
    """分析股票价格行为"""
    try:
        data = request.json
        symbol = data.get('symbol')
        start_date_str = data.get('start_date')
        end_date_str = data.get('end_date')
        interval = data.get('interval', '1d')
        market = data.get('market', 'US')
        
        if not symbol or not start_date_str or not end_date_str:
            return jsonify({'error': '缺少必要参数'}), 400
        
        # 解析日期
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d')
        
        # 获取数据
        stock_data, provider = get_stock_data(symbol, start_date, end_date, interval, market)
        
        if stock_data is None or stock_data.empty:
            return jsonify({'error': '无法获取股票数据'}), 404
        
        # 分析模式
        patterns = analyze_patterns(stock_data)
        
        if patterns is None:
            return jsonify({'error': '模式识别失败'}), 500
        
        # 转换数据格式
        result = {
            'data': [
                {
                    'time': idx.strftime('%Y-%m-%d') if hasattr(idx, 'strftime') else str(idx),
                    'open': float(row['Open']),
                    'high': float(row['High']),
                    'low': float(row['Low']),
                    'close': float(row['Close']),
                    'volume': float(row.get('Volume', 0)),
                }
                for idx, row in stock_data.iterrows()
            ],
            'patterns': {
                'reversal_patterns': patterns.get('reversal_patterns', []),
                'continuation_patterns': patterns.get('continuation_patterns', []),
                'candlestick_patterns': patterns.get('candlestick_patterns', []),
                'breakouts': patterns.get('breakouts', []),
            },
            'support_resistance': patterns.get('support_resistance', {
                'support': [],
                'resistance': [],
            }),
            'trend': patterns.get('trend', {
                'trend': 'neutral',
                'strength': 0,
            }),
        }
        
        # 转换日期格式
        for pattern_list in result['patterns'].values():
            for pattern in pattern_list:
                if 'start_date' in pattern and hasattr(pattern['start_date'], 'strftime'):
                    pattern['start_date'] = pattern['start_date'].strftime('%Y-%m-%d')
                if 'end_date' in pattern and hasattr(pattern.get('end_date'), 'strftime'):
                    pattern['end_date'] = pattern['end_date'].strftime('%Y-%m-%d')
                if 'date' in pattern and hasattr(pattern.get('date'), 'strftime'):
                    pattern['date'] = pattern['date'].strftime('%Y-%m-%d')
        
        return jsonify(result)
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/health', methods=['GET'])
def health():
    """健康检查"""
    return jsonify({'status': 'ok'})


if __name__ == '__main__':
    print("=" * 70)
    print("  Stock Price Action Analysis - API Server")
    print("=" * 70)
    print("\nAPI服务器启动中...")
    print("后端API地址: http://localhost:5000")
    print("\nAPI端点:")
    print("  POST /api/analyze - 分析股票价格行为")
    print("  GET  /api/health  - 健康检查")
    print("\n注意：前端需要配置API地址为 http://localhost:5000")
    print("\n" + "=" * 70 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)

