import { useMemo, useRef, useEffect, useState } from 'react';
// @ts-ignore - plotly.js types may not be available
import Plot from 'react-plotly.js';
import { Card } from './ui/card';
import { TrendingUp } from 'lucide-react';
import { patternDefinitions } from '../data/patterns';

interface CandleData {
  time: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

interface Pattern {
  pattern: string;
  start_date?: string;
  end_date?: string;
  date?: string;
  direction: 'bullish' | 'bearish' | 'neutral';
  confidence: number;
  details?: any;
}

interface SupportResistance {
  support: Array<{ price: number; strength: number }>;
  resistance: Array<{ price: number; strength: number }>;
}

interface AnalysisData {
  data: CandleData[];
  patterns: {
    reversal_patterns: Pattern[];
    continuation_patterns: Pattern[];
    candlestick_patterns: Pattern[];
    breakouts: Pattern[];
  };
  support_resistance: SupportResistance;
  trend?: {
    trend: string;
    strength: number;
  };
}

interface PriceActionChartProps {
  data: AnalysisData;
  symbol: string;
  title?: string;
}

export function PriceActionChart({ data, symbol, title }: PriceActionChartProps) {
  const chartRef = useRef<HTMLDivElement>(null);
  const [chartDimensions, setChartDimensions] = useState({ width: 1200, height: 800 });

  useEffect(() => {
    const updateDimensions = () => {
      if (chartRef.current) {
        const { width } = chartRef.current.getBoundingClientRect();
        setChartDimensions({ width: Math.max(width - 64, 800), height: 800 });
      }
    };

    updateDimensions();
    window.addEventListener('resize', updateDimensions);
    return () => window.removeEventListener('resize', updateDimensions);
  }, []);

  const plotlyData = useMemo(() => {
    if (!data || !data.data || data.data.length === 0) return null;

    const candleData = data.data;
    const times = candleData.map(d => d.time);
    
    // 计算EMA20
    const calculateEMA20 = (closes: number[]) => {
      const period = 20;
      const ema: number[] = [];
      let sum = 0;
      
      for (let i = 0; i < closes.length; i++) {
        if (i < period) {
          sum += closes[i];
          ema.push(sum / (i + 1));
        } else {
          const multiplier = 2 / (period + 1);
          ema.push((closes[i] - ema[i - 1]) * multiplier + ema[i - 1]);
        }
      }
      return ema;
    };
    
    const closes = candleData.map(d => d.close);
    const ema20 = calculateEMA20(closes);

    // K线图
    const candlestick = {
      x: times,
      open: candleData.map(d => d.open),
      high: candleData.map(d => d.high),
      low: candleData.map(d => d.low),
      close: candleData.map(d => d.close),
      type: 'candlestick',
      name: 'K线',
      increasing: { line: { color: '#ef4444' }, fillcolor: '#ef4444' },
      decreasing: { line: { color: '#10b981' }, fillcolor: '#10b981' },
      xaxis: 'x',
      yaxis: 'y',
    };

    // EMA20
    const ema20Trace = {
      x: times,
      y: ema20,
      type: 'scatter',
      mode: 'lines',
      name: 'EMA20',
      line: { color: '#f97316', width: 2 },
      xaxis: 'x',
      yaxis: 'y',
      hovertemplate: 'EMA20: %{y:.2f}<extra></extra>',
    };

    // 成交量
    const volumeColors = candleData.map(d => d.close >= d.open ? '#ef4444' : '#10b981');
    const volumeTrace = {
      x: times,
      y: candleData.map(d => d.volume),
      type: 'bar',
      name: '成交量',
      marker: { color: volumeColors, opacity: 0.5 },
      xaxis: 'x2',
      yaxis: 'y2',
    };

    // 支撑阻力线
    const supportResistanceTraces: any[] = [];
    if (data.support_resistance) {
      data.support_resistance.support.forEach((sr, idx) => {
        supportResistanceTraces.push({
          x: [times[0], times[times.length - 1]],
          y: [sr.price, sr.price],
          type: 'scatter',
          mode: 'lines',
          name: `支撑 ${sr.price.toFixed(2)}`,
          line: { color: 'lightgray', width: 1, dash: 'dash' },
          opacity: 0.3 + sr.strength * 0.2,
          showlegend: false,
          hoverinfo: 'skip',
          xaxis: 'x',
          yaxis: 'y',
        });
      });

      data.support_resistance.resistance.forEach((sr, idx) => {
        supportResistanceTraces.push({
          x: [times[0], times[times.length - 1]],
          y: [sr.price, sr.price],
          type: 'scatter',
          mode: 'lines',
          name: `阻力 ${sr.price.toFixed(2)}`,
          line: { color: 'lightgray', width: 1, dash: 'dash' },
          opacity: 0.3 + sr.strength * 0.2,
          showlegend: false,
          hoverinfo: 'skip',
          xaxis: 'x',
          yaxis: 'y',
        });
      });
    }

    // 模式标注
    const patternTraces: any[] = [];
    
    // 反转模式 - 多bar用矩形框
    data.patterns.reversal_patterns.forEach((pattern) => {
      const patternInfo = patternDefinitions[pattern.pattern as keyof typeof patternDefinitions];
      if (!patternInfo) return;

      const startDate = pattern.start_date || pattern.date;
      const endDate = pattern.end_date || pattern.date;
      
      if (!startDate) return;

      const startIdx = times.indexOf(startDate);
      const endIdx = endDate ? times.indexOf(endDate) : startIdx;

      if (startIdx === -1) return;

      const isMultiBar = endDate && endDate !== startDate && endIdx !== -1;

      if (isMultiBar) {
        // 多bar模式：矩形框
        const patternData = candleData.slice(startIdx, endIdx + 1);
        const rectHigh = Math.max(...patternData.map(d => d.high));
        const rectLow = Math.min(...patternData.map(d => d.low));

        const color = pattern.direction === 'bullish' ? '#ef4444' : 
                     pattern.direction === 'bearish' ? '#10b981' : '#f59e0b';
        const borderColor = pattern.direction === 'bullish' ? '#dc2626' : 
                           pattern.direction === 'bearish' ? '#059669' : '#d97706';

        // 矩形框
        const patternDates = times.slice(startIdx, endIdx + 1);
        const reversedDates = [...patternDates].reverse();
        const xRect = [...patternDates, ...reversedDates];
        const yRect = [...Array(patternDates.length).fill(rectHigh), ...Array(reversedDates.length).fill(rectLow)];

        patternTraces.push({
          x: xRect,
          y: yRect,
          type: 'scatter',
          mode: 'lines',
          fill: 'toself',
          fillcolor: color.replace('#', 'rgba(').replace(/(..)(..)(..)/, (_, r, g, b) => 
            `${parseInt(r, 16)}, ${parseInt(g, 16)}, ${parseInt(b, 16)}, 0.1)`
          ),
          line: { color: borderColor, width: 2 },
          name: patternInfo.name,
          showlegend: false,
          hoverinfo: 'text',
          hovertext: `<b>${patternInfo.name}</b><br>定义: ${patternInfo.description}<br>含义: ${patternInfo.analysis}<br>置信度: ${(pattern.confidence * 100).toFixed(1)}%`,
          xaxis: 'x',
          yaxis: 'y',
        });

        // 文本标注
        const textX = patternDates[patternDates.length - 1];
        const priceRange = Math.max(...candleData.map(d => d.high)) - Math.min(...candleData.map(d => d.low));
        const textY = rectHigh + 0.02 * priceRange;

        patternTraces.push({
          x: [textX],
          y: [textY],
          type: 'scatter',
          mode: 'text',
          text: [patternInfo.name],
          textposition: 'middle left',
          textfont: { color: borderColor, size: 11, family: 'Arial Black' },
          showlegend: false,
          hoverinfo: 'text',
          hovertext: `<b>${patternInfo.name}</b><br>定义: ${patternInfo.description}<br>含义: ${patternInfo.analysis}<br>置信度: ${(pattern.confidence * 100).toFixed(1)}%`,
          xaxis: 'x',
          yaxis: 'y',
        });
      } else {
        // 单bar模式：引导线
        const price = pattern.pattern.includes('top') ? candleData[startIdx].high : 
                     pattern.pattern.includes('bottom') ? candleData[startIdx].low : 
                     candleData[startIdx].close;
        
        const color = pattern.pattern.includes('top') ? '#10b981' : 
                     pattern.pattern.includes('bottom') ? '#ef4444' : 
                     pattern.direction === 'bullish' ? '#ef4444' : '#10b981';
        
        const priceRange = Math.max(...candleData.map(d => d.high)) - Math.min(...candleData.map(d => d.low));
        const offsetY = pattern.pattern.includes('top') ? 0.02 : -0.02;
        const textY = price + offsetY * priceRange;

        // 引导线
        patternTraces.push({
          x: [startDate, startDate],
          y: [price, textY],
          type: 'scatter',
          mode: 'lines',
          line: { color, width: 1, dash: 'dot' },
          showlegend: false,
          hoverinfo: 'skip',
          xaxis: 'x',
          yaxis: 'y',
        });

        // 文本标注
        patternTraces.push({
          x: [startDate],
          y: [textY],
          type: 'scatter',
          mode: 'text+markers',
          text: [patternInfo.name],
          textposition: 'middle center',
          marker: { symbol: 'circle', size: 8, color, opacity: 0.7 },
          textfont: { color, size: 10, family: 'Arial Black' },
          showlegend: false,
          hoverinfo: 'text',
          hovertext: `<b>${patternInfo.name}</b><br>定义: ${patternInfo.description}<br>含义: ${patternInfo.analysis}<br>置信度: ${(pattern.confidence * 100).toFixed(1)}%<br>日期: ${startDate}`,
          xaxis: 'x',
          yaxis: 'y',
        });
      }
    });

    // K线形态 - 引导线
    data.patterns.candlestick_patterns.forEach((pattern) => {
      const patternInfo = patternDefinitions[pattern.pattern as keyof typeof patternDefinitions];
      if (!patternInfo || !pattern.date) return;

      const dateIdx = times.indexOf(pattern.date);
      if (dateIdx === -1) return;

      const price = pattern.direction === 'bearish' ? candleData[dateIdx].high : candleData[dateIdx].low;
      const color = pattern.direction === 'bullish' ? '#ef4444' : 
                   pattern.direction === 'bearish' ? '#10b981' : '#6b7280';
      const symbol = pattern.direction === 'bullish' ? 'triangle-up' : 
                    pattern.direction === 'bearish' ? 'triangle-down' : 'diamond';
      const offsetY = pattern.direction === 'bearish' ? -0.015 : 0.015;

      const priceRange = Math.max(...candleData.map(d => d.high)) - Math.min(...candleData.map(d => d.low));
      const textY = price + offsetY * priceRange;

      // 引导线
      patternTraces.push({
        x: [pattern.date, pattern.date],
        y: [price, textY],
        type: 'scatter',
        mode: 'lines',
        line: { color, width: 1, dash: 'dot' },
        showlegend: false,
        hoverinfo: 'skip',
        xaxis: 'x',
        yaxis: 'y',
      });

      // 文本标注
      patternTraces.push({
        x: [pattern.date],
        y: [textY],
        type: 'scatter',
        mode: 'text+markers',
        text: [patternInfo.name],
        textposition: 'middle center',
        marker: { symbol, size: 8, color, opacity: 0.7 },
        textfont: { color, size: 9, family: 'Arial' },
        showlegend: false,
        hoverinfo: 'text',
        hovertext: `<b>${patternInfo.name}</b><br>定义: ${patternInfo.description}<br>含义: ${patternInfo.analysis}<br>置信度: ${(pattern.confidence * 100).toFixed(1)}%<br>日期: ${pattern.date}`,
        xaxis: 'x',
        yaxis: 'y',
      });
    });

    // 持续模式 - 矩形框
    data.patterns.continuation_patterns.forEach((pattern) => {
      const patternInfo = patternDefinitions[pattern.pattern as keyof typeof patternDefinitions];
      if (!patternInfo || !pattern.start_date) return;

      const startIdx = times.indexOf(pattern.start_date);
      const endIdx = pattern.end_date ? times.indexOf(pattern.end_date) : startIdx;
      if (startIdx === -1) return;

      const isMultiBar = pattern.end_date && pattern.end_date !== pattern.start_date && endIdx !== -1;
      if (!isMultiBar) return;

      const patternData = candleData.slice(startIdx, endIdx + 1);
      const rectHigh = Math.max(...patternData.map(d => d.high));
      const rectLow = Math.min(...patternData.map(d => d.low));

      const color = pattern.direction === 'bullish' ? '#3b82f6' : 
                   pattern.direction === 'bearish' ? '#ec4899' : '#8b5cf6';
      const borderColor = pattern.direction === 'bullish' ? '#2563eb' : 
                         pattern.direction === 'bearish' ? '#db2777' : '#7c3aed';

      const patternDates = times.slice(startIdx, endIdx + 1);
      const reversedDates = [...patternDates].reverse();
      const xRect = [...patternDates, ...reversedDates];
      const yRect = [...Array(patternDates.length).fill(rectHigh), ...Array(reversedDates.length).fill(rectLow)];

      patternTraces.push({
        x: xRect,
        y: yRect,
        type: 'scatter',
        mode: 'lines',
        fill: 'toself',
        fillcolor: color.replace('#', 'rgba(').replace(/(..)(..)(..)/, (_, r, g, b) => 
          `${parseInt(r, 16)}, ${parseInt(g, 16)}, ${parseInt(b, 16)}, 0.1)`
        ),
        line: { color: borderColor, width: 2 },
        name: patternInfo.name,
        showlegend: false,
        hoverinfo: 'text',
        hovertext: `<b>${patternInfo.name}</b><br>定义: ${patternInfo.description}<br>含义: ${patternInfo.analysis}<br>置信度: ${(pattern.confidence * 100).toFixed(1)}%`,
        xaxis: 'x',
        yaxis: 'y',
      });

      const textX = patternDates[patternDates.length - 1];
      const priceRange = Math.max(...candleData.map(d => d.high)) - Math.min(...candleData.map(d => d.low));
      const textY = rectHigh + 0.02 * priceRange;

      patternTraces.push({
        x: [textX],
        y: [textY],
        type: 'scatter',
        mode: 'text',
        text: [patternInfo.name],
        textposition: 'middle left',
        textfont: { color: borderColor, size: 11, family: 'Arial Black' },
        showlegend: false,
        hoverinfo: 'text',
        hovertext: `<b>${patternInfo.name}</b><br>定义: ${patternInfo.description}<br>含义: ${patternInfo.analysis}<br>置信度: ${(pattern.confidence * 100).toFixed(1)}%`,
        xaxis: 'x',
        yaxis: 'y',
      });
    });

    // 突破标注
    data.patterns.breakouts.forEach((breakout) => {
      if (!breakout.date) return;
      const dateIdx = times.indexOf(breakout.date);
      if (dateIdx === -1) return;

      const price = breakout.price || candleData[dateIdx].close;
      const color = breakout.direction === 'bullish' ? '#fbbf24' : '#f97316';
      const priceRange = Math.max(...candleData.map(d => d.high)) - Math.min(...candleData.map(d => d.low));
      const offsetY = breakout.direction === 'bullish' ? 0.02 : -0.02;
      const textY = price + offsetY * priceRange;

      patternTraces.push({
        x: [breakout.date, breakout.date],
        y: [price, textY],
        type: 'scatter',
        mode: 'lines',
        line: { color, width: 1.5, dash: 'dot' },
        showlegend: false,
        hoverinfo: 'skip',
        xaxis: 'x',
        yaxis: 'y',
      });

      patternTraces.push({
        x: [breakout.date],
        y: [textY],
        type: 'scatter',
        mode: 'text+markers',
        text: [breakout.direction === 'bullish' ? '突破↑' : '突破↓'],
        textposition: 'middle center',
        marker: { 
          symbol: breakout.direction === 'bullish' ? 'star' : 'star-triangle-down',
          size: 10,
          color,
        },
        textfont: { color, size: 9 },
        showlegend: false,
        hoverinfo: 'text',
        hovertext: `<b>${breakout.direction === 'bullish' ? '向上突破' : '向下突破'}</b><br>价格: ${price.toFixed(2)}<br>日期: ${breakout.date}`,
        xaxis: 'x',
        yaxis: 'y',
      });
    });

    return {
      data: [candlestick, ema20Trace, volumeTrace, ...supportResistanceTraces, ...patternTraces],
      layout: {
        title: title || `${symbol} 价格行为分析`,
        height: 800,
        grid: { rows: 2, columns: 1, pattern: 'independent' },
        xaxis: {
          type: 'category',
          domain: [0, 1],
          anchor: 'y',
        },
        xaxis2: {
          type: 'category',
          domain: [0, 1],
          anchor: 'y2',
        },
        yaxis: {
          domain: [0.3, 1],
          title: '价格',
        },
        yaxis2: {
          domain: [0, 0.25],
          title: '成交量',
        },
        hovermode: 'x unified',
        template: 'plotly_white',
        legend: {
          orientation: 'h',
          yanchor: 'bottom',
          y: 1.02,
          xanchor: 'right',
          x: 1,
          title: {
            text: '<b>图例</b> | 🔴 红涨 🟢 绿跌',
            font: { size: 11, color: '#666' },
          },
        },
        margin: { t: 80, r: 50, l: 50, b: 50 },
      },
      config: {
        displayModeBar: true,
        displaylogo: false,
        responsive: true,
      },
    };
  }, [data, symbol, title]);

  if (!plotlyData) {
    return (
      <Card className="bg-white border border-slate-200 p-6">
        <p className="text-slate-500">暂无数据</p>
      </Card>
    );
  }

  return (
    <div ref={chartRef} className="w-full">
      <Plot
        data={plotlyData.data}
        layout={plotlyData.layout}
        config={plotlyData.config}
        style={{ width: '100%', height: '800px' }}
        useResizeHandler={true}
      />
    </div>
  );
}

