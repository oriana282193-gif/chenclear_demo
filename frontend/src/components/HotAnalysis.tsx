import { Section } from './Section';
import { BarChart } from '../charts/BarChart';
import { WaffleChart } from '../charts/WaffleChart';
import type { SongHotData } from '../types';

interface HotAnalysisProps {
  songHotData: SongHotData[];
  sentimentDistribution: { positive: number; neutral: number; negative: number };
}

export function HotAnalysis({ songHotData, sentimentDistribution }: HotAnalysisProps) {
  return (
    <Section title="平台热度分析" subtitle="Part 2 - 歌曲热度与评论情感">
      <div className="grid grid-cols-3 gap-4">
        <div className="col-span-2 glass-card rounded-xl p-4">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-1 h-6 bg-gradient-to-b from-pink-500 to-red-500 rounded-full" />
            <h3 className="font-semibold text-white">歌曲热度柱状图</h3>
          </div>
          <div className="h-72">
            <BarChart data={songHotData} />
          </div>
        </div>
        
        <div className="glass-card rounded-xl p-4">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-1 h-6 bg-gradient-to-b from-green-500 to-emerald-500 rounded-full" />
            <h3 className="font-semibold text-white">评论情感Waffle图</h3>
          </div>
          <div className="h-72">
            <WaffleChart
              positive={sentimentDistribution.positive}
              neutral={sentimentDistribution.neutral}
              negative={sentimentDistribution.negative}
            />
          </div>
        </div>
      </div>
    </Section>
  );
}
