import pygame
import random
import math
from settings import Settings


class Spaceship(pygame.sprite.Sprite):
    """玩家控制的清洁飞船类"""
    
    def __init__(self, settings: Settings, image: pygame.Surface):
        """初始化飞船"""
        super().__init__()
        self.settings = settings
        
        # 设置飞船图像和位置
        self.image = pygame.transform.scale(image, (settings.ship_width, settings.ship_height))
        self.rect = self.image.get_rect()
        
        # 屏幕尺寸
        self.screen_width = settings.screen_width
        self.screen_height = settings.screen_height
        
        # 初始位置：屏幕底部中央
        self.rect.centerx = self.screen_width // 2
        self.rect.bottom = self.screen_height - 20
        
        # 存储飞船的准确位置
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        
        # 移动标志
        self.moving_right = False
        self.moving_left = False
        self.moving_up = False
        self.moving_down = False
        
        # 速度
        self.speed = settings.ship_speed
    
    def update(self, keys):
        """更新飞船位置"""
        # 检查移动状态
        self.moving_right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
        self.moving_left = keys[pygame.K_LEFT] or keys[pygame.K_a]
        self.moving_up = keys[pygame.K_UP] or keys[pygame.K_w]
        self.moving_down = keys[pygame.K_DOWN] or keys[pygame.K_s]
        
        # 更新位置
        if self.moving_right and self.rect.right < self.screen_width:
            self.x += self.speed
        if self.moving_left and self.rect.left > 0:
            self.x -= self.speed
        if self.moving_up and self.rect.top > 0:
            self.y -= self.speed
        if self.moving_down and self.rect.bottom < self.screen_height:
            self.y += self.speed
        
        # 根据self.x和self.y更新rect对象
        self.rect.x = self.x
        self.rect.y = self.y
    
    def reset(self):
        """重置飞船位置"""
        self.rect.centerx = self.screen_width // 2
        self.rect.bottom = self.screen_height - 20
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)


class FallingObject(pygame.sprite.Sprite):
    """下落物体的基类"""
    
    # 生成位置类型
    SPAWN_FULL_WIDTH = 0      # 全宽范围
    SPAWN_LEFT_EDGE = 1       # 左边缘区域
    SPAWN_RIGHT_EDGE = 2      # 右边缘区域
    SPAWN_LEFT_THIRD = 3      # 左三分之一
    SPAWN_RIGHT_THIRD = 4     # 右三分之一
    SPAWN_MIDDLE_THIRD = 5    # 中间三分之一
    
    # 移动模式
    MOVE_STRAIGHT_DOWN = 0      # 垂直下落
    MOVE_SLANT_LEFT = 1         # 向左斜下
    MOVE_SLANT_RIGHT = 2        # 向右斜下
    MOVE_SWAY = 3               # 左右摇摆
    MOVE_BOUNCE = 4             # 边界反弹
    MOVE_SINUSOIDAL = 5         # 正弦曲线
    MOVE_ZIGZAG = 6             # Z字形
    MOVE_ACCELERATE = 7         # 加速下落
    
    def __init__(self, settings: Settings, image: pygame.Surface, speed: float, width: int, height: int):
        """初始化下落物体"""
        super().__init__()
        self.settings = settings
        
        # 屏幕尺寸
        self.screen_width = settings.screen_width
        self.screen_height = settings.screen_height
        
        # 设置图像和位置
        self.image = pygame.transform.scale(image, (width, height))
        self.rect = self.image.get_rect()
        
        # 选择生成位置类型
        self.spawn_type = random.choices(
            [self.SPAWN_FULL_WIDTH, self.SPAWN_LEFT_EDGE, self.SPAWN_RIGHT_EDGE,
             self.SPAWN_LEFT_THIRD, self.SPAWN_RIGHT_THIRD, self.SPAWN_MIDDLE_THIRD],
            weights=[40, 15, 15, 10, 10, 10],
            k=1
        )[0]
        
        # 根据生成类型设置水平位置
        self._set_spawn_position(width, height)
        
        # 存储准确位置
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        
        # 速度
        self.base_speed = speed
        self.speed_factor = 1.0
        
        # 移动模式（在子类中设置）
        self.move_mode = self.MOVE_STRAIGHT_DOWN
        self.move_params = {}
    
    def _set_spawn_position(self, width: int, height: int):
        """根据生成类型设置水平位置"""
        if self.spawn_type == self.SPAWN_FULL_WIDTH:
            # 全宽范围随机
            self.rect.x = random.randint(0, self.screen_width - width)
        elif self.spawn_type == self.SPAWN_LEFT_EDGE:
            # 左边缘区域（左1/4范围）
            edge_width = self.screen_width // 4
            self.rect.x = random.randint(0, edge_width - width)
        elif self.spawn_type == self.SPAWN_RIGHT_EDGE:
            # 右边缘区域（右1/4范围）
            edge_width = self.screen_width // 4
            self.rect.x = random.randint(self.screen_width - edge_width, self.screen_width - width)
        elif self.spawn_type == self.SPAWN_LEFT_THIRD:
            # 左三分之一
            third_width = self.screen_width // 3
            self.rect.x = random.randint(0, third_width - width)
        elif self.spawn_type == self.SPAWN_RIGHT_THIRD:
            # 右三分之一
            third_width = self.screen_width // 3
            self.rect.x = random.randint(self.screen_width - third_width, self.screen_width - width)
        elif self.spawn_type == self.SPAWN_MIDDLE_THIRD:
            # 中间三分之一
            third_width = self.screen_width // 3
            self.rect.x = random.randint(third_width, self.screen_width - third_width - width)
        
        # 初始Y位置在屏幕上方
        self.rect.y = -height
    
    def _update_movement(self):
        """根据移动模式更新位置"""
        if self.move_mode == self.MOVE_STRAIGHT_DOWN:
            # 垂直下落
            self.y += self.base_speed * self.speed_factor
        
        elif self.move_mode == self.MOVE_SLANT_LEFT:
            # 向左斜下
            self.y += self.base_speed * self.speed_factor
            self.x -= self.move_params.get('horizontal_speed', 1.5)
        
        elif self.move_mode == self.MOVE_SLANT_RIGHT:
            # 向右斜下
            self.y += self.base_speed * self.speed_factor
            self.x += self.move_params.get('horizontal_speed', 1.5)
        
        elif self.move_mode == self.MOVE_SWAY:
            # 左右摇摆
            self.y += self.base_speed * self.speed_factor
            sway_speed = self.move_params.get('sway_speed', 2.0)
            sway_range = self.move_params.get('sway_range', 50)
            
            # 使用时间偏移来控制摇摆
            if 'time' not in self.move_params:
                self.move_params['time'] = 0
            self.move_params['time'] += 0.05
            
            # 正弦摇摆
            sway_offset = math.sin(self.move_params['time'] * sway_speed) * sway_range
            # 以初始位置为中心摇摆
            if 'initial_x' not in self.move_params:
                self.move_params['initial_x'] = self.x
            self.x = self.move_params['initial_x'] + sway_offset
        
        elif self.move_mode == self.MOVE_BOUNCE:
            # 边界反弹
            self.y += self.base_speed * self.speed_factor
            self.x += self.move_params.get('horizontal_speed', 2)
            
            # 边界反弹
            if self.rect.left <= 0 or self.rect.right >= self.screen_width:
                self.move_params['horizontal_speed'] = -self.move_params.get('horizontal_speed', 2)
        
        elif self.move_mode == self.MOVE_SINUSOIDAL:
            # 正弦曲线移动
            self.y += self.base_speed * self.speed_factor
            
            if 'time' not in self.move_params:
                self.move_params['time'] = 0
            self.move_params['time'] += 0.03
            
            if 'initial_x' not in self.move_params:
                self.move_params['initial_x'] = self.x
            
            amplitude = self.move_params.get('amplitude', 80)
            frequency = self.move_params.get('frequency', 1.5)
            
            self.x = self.move_params['initial_x'] + math.sin(self.move_params['time'] * frequency) * amplitude
        
        elif self.move_mode == self.MOVE_ZIGZAG:
            # Z字形移动
            self.y += self.base_speed * self.speed_factor
            
            if 'zigzag_direction' not in self.move_params:
                self.move_params['zigzag_direction'] = random.choice([-1, 1])
            if 'zigzag_counter' not in self.move_params:
                self.move_params['zigzag_counter'] = 0
            if 'zigzag_interval' not in self.move_params:
                self.move_params['zigzag_interval'] = random.randint(30, 60)
            
            zigzag_speed = self.move_params.get('zigzag_speed', 3)
            
            self.x += self.move_params['zigzag_direction'] * zigzag_speed
            self.move_params['zigzag_counter'] += 1
            
            # 每隔一段时间改变方向
            if self.move_params['zigzag_counter'] >= self.move_params['zigzag_interval']:
                self.move_params['zigzag_direction'] *= -1
                self.move_params['zigzag_counter'] = 0
        
        elif self.move_mode == self.MOVE_ACCELERATE:
            # 加速下落
            if 'acceleration' not in self.move_params:
                self.move_params['acceleration'] = 0.02
            if 'current_speed' not in self.move_params:
                self.move_params['current_speed'] = self.base_speed * self.speed_factor * 0.5
            
            self.move_params['current_speed'] += self.move_params['acceleration']
            # 限制最大速度
            max_speed = self.base_speed * self.speed_factor * 3
            if self.move_params['current_speed'] > max_speed:
                self.move_params['current_speed'] = max_speed
            
            self.y += self.move_params['current_speed']
        
        # 更新rect位置
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
    
    def update(self):
        """更新物体位置"""
        self._update_movement()
        
        # 如果物体超出屏幕底部，删除它
        if self.rect.top > self.screen_height:
            self.kill()
        
        # 如果物体完全移出屏幕左右边界，也删除（防止无限循环）
        if self.rect.right < 0 or self.rect.left > self.screen_width:
            self.kill()


class Trash(FallingObject):
    """太空垃圾类"""
    
    def __init__(self, settings: Settings, image: pygame.Surface):
        """初始化太空垃圾"""
        super().__init__(settings, image, settings.trash_speed, settings.trash_width, settings.trash_height)
        self.speed_factor = settings.trash_speed_factor
        self.points = settings.trash_points
        
        # 垃圾的移动模式：相对简单
        trash_move_modes = [
            self.MOVE_STRAIGHT_DOWN,
            self.MOVE_SLANT_LEFT,
            self.MOVE_SLANT_RIGHT,
            self.MOVE_SWAY,
            self.MOVE_SINUSOIDAL,
        ]
        
        self.move_mode = random.choice(trash_move_modes)
        
        # 根据移动模式设置参数
        if self.move_mode == self.MOVE_SLANT_LEFT or self.move_mode == self.MOVE_SLANT_RIGHT:
            self.move_params['horizontal_speed'] = random.uniform(0.8, 2.5)
        elif self.move_mode == self.MOVE_SWAY:
            self.move_params['sway_speed'] = random.uniform(1.0, 3.0)
            self.move_params['sway_range'] = random.randint(30, 80)
        elif self.move_mode == self.MOVE_SINUSOIDAL:
            self.move_params['amplitude'] = random.randint(50, 120)
            self.move_params['frequency'] = random.uniform(0.8, 2.0)


class Asteroid(FallingObject):
    """陨石类"""
    
    def __init__(self, settings: Settings, image: pygame.Surface):
        """初始化陨石"""
        super().__init__(settings, image, settings.asteroid_speed, settings.asteroid_width, settings.asteroid_height)
        self.speed_factor = settings.asteroid_speed_factor
        self.damage = settings.asteroid_damage
        
        # 陨石的移动模式：更复杂、更危险
        asteroid_move_modes = [
            self.MOVE_STRAIGHT_DOWN,
            self.MOVE_SLANT_LEFT,
            self.MOVE_SLANT_RIGHT,
            self.MOVE_BOUNCE,
            self.MOVE_ZIGZAG,
            self.MOVE_ACCELERATE,
        ]
        
        self.move_mode = random.choice(asteroid_move_modes)
        
        # 根据移动模式设置参数（陨石速度更快）
        if self.move_mode == self.MOVE_SLANT_LEFT or self.move_mode == self.MOVE_SLANT_RIGHT:
            self.move_params['horizontal_speed'] = random.uniform(1.5, 4.0)
        elif self.move_mode == self.MOVE_BOUNCE:
            self.move_params['horizontal_speed'] = random.choice([-3, -2.5, 2.5, 3, 3.5, -3.5])
        elif self.move_mode == self.MOVE_ZIGZAG:
            self.move_params['zigzag_speed'] = random.uniform(2.5, 5.0)
            self.move_params['zigzag_interval'] = random.randint(20, 50)
        elif self.move_mode == self.MOVE_ACCELERATE:
            self.move_params['acceleration'] = random.uniform(0.02, 0.05)


class Satellite(FallingObject):
    """故障卫星类"""
    
    def __init__(self, settings: Settings, image: pygame.Surface):
        """初始化故障卫星"""
        super().__init__(settings, image, settings.satellite_speed, settings.satellite_width, settings.satellite_height)
        self.speed_factor = settings.satellite_speed_factor
        self.damage = settings.satellite_damage
        
        # 卫星会旋转
        self.angle = 0
        self.original_image = self.image.copy()
        
        # 卫星的移动模式：中等难度，有特殊轨迹
        satellite_move_modes = [
            self.MOVE_STRAIGHT_DOWN,
            self.MOVE_SLANT_LEFT,
            self.MOVE_SLANT_RIGHT,
            self.MOVE_SINUSOIDAL,
            self.MOVE_BOUNCE,
        ]
        
        self.move_mode = random.choice(satellite_move_modes)
        
        # 根据移动模式设置参数
        if self.move_mode == self.MOVE_SLANT_LEFT or self.move_mode == self.MOVE_SLANT_RIGHT:
            self.move_params['horizontal_speed'] = random.uniform(1.0, 3.0)
        elif self.move_mode == self.MOVE_SINUSOIDAL:
            self.move_params['amplitude'] = random.randint(60, 150)
            self.move_params['frequency'] = random.uniform(0.5, 1.5)
        elif self.move_mode == self.MOVE_BOUNCE:
            self.move_params['horizontal_speed'] = random.choice([-2, -1.5, 1.5, 2, 2.5, -2.5])
        
        # 旋转速度
        self.rotation_speed = random.choice([1, 2, 3, 4, -1, -2, -3, -4])
    
    def update(self):
        """更新卫星位置（添加旋转效果）"""
        # 先更新位置
        self._update_movement()
        
        # 旋转
        self.angle += self.rotation_speed
        if self.angle >= 360:
            self.angle -= 360
        elif self.angle <= -360:
            self.angle += 360
        
        # 旋转图像
        self.image = pygame.transform.rotate(self.original_image, self.angle)
        # 保持中心位置不变
        center = (int(self.x) + self.rect.width // 2, int(self.y) + self.rect.height // 2)
        self.rect = self.image.get_rect()
        self.rect.center = center
        
        # 如果物体超出屏幕底部，删除它
        if self.rect.top > self.screen_height:
            self.kill()
        
        # 如果物体完全移出屏幕左右边界，也删除
        if self.rect.right < 0 or self.rect.left > self.screen_width:
            self.kill()
