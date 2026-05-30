import ReactECharts from 'echarts-for-react';
import type { FanTrendData } from '../types';

interface TrendChartProps {
  data: FanTrendData[];
}

export function TrendChart({ data }: TrendChartProps) {
  const option = {
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(30, 41, 59, 0.9)',
      borderColor: 'rgba(148, 163, 184, 0.2)',
      textStyle: { color: '#e2e8f0' },
      axisPointer: { type: 'cross', crossStyle: { color: '#64748b' } },
    },
    legend: {
      data: ['微博', '抖音', 'B站', 'QQ音乐'],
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
      data: data.map((item) => item.date),
      axisLine: { lineStyle: { color: '#475569' } },
      axisLabel: { color: '#94a3b8', rotate: 30 },
    },
    yAxis: {
      type: 'value',
      name: '粉丝数(万)',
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
        name: '微博',
        type: 'line',
        data: data.map((item) => item.weibo),
        smooth: true,
        lineStyle: { width: 3, color: '#e63946' },
        itemStyle: { color: '#e63946' },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(230, 57, 70, 0.3)' },
              { offset: 1, color: 'rgba(230, 57, 70, 0.05)' },
            ],
          },
        },
      },
      {
        name: '抖音',
        type: 'line',
        data: data.map((item) => item.douyin),
        smooth: true,
        lineStyle: { width: 3, color: '#06d6a0' },
        itemStyle: { color: '#06d6a0' },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(6, 214, 160, 0.3)' },
              { offset: 1, color: 'rgba(6, 214, 160, 0.05)' },
            ],
          },
        },
      },
      {
        name: 'B站',
        type: 'line',
        data: data.map((item) => item.bilibili),
        smooth: true,
        lineStyle: { width: 3, color: '#ff6b6b' },
        itemStyle: { color: '#ff6b6b' },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(255, 107, 107, 0.3)' },
              { offset: 1, color: 'rgba(255, 107, 107, 0.05)' },
            ],
          },
        },
      },
      {
        name: 'QQ音乐',
        type: 'line',
        data: data.map((item) => item.qqMusic),
        smooth: true,
        lineStyle: { width: 3, color: '#10b981' },
        itemStyle: { color: '#10b981' },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(16, 185, 129, 0.3)' },
              { offset: 1, color: 'rgba(16, 185, 129, 0.05)' },
            ],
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
