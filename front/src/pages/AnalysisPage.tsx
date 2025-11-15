import { useState, useEffect } from 'react';
import { PriceActionChart } from '../components/PriceActionChart';
import { Card } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { TrendingUp } from 'lucide-react';
import { Input } from '../components/ui/input';
// @ts-ignore
import { Label } from '../components/ui/label';

interface AnalysisData {
  data: Array<{
    time: string;
    open: number;
    high: number;
    low: number;
    close: number;
    volume: number;
  }>;
  patterns: {
    reversal_patterns: any[];
    continuation_patterns: any[];
    candlestick_patterns: any[];
    breakouts: any[];
  };
  support_resistance: {
    support: Array<{ price: number; strength: number }>;
    resistance: Array<{ price: number; strength: number }>;
  };
  trend?: {
    trend: string;
    strength: number;
  };
}

export default function AnalysisPage() {
  const [symbol, setSymbol] = useState('BABA');
  const [startDate, setStartDate] = useState('2024-10-01');
  const [endDate, setEndDate] = useState('2024-11-15');
  const [interval, setInterval] = useState('1d');
  const [loading, setLoading] = useState(false);
  const [analysisData, setAnalysisData] = useState<AnalysisData | null>(null);
  const [error, setError] = useState<string | null>(null);

  const fetchAnalysis = async () => {
    setLoading(true);
    setError(null);
    
    try {
      // 调用后端API获取数据
      // 注意：需要先启动后端服务或配置API地址
      const response = await fetch('http://localhost:5000/api/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          symbol,
          start_date: startDate,
          end_date: endDate,
          interval,
        }),
      });

      if (!response.ok) {
        throw new Error('分析失败，请确保后端服务已启动');
      }

      const data = await response.json();
      setAnalysisData(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : '未知错误');
      console.error('分析错误:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    // 可以在这里自动加载一次
    // fetchAnalysis();
  }, []);

  const intervalMap: Record<string, string> = {
    '1m': '1分钟',
    '3m': '3分钟',
    '5m': '5分钟',
    '15m': '15分钟',
    '30m': '30分钟',
    '60m': '60分钟',
    '1h': '1小时',
    '1d': '日线',
    '1wk': '周线',
    '1mo': '月线',
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-slate-100 p-6">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between flex-wrap gap-4">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-emerald-500/20 rounded-lg">
              <TrendingUp className="w-6 h-6 text-emerald-600" />
            </div>
            <div>
              <h1 className="text-2xl font-semibold text-slate-900">K线图价格行为分析</h1>
              <p className="text-sm text-slate-600">Price Action Pattern Recognition</p>
            </div>
          </div>

          {/* 输入表单 */}
          <div className="flex items-end gap-3 flex-wrap">
            <div className="space-y-1">
              <Label htmlFor="symbol" className="text-xs text-slate-600">股票代码</Label>
              <Input
                id="symbol"
                value={symbol}
                onChange={(e) => setSymbol(e.target.value)}
                placeholder="BABA"
                className="w-24"
              />
            </div>
            <div className="space-y-1">
              <Label htmlFor="startDate" className="text-xs text-slate-600">开始日期</Label>
              <Input
                id="startDate"
                type="date"
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
                className="w-36"
              />
            </div>
            <div className="space-y-1">
              <Label htmlFor="endDate" className="text-xs text-slate-600">结束日期</Label>
              <Input
                id="endDate"
                type="date"
                value={endDate}
                onChange={(e) => setEndDate(e.target.value)}
                className="w-36"
              />
            </div>
            <div className="space-y-1">
              <Label htmlFor="interval" className="text-xs text-slate-600">周期</Label>
              <select
                id="interval"
                value={interval}
                onChange={(e) => setInterval(e.target.value)}
                className="w-24 h-10 px-3 rounded-md border border-slate-300 bg-white text-sm"
              >
                <option value="1d">日线</option>
                <option value="1m">1分钟</option>
                <option value="3m">3分钟</option>
                <option value="5m">5分钟</option>
                <option value="15m">15分钟</option>
                <option value="30m">30分钟</option>
                <option value="1h">1小时</option>
                <option value="1wk">周线</option>
                <option value="1mo">月线</option>
              </select>
            </div>
            <Button
              onClick={fetchAnalysis}
              disabled={loading}
              className="bg-emerald-500 hover:bg-emerald-600 text-white"
            >
              {loading ? '分析中...' : '开始分析'}
            </Button>
          </div>
        </div>

        {/* 错误提示 */}
        {error && (
          <Card className="bg-red-50 border-red-200 p-4">
            <p className="text-red-600 text-sm">{error}</p>
          </Card>
        )}

        {/* 分析结果统计 */}
        {analysisData && (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <Card className="bg-white border border-slate-200 p-4">
              <p className="text-xs text-slate-600 mb-1">趋势</p>
              <p className="text-lg font-semibold text-slate-900">
                {analysisData.trend?.trend === 'up' ? '上升' : 
                 analysisData.trend?.trend === 'down' ? '下降' : '横盘'}
              </p>
              <p className="text-xs text-slate-500">
                强度: {(analysisData.trend?.strength || 0).toFixed(2)}
              </p>
            </Card>
            <Card className="bg-white border border-slate-200 p-4">
              <p className="text-xs text-slate-600 mb-1">反转模式</p>
              <p className="text-lg font-semibold text-slate-900">
                {analysisData.patterns.reversal_patterns.length}
              </p>
            </Card>
            <Card className="bg-white border border-slate-200 p-4">
              <p className="text-xs text-slate-600 mb-1">持续模式</p>
              <p className="text-lg font-semibold text-slate-900">
                {analysisData.patterns.continuation_patterns.length}
              </p>
            </Card>
            <Card className="bg-white border border-slate-200 p-4">
              <p className="text-xs text-slate-600 mb-1">K线形态</p>
              <p className="text-lg font-semibold text-slate-900">
                {analysisData.patterns.candlestick_patterns.length}
              </p>
            </Card>
          </div>
        )}

        {/* 图表 */}
        {analysisData ? (
          <Card className="bg-white border border-slate-200 p-6">
            <PriceActionChart
              data={analysisData}
              symbol={symbol}
              title={`${symbol} 价格行为分析 (${startDate} 至 ${endDate}, ${intervalMap[interval] || interval})`}
            />
          </Card>
        ) : (
          <Card className="bg-white border border-slate-200 p-12">
            <div className="text-center text-slate-500">
              <TrendingUp className="w-12 h-12 mx-auto mb-4 text-slate-300" />
              <p>请输入参数并点击"开始分析"查看图表</p>
            </div>
          </Card>
        )}

        {/* 图例说明 */}
        <Card className="bg-white border border-slate-200 p-4">
          <h3 className="text-slate-900 font-medium mb-3">价格行为模式说明</h3>
          <div className="grid grid-cols-2 md:grid-cols-5 gap-4 text-sm">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 bg-emerald-500 rounded"></div>
              <span className="text-slate-700">看涨模式</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 bg-rose-500 rounded"></div>
              <span className="text-slate-700">看跌模式</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 bg-amber-500 rounded"></div>
              <span className="text-slate-700">中性/反转</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 bg-cyan-500 rounded"></div>
              <span className="text-slate-700">趋势/通道</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 bg-violet-500 rounded"></div>
              <span className="text-slate-700">突破信号</span>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
}

