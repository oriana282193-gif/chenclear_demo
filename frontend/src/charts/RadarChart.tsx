import ReactECharts from 'echarts-for-react';
import type { RadarDimension } from '../types';

interface RadarChartProps {
  data: RadarDimension[];
}

export function RadarChart({ data }: RadarChartProps) {
  const option = {
    tooltip: {
      backgroundColor: 'rgba(30, 41, 59, 0.9)',
      borderColor: 'rgba(148, 163, 184, 0.2)',
      textStyle: { color: '#e2e8f0' },
    },
    radar: {
      indicator: data.map((item) => ({
        name: item.name,
        max: 10,
      })),
      shape: 'polygon',
      splitNumber: 5,
      axisName: {
        color: '#94a3b8',
        fontSize: 12,
      },
      splitLine: { lineStyle: { color: '#334155' } },
      splitArea: { areaStyle: { color: ['rgba(59, 130, 246, 0.05)', 'rgba(59, 130, 246, 0.1)'] } },
      axisLine: { lineStyle: { color: '#475569' } },
    },
    series: [
      {
        name: '能力维度',
        type: 'radar',
        data: [
          {
            value: data.map((item) => item.value),
            name: '综合评分',
            symbol: 'circle',
            symbolSize: 6,
            lineStyle: { width: 2, color: '#3b82f6' },
            areaStyle: {
              color: {
                type: 'radial',
                x: 0.5, y: 0.5, r: 0.5,
                colorStops: [
                  { offset: 0, color: 'rgba(59, 130, 246, 0.4)' },
                  { offset: 1, color: 'rgba(59, 130, 246, 0.1)' },
                ],
              },
            },
            itemStyle: { color: '#3b82f6' },
          },
        ],
      },
    ],
  };

  return (
    <ReactECharts
      option={option}
      style={{ height: '100%', width: '100%' }}
      opts={{ renderer: 'canvas' }}
    />
  );
}
