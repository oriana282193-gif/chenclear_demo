import { User, Music, Calendar, Star } from 'lucide-react';
import type { ArtistInfo } from '../types';

interface HeaderProps {
  artistInfo: ArtistInfo;
}

export function Header({ artistInfo }: HeaderProps) {
  return (
    <header className="glass-card rounded-2xl p-6 mb-6 animate-fade-in">
      <div className="flex items-center gap-6">
        <div className="relative">
          <div className="w-24 h-24 rounded-2xl bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center glow-effect">
            <User className="w-12 h-12 text-white" />
          </div>
          <div className="absolute -bottom-2 -right-2 bg-gradient-to-r from-green-400 to-emerald-500 rounded-full px-3 py-1 flex items-center gap-1">
            <Star className="w-3 h-3 text-white fill-white" />
            <span className="text-xs font-bold text-white">认证歌手</span>
          </div>
        </div>
        
        <div className="flex-1">
          <h1 className="text-3xl font-bold text-gradient mb-2">{artistInfo.name}</h1>
          <p className="text-slate-400 mb-4">流行歌手 / 音乐制作人</p>
          
          <div className="flex flex-wrap gap-6">
            <div className="flex items-center gap-2">
              <Music className="w-4 h-4 text-blue-400" />
              <span className="text-sm text-slate-300">风格：{artistInfo.genres.join('、')}</span>
            </div>
            <div className="flex items-center gap-2">
              <Calendar className="w-4 h-4 text-purple-400" />
              <span className="text-sm text-slate-300">出道时间：{artistInfo.debutDate}</span>
            </div>
          </div>
        </div>
        
        <div className="text-right">
          <div className="text-4xl font-bold text-gradient">
            {(artistInfo.totalFans / 10000).toFixed(0)}万
          </div>
          <div className="text-sm text-slate-400">总粉丝数</div>
        </div>
      </div>
    </header>
  );
}
