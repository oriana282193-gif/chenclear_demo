import ReactECharts from 'echarts-for-react';
import type { TourCityData } from '../types';

interface MapChartProps {
  data: TourCityData[];
}

export function MapChart({ data }: MapChartProps) {
  const option = {
    tooltip: {
      backgroundColor: 'rgba(30, 41, 59, 0.9)',
      borderColor: 'rgba(148, 163, 184, 0.2)',
      textStyle: { color: '#e2e8f0' },
      formatter: (params: { name: string; value: number; data: { shows: number; revenue: number; attendance: number } }) => {
        return `
          <div style="padding: 8px;">
            <div style="font-weight: bold; margin-bottom: 4px;">${params.name}</div>
            <div>演出场次: ${params.data.shows}场</div>
            <div>票房收入: ${(params.data.revenue / 10000).toFixed(0)}万元</div>
            <div>上座率: ${params.data.attendance}%</div>
          </div>
        `;
      },
    },
    geo: {
      map: 'china',
      roam: true,
      label: {
        show: true,
        color: '#94a3b8',
        fontSize: 10,
      },
      itemStyle: {
        areaColor: 'rgba(59, 130, 246, 0.1)',
        borderColor: 'rgba(148, 163, 184, 0.3)',
      },
      emphasis: {
        itemStyle: {
          areaColor: 'rgba(59, 130, 246, 0.3)',
        },
      },
    },
    series: [
      {
        name: '巡演城市',
        type: 'scatter',
        coordinateSystem: 'geo',
        data: data.map((item) => ({
          name: item.city,
          value: [item.lng, item.lat, item.revenue],
          shows: item.shows,
          revenue: item.revenue,
          attendance: item.attendance,
          symbolSize: Math.sqrt(item.revenue) / 100,
        })),
        symbolSize: (dataIndex: number) => {
          const item = data[dataIndex];
          return Math.sqrt(item.revenue) / 100;
        },
        itemStyle: {
          color: {
            type: 'radial',
            x: 0.5, y: 0.5, r: 0.5,
            colorStops: [
              { offset: 0, color: '#60a5fa' },
              { offset: 1, color: '#3b82f6' },
            ],
          },
          shadowBlur: 10,
          shadowColor: 'rgba(59, 130, 246, 0.5)',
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
