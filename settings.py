class Settings:
    """存储游戏所有设置的类"""
    
    def __init__(self):
        """初始化游戏的静态设置"""
        # 屏幕设置
        self.screen_width = 800
        self.screen_height = 600
        self.bg_color = (0, 0, 30)  # 深蓝色背景
        
        # 星星背景
        self.star_count = 100
        self.star_color = (200, 200, 255)
        
        # 帧率
        self.fps = 60
        
        # 字体设置
        self.font_size = 24
        self.title_font_size = 48
        self.text_color = (255, 255, 255)
        self.title_color = (100, 200, 255)
        self.danger_color = (255, 100, 100)
        
        # 飞船设置
        self.ship_speed = 5
        self.ship_width = 50
        self.ship_height = 60
        self.ship_lives = 3
        
        # 垃圾设置
        self.trash_speed = 2
        self.trash_width = 30
        self.trash_height = 30
        self.trash_points = 10
        
        # 陨石设置
        self.asteroid_speed = 4
        self.asteroid_width = 40
        self.asteroid_height = 40
        self.asteroid_damage = 1
        
        # 卫星设置
        self.satellite_speed = 3
        self.satellite_width = 45
        self.satellite_height = 45
        self.satellite_damage = 1
        
        # 生成延迟（毫秒）
        self.trash_spawn_delay = 1000
        self.asteroid_spawn_delay = 2000
        self.satellite_spawn_delay = 3000
        
        # 游戏难度设置
        self.level_up_score = 200  # 每200分升一级
        self.speed_scale = 1.2  # 速度增长因子
        self.spawn_rate_scale = 0.9  # 生成间隔缩短因子
        
        # 动态设置
        self.initialize_dynamic_settings()
    
    def initialize_dynamic_settings(self):
        """初始化随游戏进行而变化的设置"""
        self.ship_speed_factor = 1.0
        self.trash_speed_factor = 1.0
        self.asteroid_speed_factor = 1.0
        self.satellite_speed_factor = 1.0
        
        self.trash_spawn_delay_current = self.trash_spawn_delay
        self.asteroid_spawn_delay_current = self.asteroid_spawn_delay
        self.satellite_spawn_delay_current = self.satellite_spawn_delay
    
    def increase_difficulty(self):
        """增加游戏难度"""
        self.trash_speed_factor *= self.speed_scale
        self.asteroid_speed_factor *= self.speed_scale
        self.satellite_speed_factor *= self.speed_scale
        
        self.trash_spawn_delay_current = int(self.trash_spawn_delay_current * self.spawn_rate_scale)
        self.asteroid_spawn_delay_current = int(self.asteroid_spawn_delay_current * self.spawn_rate_scale)
        self.satellite_spawn_delay_current = int(self.satellite_spawn_delay_current * self.spawn_rate_scale)
        
        # 限制最小延迟
        self.trash_spawn_delay_current = max(self.trash_spawn_delay_current, 300)
        self.asteroid_spawn_delay_current = max(self.asteroid_spawn_delay_current, 800)
        self.satellite_spawn_delay_current = max(self.satellite_spawn_delay_current, 1200)
