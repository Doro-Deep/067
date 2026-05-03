import pygame
import random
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
        
        # 初始位置：屏幕底部中央
        self.screen_rect = pygame.display.get_surface().get_rect()
        self.rect.centerx = self.screen_rect.centerx
        self.rect.bottom = self.screen_rect.bottom - 20
        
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
        if self.moving_right and self.rect.right < self.screen_rect.right:
            self.x += self.speed
        if self.moving_left and self.rect.left > 0:
            self.x -= self.speed
        if self.moving_up and self.rect.top > 0:
            self.y -= self.speed
        if self.moving_down and self.rect.bottom < self.screen_rect.bottom:
            self.y += self.speed
        
        # 根据self.x和self.y更新rect对象
        self.rect.x = self.x
        self.rect.y = self.y
    
    def reset(self):
        """重置飞船位置"""
        self.rect.centerx = self.screen_rect.centerx
        self.rect.bottom = self.screen_rect.bottom - 20
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)


class FallingObject(pygame.sprite.Sprite):
    """下落物体的基类"""
    
    def __init__(self, settings: Settings, image: pygame.Surface, speed: float, width: int, height: int):
        """初始化下落物体"""
        super().__init__()
        self.settings = settings
        
        # 设置图像和位置
        self.image = pygame.transform.scale(image, (width, height))
        self.rect = self.image.get_rect()
        
        # 随机水平位置
        self.screen_rect = pygame.display.get_surface().get_rect()
        self.rect.x = random.randint(0, self.screen_rect.width - self.rect.width)
        self.rect.y = -self.rect.height
        
        # 存储准确位置
        self.y = float(self.rect.y)
        
        # 速度
        self.base_speed = speed
        self.speed_factor = 1.0
    
    def update(self):
        """更新物体位置"""
        self.y += self.base_speed * self.speed_factor
        self.rect.y = self.y
        
        # 如果物体超出屏幕底部，删除它
        if self.rect.top > self.screen_rect.bottom:
            self.kill()


class Trash(FallingObject):
    """太空垃圾类"""
    
    def __init__(self, settings: Settings, image: pygame.Surface):
        """初始化太空垃圾"""
        super().__init__(settings, image, settings.trash_speed, settings.trash_width, settings.trash_height)
        self.speed_factor = settings.trash_speed_factor
        self.points = settings.trash_points


class Asteroid(FallingObject):
    """陨石类"""
    
    def __init__(self, settings: Settings, image: pygame.Surface):
        """初始化陨石"""
        super().__init__(settings, image, settings.asteroid_speed, settings.asteroid_width, settings.asteroid_height)
        self.speed_factor = settings.asteroid_speed_factor
        self.damage = settings.asteroid_damage
        
        # 陨石有随机的水平速度
        self.horizontal_speed = random.choice([-2, -1, 0, 1, 2])
        self.x = float(self.rect.x)
    
    def update(self):
        """更新陨石位置（添加水平移动）"""
        self.y += self.base_speed * self.speed_factor
        self.x += self.horizontal_speed
        self.rect.y = self.y
        self.rect.x = self.x
        
        # 边界反弹
        if self.rect.left <= 0 or self.rect.right >= self.screen_rect.width:
            self.horizontal_speed *= -1
        
        # 如果物体超出屏幕底部，删除它
        if self.rect.top > self.screen_rect.bottom:
            self.kill()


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
    
    def update(self):
        """更新卫星位置（添加旋转效果）"""
        super().update()
        
        # 旋转
        self.angle += 3
        if self.angle >= 360:
            self.angle = 0
        
        # 旋转图像
        self.image = pygame.transform.rotate(self.original_image, self.angle)
        # 保持中心位置不变
        center = self.rect.center
        self.rect = self.image.get_rect()
        self.rect.center = center
