import ReactECharts from 'echarts-for-react';

interface WaffleChartProps {
  positive: number;
  neutral: number;
  negative: number;
}

export function WaffleChart({ positive, neutral, negative }: WaffleChartProps) {
  const total = positive + neutral + negative;
  const positiveRatio = positive / total;
  const neutralRatio = neutral / total;
  
  const gridSize = 10;
  const data: { value: number; itemStyle: { color: string } }[] = [];
  
  for (let i = 0; i < gridSize; i++) {
    for (let j = 0; j < gridSize; j++) {
      const index = i * gridSize + j;
      const ratio = (index + 1) / (gridSize * gridSize);
      
      let color = '#ef4444';
      if (ratio <= positiveRatio) {
        color = '#22c55e';
      } else if (ratio <= positiveRatio + neutralRatio) {
        color = '#f59e0b';
      }
      
      data.push({
        value: 1,
        itemStyle: { color },
      });
    }
  }

  const option = {
    tooltip: {
      backgroundColor: 'rgba(30, 41, 59, 0.9)',
      borderColor: 'rgba(148, 163, 184, 0.2)',
      textStyle: { color: '#e2e8f0' },
    },
    legend: {
      data: ['正面', '中性', '负面'],
      textStyle: { color: '#94a3b8' },
      bottom: 0,
    },
    grid: {
      left: '10%',
      right: '10%',
      top: '10%',
      bottom: '20%',
    },
    xAxis: {
      type: 'category',
      data: Array.from({ length: gridSize }, (_, i) => `${i + 1}`),
      axisLine: { show: false },
      axisLabel: { show: false },
      splitArea: { show: false },
    },
    yAxis: {
      type: 'category',
      data: Array.from({ length: gridSize }, (_, i) => `${i + 1}`),
      axisLine: { show: false },
      axisLabel: { show: false },
      splitArea: { show: false },
    },
    visualMap: {
      show: false,
    },
    series: [
      {
        name: '情感分布',
        type: 'heatmap',
        data: data.map((item, index) => {
          const x = index % gridSize;
          const y = Math.floor(index / gridSize);
          return [x, y, item.value, { color: item.itemStyle.color }];
        }),
        label: { show: false },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(0, 0, 0, 0.5)',
          },
        },
        itemStyle: {
          borderRadius: 3,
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
