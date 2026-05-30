import { Section } from './Section';
import { WordcloudChart } from '../charts/WordcloudChart';
import { HeatmapChart } from '../charts/HeatmapChart';
import type { WordcloudData, SentimentTimeData } from '../types';

interface FanStickyProps {
  wordcloudData: WordcloudData[];
  sentimentTimeData: SentimentTimeData[];
}

export function FanSticky({ wordcloudData, sentimentTimeData }: FanStickyProps) {
  return (
    <Section title="粉丝粘性分析" subtitle="Part 3 - 粉丝关键词与情感变化">
      <div className="grid grid-cols-2 gap-4">
        <div className="glass-card rounded-xl p-4">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-1 h-6 bg-gradient-to-b from-purple-500 to-pink-500 rounded-full" />
            <h3 className="font-semibold text-white">AI词云图</h3>
          </div>
          <div className="h-80">
            <WordcloudChart data={wordcloudData} />
          </div>
        </div>
        
        <div className="glass-card rounded-xl p-4">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-1 h-6 bg-gradient-to-b from-orange-500 to-red-500 rounded-full" />
            <h3 className="font-semibold text-white">评论情感色阶图</h3>
          </div>
          <div className="h-80">
            <HeatmapChart data={sentimentTimeData} />
          </div>
        </div>
      </div>
    </Section>
  );
}
