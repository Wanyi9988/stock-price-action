import { CandleData, Pattern } from '../types/chart';
import { patternDefinitions } from '../data/patterns';

export function generateCandleData(timeFrame: string, count: number = 80): CandleData[] {
  const data: CandleData[] = [];
  let basePrice = 50000;
  const now = new Date();

  // Calculate time interval in minutes
  const intervalMap: Record<string, number> = {
    '1min': 1,
    '3min': 3,
    '5min': 5,
    '15min': 15,
    '30min': 30,
    '1h': 60
  };

  const interval = intervalMap[timeFrame] || 5;

  for (let i = count - 1; i >= 0; i--) {
    const time = new Date(now.getTime() - i * interval * 60 * 1000);
    const timeStr = time.toLocaleTimeString('zh-CN', { 
      hour: '2-digit', 
      minute: '2-digit' 
    });

    // Generate more realistic price movements with trends
    const trend = Math.sin(i / 12) * 300;
    const volatility = 50 + Math.random() * 100;
    
    const open = basePrice + trend + (Math.random() - 0.5) * volatility;
    const close = open + (Math.random() - 0.5) * volatility * 1.5;
    const high = Math.max(open, close) + Math.random() * volatility * 0.5;
    const low = Math.min(open, close) - Math.random() * volatility * 0.5;
    const volume = Math.random() * 1000000 + 500000;

    data.push({
      time: timeStr,
      open: Math.round(open * 100) / 100,
      high: Math.round(high * 100) / 100,
      low: Math.round(low * 100) / 100,
      close: Math.round(close * 100) / 100,
      volume: Math.round(volume)
    });

    basePrice = close;
  }

  return data;
}

export function generatePatterns(data: CandleData[]): Pattern[] {
  const patterns: Pattern[] = [];

  // K线形态 - Hammer
  if (data.length > 12) {
    patterns.push({
      id: 'pattern-1',
      ...patternDefinitions['hammer'],
      startIndex: 12,
      endIndex: 12,
      price: data[12].low
    });
  }

  // K线形态 - Bullish Engulfing
  if (data.length > 18) {
    patterns.push({
      id: 'pattern-2',
      ...patternDefinitions['bullish-engulfing'],
      startIndex: 17,
      endIndex: 18,
      price: data[18].low
    });
  }

  // K线形态 - Morning Star
  if (data.length > 25) {
    patterns.push({
      id: 'pattern-3',
      ...patternDefinitions['morning-star'],
      startIndex: 23,
      endIndex: 25,
      price: data[24].low
    });
  }

  // K线形态 - Doji
  if (data.length > 40) {
    patterns.push({
      id: 'pattern-4',
      ...patternDefinitions['doji'],
      startIndex: 40,
      endIndex: 40,
      price: data[40].high
    });
  }

  // K线形态 - Shooting Star
  if (data.length > 52) {
    patterns.push({
      id: 'pattern-5',
      ...patternDefinitions['shooting-star'],
      startIndex: 52,
      endIndex: 52,
      price: data[52].high
    });
  }

  // K线形态 - Bearish Engulfing
  if (data.length > 58) {
    patterns.push({
      id: 'pattern-6',
      ...patternDefinitions['bearish-engulfing'],
      startIndex: 57,
      endIndex: 58,
      price: data[58].high
    });
  }

  // 价格行为 - Inside Bar
  if (data.length > 35) {
    patterns.push({
      id: 'pattern-7',
      ...patternDefinitions['inside-bar'],
      startIndex: 34,
      endIndex: 35,
      price: data[35].high
    });
  }

  // 价格行为 - Pinocchio Bar
  if (data.length > 48) {
    patterns.push({
      id: 'pattern-8',
      ...patternDefinitions['pinocchio-bar'],
      startIndex: 48,
      endIndex: 48,
      price: data[48].high
    });
  }

  // 支撑区域
  if (data.length > 20) {
    const zoneData = data.slice(8, 21);
    const avgLow = zoneData.reduce((sum, d) => sum + d.low, 0) / zoneData.length;
    
    patterns.push({
      id: 'pattern-9',
      ...patternDefinitions['support-zone'],
      startIndex: 8,
      endIndex: 20,
      zoneTop: avgLow + 40,
      zoneBottom: avgLow - 40
    });
  }

  // 阻力区域
  if (data.length > 60) {
    const zoneData = data.slice(50, 61);
    const avgHigh = zoneData.reduce((sum, d) => sum + d.high, 0) / zoneData.length;
    
    patterns.push({
      id: 'pattern-10',
      ...patternDefinitions['resistance-zone'],
      startIndex: 50,
      endIndex: 60,
      zoneTop: avgHigh + 40,
      zoneBottom: avgHigh - 40
    });
  }

  // 上升通道
  if (data.length > 45) {
    const channelData = data.slice(28, 46);
    const maxHigh = Math.max(...channelData.map(d => d.high));
    const minLow = Math.min(...channelData.map(d => d.low));
    
    patterns.push({
      id: 'pattern-11',
      ...patternDefinitions['ascending-channel'],
      startIndex: 28,
      endIndex: 45,
      zoneTop: maxHigh + 60,
      zoneBottom: minLow - 60
    });
  }

  // 牛旗形
  if (data.length > 75) {
    const flagData = data.slice(64, 76);
    const maxHigh = Math.max(...flagData.map(d => d.high));
    const minLow = Math.min(...flagData.map(d => d.low));
    
    patterns.push({
      id: 'pattern-12',
      ...patternDefinitions['bull-flag'],
      startIndex: 64,
      endIndex: 75,
      zoneTop: maxHigh + 20,
      zoneBottom: minLow - 20
    });
  }

  // 对称三角形
  if (data.length > 55) {
    const triangleData = data.slice(42, 56);
    const maxHigh = Math.max(...triangleData.map(d => d.high));
    const minLow = Math.min(...triangleData.map(d => d.low));
    
    patterns.push({
      id: 'pattern-13',
      ...patternDefinitions['symmetrical-triangle'],
      startIndex: 42,
      endIndex: 55,
      zoneTop: maxHigh + 30,
      zoneBottom: minLow - 30
    });
  }

  // 双底
  if (data.length > 22) {
    const bottomData = data.slice(10, 23);
    const minLow = Math.min(...bottomData.map(d => d.low));
    
    patterns.push({
      id: 'pattern-14',
      ...patternDefinitions['double-bottom'],
      startIndex: 10,
      endIndex: 22,
      zoneTop: minLow + 100,
      zoneBottom: minLow - 50
    });
  }

  // 向上突破
  if (data.length > 62) {
    patterns.push({
      id: 'pattern-15',
      ...patternDefinitions['breakout-up'],
      startIndex: 62,
      endIndex: 62,
      price: data[62].high
    });
  }

  return patterns;
}
