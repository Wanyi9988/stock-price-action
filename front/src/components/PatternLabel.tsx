import { Pattern } from '../types/chart';
import {
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from './ui/tooltip';

interface PatternLabelProps {
  pattern: Pattern;
  x: number;
  y: number;
  chartHeight: number;
  isCandle?: boolean;
}

export function PatternLabel({ pattern, x, y, chartHeight, isCandle = false }: PatternLabelProps) {
  // For candle patterns, show an arrow pointing to the candle
  if (isCandle) {
    const arrowY = pattern.position === 'bottom' ? chartHeight - 80 : 80;
    const lineEndY = pattern.position === 'bottom' ? chartHeight - 40 : 120;
    
    return (
      <TooltipProvider delayDuration={200}>
        <Tooltip>
          <TooltipTrigger asChild>
            <g className="cursor-pointer pattern-marker">
              {/* Arrow line */}
              <line
                x1={x}
                y1={arrowY}
                x2={x}
                y2={lineEndY}
                stroke={pattern.color}
                strokeWidth={2}
                strokeDasharray="4 2"
                opacity={0.8}
              />
              
              {/* Arrow head */}
              <polygon
                points={
                  pattern.position === 'bottom'
                    ? `${x},${lineEndY} ${x - 6},${lineEndY - 10} ${x + 6},${lineEndY - 10}`
                    : `${x},${lineEndY} ${x - 6},${lineEndY + 10} ${x + 6},${lineEndY + 10}`
                }
                fill={pattern.color}
                opacity={0.9}
              />
              
              {/* Label box */}
              <rect
                x={x - (pattern.name.length * 6 + 12)}
                y={arrowY - 14}
                width={pattern.name.length * 12 + 24}
                height={28}
                rx={6}
                fill={pattern.color}
                opacity={0.95}
                className="transition-all hover:opacity-100"
              />
              
              {/* Label text */}
              <text
                x={x}
                y={arrowY + 4}
                fill="white"
                fontSize={12}
                fontWeight="600"
                textAnchor="middle"
                className="pointer-events-none"
              >
                {pattern.name}
              </text>
              
              {/* Info circle */}
              <circle
                cx={x + (pattern.name.length * 6 + 2)}
                cy={arrowY}
                r={8}
                fill="white"
                opacity={0.95}
              />
              <text
                x={x + (pattern.name.length * 6 + 2)}
                y={arrowY + 4}
                fill={pattern.color}
                fontSize={11}
                fontWeight="700"
                textAnchor="middle"
                className="pointer-events-none"
              >
                ?
              </text>
            </g>
          </TooltipTrigger>
          <TooltipContent 
            side="top" 
            className="max-w-md bg-slate-800 border-slate-600 p-4"
          >
            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <div 
                  className="w-3 h-3 rounded" 
                  style={{ backgroundColor: pattern.color }}
                />
                <h4 className="text-white">{pattern.name}</h4>
              </div>
              <p className="text-slate-300">{pattern.description}</p>
              <div className="pt-2 border-t border-slate-600">
                <p className="text-slate-200 leading-relaxed">
                  {pattern.analysis}
                </p>
              </div>
            </div>
          </TooltipContent>
        </Tooltip>
      </TooltipProvider>
    );
  }

  // For zone patterns, show label on the side
  return (
    <TooltipProvider delayDuration={200}>
      <Tooltip>
        <TooltipTrigger asChild>
          <g className="cursor-pointer pattern-marker">
            <rect
              x={x - 8}
              y={y - 14}
              width={pattern.name.length * 12 + 32}
              height={28}
              rx={6}
              fill={pattern.color}
              opacity={0.95}
              className="transition-all hover:opacity-100"
            />
            <text
              x={x + 4}
              y={y + 4}
              fill="white"
              fontSize={12}
              fontWeight="600"
              className="pointer-events-none"
            >
              {pattern.name}
            </text>
            <circle
              cx={x + pattern.name.length * 12 + 16}
              cy={y}
              r={8}
              fill="white"
              opacity={0.95}
            />
            <text
              x={x + pattern.name.length * 12 + 16}
              y={y + 4}
              fill={pattern.color}
              fontSize={11}
              fontWeight="700"
              textAnchor="middle"
              className="pointer-events-none"
            >
              ?
            </text>
          </g>
        </TooltipTrigger>
        <TooltipContent 
          side="top" 
          className="max-w-md bg-slate-800 border-slate-600 p-4"
        >
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <div 
                className="w-3 h-3 rounded" 
                style={{ backgroundColor: pattern.color }}
              />
              <h4 className="text-white">{pattern.name}</h4>
            </div>
            <p className="text-slate-300">{pattern.description}</p>
            <div className="pt-2 border-t border-slate-600">
              <p className="text-slate-200 leading-relaxed">
                {pattern.analysis}
              </p>
            </div>
          </div>
        </TooltipContent>
      </Tooltip>
    </TooltipProvider>
  );
}
