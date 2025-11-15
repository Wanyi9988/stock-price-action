import { useMemo, useRef, useEffect, useState } from 'react';
import {
  ComposedChart,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Bar,
  ReferenceArea
} from 'recharts';
import { generateCandleData, generatePatterns } from '../utils/generateCandleData';
import { CandleData } from '../types/chart';
import { PatternLabel } from './PatternLabel';

interface CandlestickChartProps {
  timeFrame: string;
}

interface CustomCandleProps {
  x?: number;
  y?: number;
  width?: number;
  height?: number;
  payload?: CandleData & { candleColor: string };
}

const CustomCandle = ({ x = 0, y = 0, width = 0, height = 0, payload }: CustomCandleProps) => {
  if (!payload) return null;

  const { open, close, high, low, candleColor } = payload;
  const isGreen = close > open;

  const bodyTop = Math.min(open, close);
  const bodyBottom = Math.max(open, close);
  const bodyHeight = Math.abs(close - open);

  // Calculate positions
  const candleWidth = Math.max(width * 0.7, 2);
  const centerX = x + width / 2;

  return (
    <g>
      {/* Wick (high-low line) */}
      <line
        x1={centerX}
        y1={y}
        x2={centerX}
        y2={y + height}
        stroke={candleColor}
        strokeWidth={1.5}
      />
      {/* Body */}
      <rect
        x={centerX - candleWidth / 2}
        y={y + ((high - bodyBottom) / (high - low)) * height}
        width={candleWidth}
        height={Math.max((bodyHeight / (high - low)) * height, 1)}
        fill={isGreen ? candleColor : '#1e293b'}
        stroke={candleColor}
        strokeWidth={1.5}
      />
    </g>
  );
};

const CustomTooltip = ({ active, payload }: any) => {
  if (active && payload && payload.length) {
    const data = payload[0].payload;
    const isGreen = data.close > data.open;
    const change = ((data.close - data.open) / data.open * 100).toFixed(2);

    return (
      <div className="bg-slate-800/95 border border-slate-600 p-3 rounded-lg shadow-xl">
        <p className="text-slate-300 mb-2">{data.time}</p>
        <div className="space-y-1 text-sm">
          <p className="text-slate-400">开: <span className="text-white">{data.open.toFixed(2)}</span></p>
          <p className="text-slate-400">高: <span className="text-emerald-400">{data.high.toFixed(2)}</span></p>
          <p className="text-slate-400">低: <span className="text-rose-400">{data.low.toFixed(2)}</span></p>
          <p className="text-slate-400">收: <span className={isGreen ? 'text-emerald-400' : 'text-rose-400'}>{data.close.toFixed(2)}</span></p>
          <p className="text-slate-400">
            涨跌: <span className={isGreen ? 'text-emerald-400' : 'text-rose-400'}>{change}%</span>
          </p>
          <p className="text-slate-400">量: <span className="text-white">{(data.volume / 1000000).toFixed(2)}M</span></p>
        </div>
      </div>
    );
  }
  return null;
};

export function CandlestickChart({ timeFrame }: CandlestickChartProps) {
  const chartRef = useRef<HTMLDivElement>(null);
  const [chartDimensions, setChartDimensions] = useState({ width: 1200, height: 600 });

  useEffect(() => {
    const updateDimensions = () => {
      if (chartRef.current) {
        const { width } = chartRef.current.getBoundingClientRect();
        setChartDimensions({ width, height: 600 });
      }
    };

    updateDimensions();
    window.addEventListener('resize', updateDimensions);
    return () => window.removeEventListener('resize', updateDimensions);
  }, []);

  const { candleData, patterns } = useMemo(() => {
    const data = generateCandleData(timeFrame, 80);
    const patternsData = generatePatterns(data);
    return { candleData: data, patterns: patternsData };
  }, [timeFrame]);

  // Transform data for rendering
  const chartData = candleData.map((candle) => {
    const isGreen = candle.close > candle.open;
    return {
      ...candle,
      candleColor: isGreen ? '#10b981' : '#f43f5e',
      range: [candle.low, candle.high],
    };
  });

  const minPrice = Math.min(...candleData.map(d => d.low)) - 150;
  const maxPrice = Math.max(...candleData.map(d => d.high)) + 150;

  // Calculate x position for each pattern
  const getPatternX = (index: number) => {
    const padding = 60;
    const chartWidth = chartDimensions.width - padding * 2;
    const xPercent = index / (chartData.length - 1);
    return padding + xPercent * chartWidth;
  };

  return (
    <div ref={chartRef} className="w-full relative">
      <ResponsiveContainer width="100%" height={600}>
        <ComposedChart data={chartData} margin={{ top: 100, right: 50, left: 20, bottom: 100 }}>
          <defs>
            <linearGradient id="volumeGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#3b82f6" stopOpacity={0.3} />
              <stop offset="100%" stopColor="#3b82f6" stopOpacity={0.05} />
            </linearGradient>
          </defs>

          <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.2} />
          
          <XAxis 
            dataKey="time" 
            stroke="#64748b"
            tick={{ fill: '#94a3b8', fontSize: 11 }}
            interval="preserveStartEnd"
            tickFormatter={(value, index) => {
              return index % 6 === 0 ? value : '';
            }}
          />
          
          <YAxis 
            domain={[minPrice, maxPrice]}
            stroke="#64748b"
            tick={{ fill: '#94a3b8', fontSize: 11 }}
            tickFormatter={(value) => value.toFixed(0)}
            orientation="right"
          />
          
          <Tooltip content={<CustomTooltip />} cursor={{ stroke: '#475569', strokeWidth: 1 }} />

          {/* Render pattern zones */}
          {patterns.map((pattern) => {
            if (pattern.zoneTop !== undefined && pattern.zoneBottom !== undefined) {
              const x1 = pattern.startIndex;
              const x2 = pattern.endIndex;
              
              return (
                <ReferenceArea
                  key={`zone-${pattern.id}`}
                  x1={chartData[x1]?.time}
                  x2={chartData[x2]?.time}
                  y1={pattern.zoneTop}
                  y2={pattern.zoneBottom}
                  fill={pattern.color}
                  fillOpacity={0.08}
                  stroke={pattern.color}
                  strokeWidth={2}
                  strokeDasharray="5 3"
                  strokeOpacity={0.6}
                />
              );
            }
            return null;
          })}

          {/* Candlesticks */}
          <Bar
            dataKey="range"
            shape={(props: any) => <CustomCandle {...props} />}
            isAnimationActive={false}
          />
        </ComposedChart>
      </ResponsiveContainer>

      {/* Pattern labels overlay */}
      <svg
        className="absolute top-0 left-0 pointer-events-none"
        width="100%"
        height="600"
        style={{ overflow: 'visible' }}
      >
        <g className="pointer-events-auto">
          {patterns.map((pattern) => {
            const middleIndex = Math.floor((pattern.startIndex + pattern.endIndex) / 2);
            const x = getPatternX(middleIndex);
            
            // For candle patterns, pass isCandle prop
            const isCandle = pattern.position === 'candle' || pattern.position === 'top' || pattern.position === 'bottom';
            
            let y;
            if (pattern.position === 'zone') {
              y = 300; // Middle of chart
            } else {
              y = 0; // Will be handled by PatternLabel component
            }

            return (
              <PatternLabel
                key={pattern.id}
                pattern={pattern}
                x={x}
                y={y}
                chartHeight={600}
                isCandle={isCandle}
              />
            );
          })}
        </g>
      </svg>
    </div>
  );
}
