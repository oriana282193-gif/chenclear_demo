import { Brain, Sparkles, Zap } from 'lucide-react';
import { Section } from './Section';
import { WordcloudChart } from '../charts/WordcloudChart';
import type { WordcloudData } from '../types';

interface AIApplicationProps {
  wordcloudData: WordcloudData[];
}

export function AIApplication({ wordcloudData }: AIApplicationProps) {
  const aiFeatures = [
    {
      icon: Brain,
      title: '情感分析',
      description: '基于AI技术对海量评论进行情感分类，精准把握粉丝情绪',
      color: 'from-blue-500 to-cyan-500',
    },
    {
      icon: Sparkles,
      title: '关键词提取',
      description: '自动提取评论中的高频关键词，洞察粉丝关注点',
      color: 'from-purple-500 to-pink-500',
    },
    {
      icon: Zap,
      title: '数据预测',
      description: '基于历史数据预测粉丝增长趋势和商业价值',
      color: 'from-orange-500 to-red-500',
    },
  ];

  return (
    <Section title="AI应用实践" subtitle="Part 5 - 人工智能赋能数据分析">
      <div className="grid grid-cols-3 gap-4 mb-6">
        {aiFeatures.map((feature) => (
          <div
            key={feature.title}
            className="glass-card rounded-xl p-5 hover:scale-105 transition-all"
          >
            <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${feature.color} flex items-center justify-center mb-4`}>
              <feature.icon className="w-6 h-6 text-white" />
            </div>
            <h3 className="font-semibold text-white mb-2">{feature.title}</h3>
            <p className="text-sm text-slate-400">{feature.description}</p>
          </div>
        ))}
      </div>
      
      <div className="glass-card rounded-xl p-4">
        <div className="flex items-center gap-3 mb-4">
          <div className="w-1 h-6 bg-gradient-to-b from-cyan-500 to-blue-500 rounded-full" />
          <h3 className="font-semibold text-white">AI词云图</h3>
          <span className="ml-auto text-xs px-2 py-1 rounded-full bg-purple-500/20 text-purple-300">
            由Claude AI生成
          </span>
        </div>
        <div className="h-80">
          <WordcloudChart data={wordcloudData} />
        </div>
      </div>
    </Section>
  );
}
