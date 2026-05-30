import { useEffect, useRef } from 'react';
import * as echarts from 'echarts';
import type { ScoreCardData } from '../types';

interface ScoreCardProps {
  data: ScoreCardData;
}

export function ScoreCard({ data }: ScoreCardProps) {
  const chartRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!chartRef.current) return;

    const chart = echarts.init(chartRef.current);
    
    const gaugeOption = {
      series: [
        {
          type: 'gauge',
          startAngle: 90,
          endAngle: -270,
          pointer: { show: false },
          progress: {
            show: true,
            overlap: false,
            roundCap: true,
            clip: false,
            itemStyle: {
              color: {
                type: 'linear',
                x: 0, y: 0, x2: 1, y2: 0,
                colorStops: [
                  { offset: 0, color: '#3b82f6' },
                  { offset: 0.5, color: '#8b5cf6' },
                  { offset: 1, color: '#d946ef' },
                ],
              },
            },
          },
          axisLine: {
            lineStyle: {
              width: 20,
              color: [[1, 'rgba(148, 163, 184, 0.1)']],
            },
          },
          splitLine: { show: false },
          axisTick: { show: false },
          axisLabel: { show: false },
          data: [
            {
              value: data.total,
              detail: {
                offsetCenter: ['0%', '0%'],
                fontSize: 48,
                fontWeight: 'bold',
                color: '#fff',
                formatter: '{value}',
              },
            },
          ],
        },
      ],
    };

    chart.setOption(gaugeOption);

    return () => {
      chart.dispose();
    };
  }, [data.total]);

  const metrics = [
    { label: '热度指数', value: data.heat, color: '#3b82f6' },
    { label: '粉丝粘性', value: data.stickiness, color: '#10b981' },
    { label: '商业价值', value: data.business, color: '#f59e0b' },
    { label: '发展潜力', value: data.potential, color: '#d946ef' },
  ];

  return (
    <div className="h-full flex flex-col">
      <div className="flex-1 flex items-center justify-center">
        <div ref={chartRef} className="w-full h-full" />
      </div>
      <div className="grid grid-cols-2 gap-3 p-4">
        {metrics.map((metric) => (
          <div
            key={metric.label}
            className="glass-card rounded-lg p-3 text-center"
          >
            <div className="text-xs text-slate-400 mb-1">{metric.label}</div>
            <div className="text-xl font-bold" style={{ color: metric.color }}>
              {metric.value}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
