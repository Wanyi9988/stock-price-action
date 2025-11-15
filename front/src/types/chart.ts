export interface CandleData {
  time: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export type PatternType = 
  // K线形态
  | 'bullish-engulfing'
  | 'bearish-engulfing'
  | 'hammer'
  | 'inverted-hammer'
  | 'hanging-man'
  | 'shooting-star'
  | 'doji'
  | 'dragonfly-doji'
  | 'gravestone-doji'
  | 'morning-star'
  | 'evening-star'
  | 'piercing-line'
  | 'dark-cloud-cover'
  | 'bullish-harami'
  | 'bearish-harami'
  | 'three-white-soldiers'
  | 'three-black-crows'
  // 价格行为
  | 'reversal-bar'
  | 'key-reversal'
  | 'exhaustion-bar'
  | 'pinocchio-bar'
  | 'inside-bar'
  | 'outside-bar'
  // 趋势
  | 'uptrend'
  | 'downtrend'
  | 'sideways'
  // 反转形态
  | 'double-top'
  | 'double-bottom'
  | 'head-shoulders-top'
  | 'head-shoulders-bottom'
  | 'triple-top'
  | 'triple-bottom'
  | 'rounding-top'
  | 'rounding-bottom'
  | 'island-reversal'
  // 持续形态
  | 'ascending-channel'
  | 'descending-channel'
  | 'bull-flag'
  | 'bear-flag'
  | 'ascending-triangle'
  | 'descending-triangle'
  | 'symmetrical-triangle'
  | 'rising-wedge'
  | 'falling-wedge'
  | 'rectangle'
  | 'cup-and-handle'
  // 支撑阻力
  | 'support-zone'
  | 'resistance-zone'
  | 'dynamic-support'
  | 'dynamic-resistance'
  // 突破
  | 'breakout-up'
  | 'breakout-down'
  | 'false-breakout';

export interface Pattern {
  id: string;
  type: PatternType;
  name: string;
  description: string;
  analysis: string;
  startIndex: number;
  endIndex: number;
  color: string;
  position: 'top' | 'bottom' | 'zone' | 'candle';
  price?: number;
  zoneTop?: number;
  zoneBottom?: number;
}
