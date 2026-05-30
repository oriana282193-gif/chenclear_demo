import * as XLSX from 'xlsx';
import type {
  FanTrendData,
  SongHotData,
  SentimentTimeData,
  TourCityData,
  RadarDimension,
  WordcloudData,
  ScoreCardData,
  ArtistInfo
} from '../types';

interface RawArtistInfo {
  歌手名称?: string;
  艺名?: string;
  出道时间?: string;
  所属公司?: string;
  音乐风格?: string;
  总粉丝数?: number;
}

interface RawSongData {
  歌曲名称?: string;
  歌曲名?: string;
  歌名?: string;
  播放量?: number;
  收藏量?: number;
  分享量?: number;
  发行日期?: string;
}

interface RawCommentData {
  日期?: string;
  正面评论?: number;
  中性评论?: number;
  负面评论?: number;
  正面?: number;
  中性?: number;
  负面?: number;
}

function readExcelSheet(filePath: string, sheetName: string) {
  const workbook = XLSX.readFile(filePath);
  const sheet = workbook.Sheets[sheetName];
  return XLSX.utils.sheet_to_json(sheet);
}

export async function loadArtistData(): Promise<{
  artistInfo: ArtistInfo;
  songHotData: SongHotData[];
  sentimentTimeData: SentimentTimeData[];
  tourCityData: TourCityData[];
  radarDimensions: RadarDimension[];
  wordcloudData: WordcloudData[];
  scoreCardData: ScoreCardData;
}> {
  const filePath = './netease_artist_data.xlsx';
  
  let artistInfo: ArtistInfo = {
    name: '陈一豪clear',
    debutDate: '2020-06-15',
    company: '星空娱乐',
    genres: ['流行', 'R&B', '电子', '抒情'],
    totalFans: 2860000
  };

  let songHotData: SongHotData[] = [];
  let sentimentTimeData: SentimentTimeData[] = [];
  let tourCityData: TourCityData[] = [];
  let radarDimensions: RadarDimension[] = [
    { name: '歌唱实力', value: 8.5 },
    { name: '舞台表现', value: 9.0 },
    { name: '粉丝号召力', value: 8.8 },
    { name: '商业价值', value: 8.2 },
    { name: '发展潜力', value: 9.2 },
  ];
  let wordcloudData: WordcloudData[] = [];
  let scoreCardData: ScoreCardData = {
    total: 87,
    heat: 89,
    stickiness: 85,
    business: 84,
    potential: 92,
  };

  try {
    const sheetNames = ['歌手基本信息', '热门歌曲', '歌曲详情', '评论数统计', '热门评论', 'Sheet1', 'Sheet2', 'Sheet3', 'Sheet4', 'Sheet5'];
    
    for (const sheetName of sheetNames) {
      try {
        const data = readExcelSheet(filePath, sheetName);
        
        if (sheetName === '歌手基本信息' || sheetName === 'Sheet1') {
          const rawData = data as RawArtistInfo[];
          if (rawData.length > 0) {
            const row = rawData[0];
            artistInfo = {
              name: row.歌手名称 || row.艺名 || '陈一豪clear',
              debutDate: row.出道时间 || '2020-06-15',
              company: row.所属公司 || '星空娱乐',
              genres: row.音乐风格 ? row.音乐风格.split(/[,，]/).map(s => s.trim()) : ['流行', 'R&B'],
              totalFans: row.总粉丝数 || 2860000
            };
          }
        }

        if (sheetName === '热门歌曲' || sheetName === '歌曲详情' || sheetName === 'Sheet2') {
          const rawData = data as RawSongData[];
          if (rawData.length > 0) {
            songHotData = rawData.map(row => ({
              name: row.歌曲名称 || row.歌曲名 || row.歌名 || '未知歌曲',
              plays: row.播放量 || 0,
              favorites: row.收藏量 || 0,
              shares: row.分享量 || 0,
            }));
          }
        }

        if (sheetName === '评论数统计' || sheetName === 'Sheet3') {
          const rawData = data as RawCommentData[];
          if (rawData.length > 0) {
            sentimentTimeData = rawData.map(row => ({
              date: row.日期 || '',
              positive: row.正面评论 || row.正面 || 70,
              neutral: row.中性评论 || row.中性 || 20,
              negative: row.负面评论 || row.负面 || 10,
            }));
          }
        }

        if (sheetName === '热门评论' || sheetName === 'Sheet4') {
          const rawData = data as { 关键词?: string; 词频?: number; 词汇?: string; 次数?: number }[];
          if (rawData.length > 0) {
            wordcloudData = rawData.map(row => ({
              name: row.关键词 || row.词汇 || '未知',
              value: row.词频 || row.次数 || 50,
            }));
          }
        }
      } catch (e) {
        console.warn(`无法读取工作表: ${sheetName}`);
      }
    }

    if (songHotData.length === 0) {
      songHotData = generateMockSongData();
    }
    if (sentimentTimeData.length === 0) {
      sentimentTimeData = generateMockSentimentData();
    }
    if (wordcloudData.length === 0) {
      wordcloudData = generateMockWordcloudData();
    }

  } catch (error) {
    console.warn('无法读取Excel文件，使用模拟数据:', error);
    songHotData = generateMockSongData();
    sentimentTimeData = generateMockSentimentData();
    wordcloudData = generateMockWordcloudData();
  }

  return {
    artistInfo,
    songHotData,
    sentimentTimeData,
    tourCityData,
    radarDimensions,
    wordcloudData,
    scoreCardData,
  };
}

function generateMockSongData(): SongHotData[] {
  return [
    { name: '夜曲', plays: 25800000, favorites: 1250000, shares: 380000 },
    { name: '光年之外', plays: 18900000, favorites: 920000, shares: 280000 },
    { name: '追光者', plays: 15600000, favorites: 780000, shares: 240000 },
    { name: '晴天', plays: 14200000, favorites: 710000, shares: 210000 },
    { name: '遇见', plays: 11800000, favorites: 590000, shares: 180000 },
    { name: '后来', plays: 10500000, favorites: 520000, shares: 160000 },
    { name: '小幸运', plays: 9200000, favorites: 460000, shares: 140000 },
    { name: '告白气球', plays: 8100000, favorites: 400000, shares: 120000 },
    { name: '最美的期待', plays: 7200000, favorites: 360000, shares: 110000 },
    { name: '刚好遇见你', plays: 6500000, favorites: 320000, shares: 98000 },
  ];
}

function generateMockSentimentData(): SentimentTimeData[] {
  return Array.from({ length: 30 }, (_, i) => {
    const basePositive = 72 + Math.random() * 10;
    const baseNeutral = 18 + Math.random() * 8;
    return {
      date: `05-${String(i + 1).padStart(2, '0')}`,
      positive: Math.round(basePositive * 10) / 10,
      neutral: Math.round(baseNeutral * 10) / 10,
      negative: Math.round((100 - basePositive - baseNeutral) * 10) / 10,
    };
  });
}

function generateMockWordcloudData(): WordcloudData[] {
  return [
    { name: '陈一豪', value: 100 },
    { name: 'clear', value: 85 },
    { name: '夜曲', value: 78 },
    { name: '光年之外', value: 72 },
    { name: '追光者', value: 68 },
    { name: '音乐', value: 65 },
    { name: '演唱会', value: 62 },
    { name: '舞台', value: 58 },
    { name: '粉丝', value: 55 },
    { name: '好听', value: 52 },
    { name: '实力', value: 48 },
    { name: '帅气', value: 45 },
    { name: '才华', value: 42 },
    { name: '支持', value: 40 },
    { name: '爱你', value: 38 },
    { name: '新歌', value: 35 },
    { name: '专辑', value: 32 },
    { name: 'live', value: 30 },
    { name: '天籁', value: 28 },
    { name: '感动', value: 25 },
    { name: '治愈', value: 23 },
    { name: '正能量', value: 20 },
    { name: '梦想', value: 18 },
    { name: '坚持', value: 15 },
    { name: '未来', value: 12 },
  ];
}

export function generateFanTrendData(): FanTrendData[] {
  return [
    { date: '2025-06', weibo: 450000, douyin: 890000, bilibili: 230000, qqMusic: 520000 },
    { date: '2025-07', weibo: 480000, douyin: 950000, bilibili: 250000, qqMusic: 560000 },
    { date: '2025-08', weibo: 520000, douyin: 1020000, bilibili: 280000, qqMusic: 610000 },
    { date: '2025-09', weibo: 560000, douyin: 1080000, bilibili: 310000, qqMusic: 650000 },
    { date: '2025-10', weibo: 610000, douyin: 1150000, bilibili: 350000, qqMusic: 700000 },
    { date: '2025-11', weibo: 680000, douyin: 1250000, bilibili: 400000, qqMusic: 780000 },
    { date: '2025-12', weibo: 750000, douyin: 1380000, bilibili: 460000, qqMusic: 860000 },
    { date: '2026-01', weibo: 820000, douyin: 1480000, bilibili: 520000, qqMusic: 940000 },
    { date: '2026-02', weibo: 880000, douyin: 1550000, bilibili: 570000, qqMusic: 1000000 },
    { date: '2026-03', weibo: 950000, douyin: 1650000, bilibili: 630000, qqMusic: 1080000 },
    { date: '2026-04', weibo: 1020000, douyin: 1750000, bilibili: 690000, qqMusic: 1150000 },
    { date: '2026-05', weibo: 1100000, douyin: 1850000, bilibili: 750000, qqMusic: 1230000 },
  ];
}

export function generateTourCityData(): TourCityData[] {
  return [
    { city: '北京', lat: 39.9042, lng: 116.4074, shows: 8, revenue: 12800000, attendance: 95 },
    { city: '上海', lat: 31.2304, lng: 121.4737, shows: 8, revenue: 13500000, attendance: 96 },
    { city: '广州', lat: 23.1291, lng: 113.2644, shows: 6, revenue: 9200000, attendance: 93 },
    { city: '深圳', lat: 22.5431, lng: 114.0579, shows: 6, revenue: 8800000, attendance: 94 },
    { city: '杭州', lat: 30.2741, lng: 120.1552, shows: 4, revenue: 6100000, attendance: 92 },
    { city: '成都', lat: 30.5728, lng: 104.0668, shows: 4, revenue: 5800000, attendance: 91 },
    { city: '武汉', lat: 30.5928, lng: 114.3055, shows: 3, revenue: 4200000, attendance: 89 },
    { city: '南京', lat: 32.0603, lng: 118.7969, shows: 3, revenue: 4000000, attendance: 90 },
    { city: '西安', lat: 34.3416, lng: 108.9398, shows: 3, revenue: 3800000, attendance: 88 },
    { city: '重庆', lat: 29.4316, lng: 106.9123, shows: 3, revenue: 3600000, attendance: 87 },
  ];
}
