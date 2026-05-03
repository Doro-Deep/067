import pygame
from settings import Settings


class GameState:
    """管理游戏状态的类"""
    
    def __init__(self, settings: Settings):
        """初始化游戏状态"""
        self.settings = settings
        
        # 游戏标志
        self.game_active = False  # 游戏是否正在进行
        self.game_over = False  # 游戏是否结束
        
        # 游戏统计
        self.lives = settings.ship_lives
        self.score = 0
        self.level = 1
        
        # 下一关所需分数
        self.next_level_score = settings.level_up_score
    
    def reset(self):
        """重置游戏状态"""
        self.game_active = False
        self.game_over = False
        self.lives = self.settings.ship_lives
        self.score = 0
        self.level = 1
        self.next_level_score = self.settings.level_up_score
        
        # 重置动态设置
        self.settings.initialize_dynamic_settings()
    
    def start_game(self):
        """开始游戏"""
        self.game_active = True
        self.game_over = False
        self.lives = self.settings.ship_lives
        self.score = 0
        self.level = 1
        self.next_level_score = self.settings.level_up_score
        
        # 重置动态设置
        self.settings.initialize_dynamic_settings()
    
    def increase_score(self, points: int):
        """增加分数"""
        self.score += points
    
    def decrease_lives(self, damage: int):
        """减少生命值"""
        self.lives -= damage
        if self.lives < 0:
            self.lives = 0
    
    def increase_level(self):
        """提升关卡"""
        self.level += 1
        self.next_level_score += self.settings.level_up_score
        
        # 增加游戏难度
        self.settings.increase_difficulty()
        
        # 重新设置生成事件的定时器
        # 注意：这里我们不直接修改定时器，因为main.py中使用的是静态设置
        # 实际上，对象生成时会使用settings中的动态速度因子
        
    def get_stats(self):
        """获取当前游戏统计信息"""
        return {
            'lives': self.lives,
            'score': self.score,
            'level': self.level,
            'next_level_score': self.next_level_score,
            'game_active': self.game_active,
            'game_over': self.game_over
        }
