import ReactECharts from 'echarts-for-react';
import type { SongHotData } from '../types';

interface BarChartProps {
  data: SongHotData[];
}

export function BarChart({ data }: BarChartProps) {
  const option = {
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(30, 41, 59, 0.9)',
      borderColor: 'rgba(148, 163, 184, 0.2)',
      textStyle: { color: '#e2e8f0' },
      axisPointer: { type: 'shadow' },
    },
    legend: {
      data: ['播放量', '收藏量', '分享量'],
      textStyle: { color: '#94a3b8' },
      bottom: 0,
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      top: '10%',
      containLabel: true,
    },
    xAxis: {
      type: 'category',
      data: data.map((item) => item.name),
      axisLine: { lineStyle: { color: '#475569' } },
      axisLabel: { color: '#94a3b8', rotate: 30 },
    },
    yAxis: {
      type: 'value',
      name: '数量(万)',
      nameTextStyle: { color: '#94a3b8' },
      axisLine: { lineStyle: { color: '#475569' } },
      axisLabel: { 
        color: '#94a3b8',
        formatter: (value: number) => (value / 10000).toFixed(0),
      },
      splitLine: { lineStyle: { color: '#334155' } },
    },
    series: [
      {
        name: '播放量',
        type: 'bar',
        data: data.map((item) => item.plays),
        barWidth: '20%',
        itemStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: '#60a5fa' },
              { offset: 1, color: '#3b82f6' },
            ],
          },
          borderRadius: [4, 4, 0, 0],
        },
      },
      {
        name: '收藏量',
        type: 'bar',
        data: data.map((item) => item.favorites),
        barWidth: '20%',
        itemStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: '#f472b6' },
              { offset: 1, color: '#ec4899' },
            ],
          },
          borderRadius: [4, 4, 0, 0],
        },
      },
      {
        name: '分享量',
        type: 'bar',
        data: data.map((item) => item.shares),
        barWidth: '20%',
        itemStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: '#34d399' },
              { offset: 1, color: '#10b981' },
            ],
          },
          borderRadius: [4, 4, 0, 0],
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
