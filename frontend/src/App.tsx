import { useState, useEffect } from 'react';
import { Header } from './components/Header';
import { DataOverview } from './components/DataOverview';
import { HotAnalysis } from './components/HotAnalysis';
import { FanSticky } from './components/FanSticky';
import { BusinessValue } from './components/BusinessValue';
import { AIApplication } from './components/AIApplication';
import { loadArtistData, generateFanTrendData, generateTourCityData } from './utils/dataLoader';

function App() {
  const [data, setData] = useState<Awaited<ReturnType<typeof loadArtistData>> | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchData() {
      try {
        const loadedData = await loadArtistData();
        setData(loadedData);
        setLoading(false);
      } catch (err) {
        console.error('加载数据失败:', err);
        setError(err instanceof Error ? err.message : '加载数据失败');
        setLoading(false);
      }
    }
    fetchData();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center" 
           style={{ background: 'linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%)' }}>
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-4 border-blue-500 border-t-transparent mx-auto mb-4"></div>
          <p className="text-slate-400">正在加载数据...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center" 
           style={{ background: 'linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%)' }}>
        <div className="text-center text-red-400">
          <p>加载数据时出错</p>
          <p className="text-sm mt-2 text-slate-500">{error}</p>
        </div>
      </div>
    );
  }

  if (!data) {
    return null;
  }

  const { artistInfo, songHotData, sentimentTimeData, tourCityData, radarDimensions, wordcloudData, scoreCardData } = data;
  const fanTrendData = generateFanTrendData();
  const finalTourData = tourCityData.length > 0 ? tourCityData : generateTourCityData();
  
  const sentimentDistribution = sentimentTimeData.length > 0 ? {
    positive: sentimentTimeData.reduce((sum, item) => sum + item.positive, 0) / sentimentTimeData.length,
    neutral: sentimentTimeData.reduce((sum, item) => sum + item.neutral, 0) / sentimentTimeData.length,
    negative: sentimentTimeData.reduce((sum, item) => sum + item.negative, 0) / sentimentTimeData.length,
  } : { positive: 76.5, neutral: 18.3, negative: 5.2 };

  return (
    <div className="min-h-screen p-6 lg:p-8">
      <div className="max-w-7xl mx-auto">
        <Header artistInfo={artistInfo} />
        
        <DataOverview fanTrendData={fanTrendData} />
        
        <HotAnalysis
          songHotData={songHotData}
          sentimentDistribution={sentimentDistribution}
        />
        
        <FanSticky
          wordcloudData={wordcloudData}
          sentimentTimeData={sentimentTimeData}
        />
        
        <BusinessValue
          tourCityData={finalTourData}
          radarDimensions={radarDimensions}
          scoreCardData={scoreCardData}
        />
        
        <AIApplication wordcloudData={wordcloudData} />
        
        <footer className="text-center text-slate-500 text-sm py-8">
          <p>数据分析报告 - {artistInfo.name}</p>
          <p className="mt-1">数据来源：网易云音乐爬虫数据</p>
          <p className="mt-1">数据更新时间：{new Date().toLocaleDateString('zh-CN')}</p>
        </footer>
      </div>
    </div>
  );
}

export default App;
