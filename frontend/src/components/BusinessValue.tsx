import { Section } from './Section';
import { MapChart } from '../charts/MapChart';
import { RadarChart } from '../charts/RadarChart';
import { ScoreCard } from '../charts/ScoreCard';
import type { TourCityData, RadarDimension, ScoreCardData } from '../types';

interface BusinessValueProps {
  tourCityData: TourCityData[];
  radarDimensions: RadarDimension[];
  scoreCardData: ScoreCardData;
}

export function BusinessValue({ tourCityData, radarDimensions, scoreCardData }: BusinessValueProps) {
  return (
    <Section title="商业价值评估" subtitle="Part 4 - 巡演分布与综合评分">
      <div className="grid grid-cols-3 gap-4">
        <div className="col-span-2 glass-card rounded-xl p-4">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-1 h-6 bg-gradient-to-b from-blue-500 to-cyan-500 rounded-full" />
            <h3 className="font-semibold text-white">城市巡演分布图</h3>
          </div>
          <div className="h-72">
            <MapChart data={tourCityData} />
          </div>
        </div>
        
        <div className="glass-card rounded-xl p-4">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-1 h-6 bg-gradient-to-b from-indigo-500 to-purple-500 rounded-full" />
            <h3 className="font-semibold text-white">五维度雷达图</h3>
          </div>
          <div className="h-72">
            <RadarChart data={radarDimensions} />
          </div>
        </div>
      </div>
      
      <div className="glass-card rounded-xl p-4 mt-4">
        <div className="flex items-center gap-3 mb-4">
          <div className="w-1 h-6 bg-gradient-to-b from-green-500 to-teal-500 rounded-full" />
          <h3 className="font-semibold text-white">综合总分卡</h3>
        </div>
        <div className="h-64">
          <ScoreCard data={scoreCardData} />
        </div>
      </div>
    </Section>
  );
}
