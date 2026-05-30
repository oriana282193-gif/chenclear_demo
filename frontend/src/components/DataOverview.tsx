import { Section } from './Section';
import { TrendChart } from '../charts/TrendChart';
import type { FanTrendData } from '../types';

interface DataOverviewProps {
  fanTrendData: FanTrendData[];
}

export function DataOverview({ fanTrendData }: DataOverviewProps) {
  const stats = [
    { label: '微博粉丝', value: '110万', color: '#e63946' },
    { label: '抖音粉丝', value: '185万', color: '#06d6a0' },
    { label: 'B站粉丝', value: '75万', color: '#ff6b6b' },
    { label: 'QQ音乐粉丝', value: '123万', color: '#10b981' },
  ];

  return (
    <Section title="数据概览" subtitle="Part 1 - 粉丝趋势与基础数据">
      <div className="grid grid-cols-4 gap-4 mb-6">
        {stats.map((stat) => (
          <div
            key={stat.label}
            className="glass-card rounded-xl p-4 text-center hover:scale-105 transition-transform"
          >
            <div className="text-2xl font-bold mb-1" style={{ color: stat.color }}>
              {stat.value}
            </div>
            <div className="text-xs text-slate-400">{stat.label}</div>
          </div>
        ))}
      </div>
      
      <div className="glass-card rounded-xl p-4">
        <div className="flex items-center gap-3 mb-4">
          <div className="w-1 h-6 bg-gradient-to-b from-blue-500 to-purple-500 rounded-full" />
          <h3 className="font-semibold text-white">粉丝趋势图</h3>
        </div>
        <div className="h-80">
          <TrendChart data={fanTrendData} />
        </div>
      </div>
    </Section>
  );
}
