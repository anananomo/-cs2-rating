import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class HLTVScraper:
    def __init__(self):
        self.base_url = "https://www.hltv.org"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.player_id = 11893  # sh1ro 的 HLTV ID
    
    def get_player_matches(self):
        """获取玩家的比赛数据"""
        try:
            # HLTV 玩家页面 URL
            player_url = f"{self.base_url}/player/{self.player_id}/sh1ro"
            
            logger.info(f"正在从 {player_url} 获取数据...")
            response = requests.get(player_url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 提取玩家基本信息
            player_data = self.extract_player_info(soup)
            
            # 提取最近比赛
            matches = self.extract_recent_matches(soup)
            
            return {
                'player_info': player_data,
                'recent_matches': matches,
                'scraped_at': datetime.now().isoformat()
            }
        
        except requests.exceptions.RequestException as e:
            logger.error(f"请求失败: {e}")
            return None
    
    def extract_player_info(self, soup):
        """提取玩家信息"""
        try:
            player_info = {}
            
            # 获取玩家名称
            name_elem = soup.find('h1', class_='playerNickname')
            if name_elem:
                player_info['name'] = name_elem.text.strip()
            
            # 获取评分
            rating_elem = soup.find('div', class_='ratingNumber')
            if rating_elem:
                player_info['rating'] = rating_elem.text.strip()
            
            # 获取队伍
            team_elem = soup.find('img', class_='teamLogo')
            if team_elem and team_elem.get('alt'):
                player_info['team'] = team_elem.get('alt')
            
            logger.info(f"玩家信息: {player_info}")
            return player_info
        
        except Exception as e:
            logger.error(f"提取玩家信息失败: {e}")
            return {}
    
    def extract_recent_matches(self, soup):
        """提取最近比赛"""
        try:
            matches = []
            
            # 查找比赛表格或列表
            match_rows = soup.find_all('tr', class_='bg-white')
            
            for row in match_rows[:20]:  # 获取最近20场比赛
                try:
                    match_data = {}
                    
                    # 比赛日期
                    date_elem = row.find('td', class_='date')
                    if date_elem:
                        match_data['date'] = date_elem.text.strip()
                    
                    # 对手队伍
                    team_elems = row.find_all('td', class_='team')
                    if len(team_elems) >= 2:
                        match_data['team1'] = team_elems[0].text.strip()
                        match_data['team2'] = team_elems[1].text.strip()
                    
                    # 比分
                    score_elem = row.find('td', class_='score')
                    if score_elem:
                        match_data['score'] = score_elem.text.strip()
                    
                    # 地图
                    map_elem = row.find('td', class_='map')
                    if map_elem:
                        match_data['map'] = map_elem.text.strip()
                    
                    # K/D/A 统计
                    stats_elem = row.find('td', class_='stats')
                    if stats_elem:
                        match_data['stats'] = stats_elem.text.strip()
                    
                    if match_data:
                        matches.append(match_data)
                
                except Exception as e:
                    logger.warning(f"提取单个比赛数据失败: {e}")
                    continue
            
            logger.info(f"成功提取 {len(matches)} 场比赛数据")
            return matches
        
        except Exception as e:
            logger.error(f"提取比赛数据失败: {e}")
            return []
    
    def save_to_json(self, data, filename='sh1ro_matches.json'):
        """保存数据到 JSON 文件"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info(f"数据已保存到 {filename}")
            return True
        except Exception as e:
            logger.error(f"保存文件失败: {e}")
            return False
    
    def print_summary(self, data):
        """打印数据摘要"""
        if not data:
            logger.error("没有数据可显示")
            return
        
        print("\n" + "="*50)
        print("SH1RO 比赛数据摘要")
        print("="*50)
        
        player_info = data.get('player_info', {})
        print(f"\n玩家名称: {player_info.get('name', 'N/A')}")
        print(f"当前队伍: {player_info.get('team', 'N/A')}")
        print(f"评分: {player_info.get('rating', 'N/A')}")
        
        matches = data.get('recent_matches', [])
        print(f"\n最近 {len(matches)} 场比赛:")
        print("-"*50)
        
        for i, match in enumerate(matches[:5], 1):  # 显示最近5场
            print(f"\n比赛 {i}:")
            print(f"  日期: {match.get('date', 'N/A')}")
            print(f"  对阵: {match.get('team1', 'N/A')} vs {match.get('team2', 'N/A')}")
            print(f"  比分: {match.get('score', 'N/A')}")
            print(f"  地图: {match.get('map', 'N/A')}")
            print(f"  数据: {match.get('stats', 'N/A')}")
        
        print("\n" + "="*50)
        print(f"数据获取时间: {data.get('scraped_at', 'N/A')}")
        print("="*50 + "\n")


def main():
    scraper = HLTVScraper()
    
    # 获取数据
    data = scraper.get_player_matches()
    
    if data:
        # 保存到 JSON
        scraper.save_to_json(data)
        
        # 打印摘要
        scraper.print_summary(data)
    else:
        logger.error("无法获取数据，请检查网络连接或 HLTV 网站是否可访问")


if __name__ == "__main__":
    main()
