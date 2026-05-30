import ReactECharts from 'echarts-for-react';
import type { SentimentTimeData } from '../types';

interface HeatmapChartProps {
  data: SentimentTimeData[];
}

export function HeatmapChart({ data }: HeatmapChartProps) {
  const hours = Array.from({ length: 24 }, (_, i) => `${i}:00`);
  const dates = data.map((item) => item.date);
  
  const positiveData: [number, number, number][] = [];
  const neutralData: [number, number, number][] = [];
  const negativeData: [number, number, number][] = [];

  data.forEach((item, dateIndex) => {
    const segments = Math.ceil(item.positive / 4);
    for (let i = 0; i < segments && i < 24; i++) {
      positiveData.push([dateIndex, i, item.positive]);
    }
    const neutralSegments = Math.ceil(item.neutral / 2);
    for (let i = segments; i < segments + neutralSegments && i < 24; i++) {
      neutralData.push([dateIndex, i, item.neutral]);
    }
    for (let i = segments + neutralSegments; i < 24; i++) {
      negativeData.push([dateIndex, i, item.negative]);
    }
  });

  const option = {
    tooltip: {
      backgroundColor: 'rgba(30, 41, 59, 0.9)',
      borderColor: 'rgba(148, 163, 184, 0.2)',
      textStyle: { color: '#e2e8f0' },
    },
    grid: {
      left: '8%',
      right: '12%',
      top: '5%',
      bottom: '15%',
    },
    xAxis: {
      type: 'category',
      data: dates,
      axisLine: { lineStyle: { color: '#475569' } },
      axisLabel: { color: '#94a3b8', fontSize: 10 },
      splitArea: { show: true },
    },
    yAxis: {
      type: 'category',
      data: hours,
      axisLine: { lineStyle: { color: '#475569' } },
      axisLabel: { color: '#94a3b8', fontSize: 10 },
      splitArea: { show: true },
    },
    visualMap: {
      min: 0,
      max: 100,
      calculable: true,
      orient: 'vertical',
      right: '2%',
      top: 'center',
      inRange: {
        color: ['#ef4444', '#f59e0b', '#22c55e'],
      },
      textStyle: { color: '#94a3b8' },
    },
    series: [
      {
        name: '正面情感',
        type: 'heatmap',
        data: positiveData,
        label: { show: false },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(0, 0, 0, 0.5)',
          },
        },
      },
      {
        name: '中性情感',
        type: 'heatmap',
        data: neutralData,
        label: { show: false },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(0, 0, 0, 0.5)',
          },
        },
      },
      {
        name: '负面情感',
        type: 'heatmap',
        data: negativeData,
        label: { show: false },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(0, 0, 0, 0.5)',
          },
        },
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
