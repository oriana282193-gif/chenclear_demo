export interface FanTrendData {
  date: string;
  weibo: number;
  douyin: number;
  bilibili: number;
  qqMusic: number;
}

export interface SongHotData {
  name: string;
  plays: number;
  favorites: number;
  shares: number;
}

export interface SentimentTimeData {
  date: string;
  positive: number;
  neutral: number;
  negative: number;
}

export interface TourCityData {
  city: string;
  lat: number;
  lng: number;
  shows: number;
  revenue: number;
  attendance: number;
}

export interface RadarDimension {
  name: string;
  value: number;
}

export interface WordcloudData {
  name: string;
  value: number;
}

export interface ScoreCardData {
  total: number;
  heat: number;
  stickiness: number;
  business: number;
  potential: number;
}

export interface ArtistInfo {
  name: string;
  debutDate: string;
  company: string;
  genres: string[];
  totalFans: number;
}
