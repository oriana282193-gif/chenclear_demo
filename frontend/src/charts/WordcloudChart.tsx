import ReactECharts from 'echarts-for-react';
import type { WordcloudData } from '../types';

interface WordcloudChartProps {
  data: WordcloudData[];
}

export function WordcloudChart({ data }: WordcloudChartProps) {
  const option = {
    tooltip: {
      backgroundColor: 'rgba(30, 41, 59, 0.9)',
      borderColor: 'rgba(148, 163, 184, 0.2)',
      textStyle: { color: '#e2e8f0' },
    },
    series: [
      {
        name: '粉丝关键词',
        type: 'wordCloud',
        gridSize: 8,
        shape: 'circle',
        width: '100%',
        height: '100%',
        drawOutOfBound: false,
        wordStyle: {
          fontFamily: 'Microsoft YaHei, sans-serif',
          fontWeight: 'bold',
          color: () => {
            const colors = ['#3b82f6', '#d946ef', '#22c55e', '#f59e0b', '#ef4444', '#8b5cf6'];
            return colors[Math.floor(Math.random() * colors.length)];
          },
        },
        emphasis: {
          focus: 'self',
          wordStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(59, 130, 246, 0.5)',
          },
        },
        data: data.map((item) => ({
          name: item.name,
          value: item.value,
        })),
      },
    ],
  };

  return (
    <div className="relative h-full w-full">
      <ReactECharts
        option={option}
        style={{ height: '100%', width: '100%' }}
        opts={{ renderer: 'canvas' }}
      />
      <div className="absolute bottom-3 right-3 px-3 py-1 rounded-full bg-gradient-to-r from-purple-500/30 to-blue-500/30 border border-purple-500/30">
        <span className="text-xs text-purple-300">由Claude AI生成</span>
      </div>
    </div>
  );
}
