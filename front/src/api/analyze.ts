/**
 * API接口：调用后端分析服务
 * 注意：需要配置后端API地址
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export interface AnalyzeRequest {
  symbol: string;
  start_date: string;
  end_date: string;
  interval: string;
  market?: 'US' | 'CN';
}

export interface AnalyzeResponse {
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

export async function analyzeStock(request: AnalyzeRequest): Promise<AnalyzeResponse> {
  const response = await fetch(`${API_BASE_URL}/api/analyze`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    throw new Error(`分析失败: ${response.statusText}`);
  }

  return response.json();
}

