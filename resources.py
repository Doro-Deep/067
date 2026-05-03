import pygame
import os
from settings import Settings


def load_images(settings: Settings) -> dict:
    """
    加载游戏图像资源
    如果没有外部图像文件，则使用 pygame 绘制简单图形
    """
    images = {}
    
    # 检查是否有 images 目录
    images_dir = os.path.join(os.path.dirname(__file__), 'images')
    has_images = os.path.exists(images_dir)
    
    # 飞船图像
    if has_images and os.path.exists(os.path.join(images_dir, 'spaceship.png')):
        spaceship_image = pygame.image.load(os.path.join(images_dir, 'spaceship.png')).convert_alpha()
    else:
        # 绘制简单的飞船形状
        spaceship_image = draw_spaceship(settings.ship_width, settings.ship_height)
    
    # 垃圾图像
    if has_images and os.path.exists(os.path.join(images_dir, 'trash.png')):
        trash_image = pygame.image.load(os.path.join(images_dir, 'trash.png')).convert_alpha()
    else:
        # 绘制简单的垃圾形状
        trash_image = draw_trash(settings.trash_width, settings.trash_height)
    
    # 陨石图像
    if has_images and os.path.exists(os.path.join(images_dir, 'asteroid.png')):
        asteroid_image = pygame.image.load(os.path.join(images_dir, 'asteroid.png')).convert_alpha()
    else:
        # 绘制简单的陨石形状
        asteroid_image = draw_asteroid(settings.asteroid_width, settings.asteroid_height)
    
    # 卫星图像
    if has_images and os.path.exists(os.path.join(images_dir, 'satellite.png')):
        satellite_image = pygame.image.load(os.path.join(images_dir, 'satellite.png')).convert_alpha()
    else:
        # 绘制简单的卫星形状
        satellite_image = draw_satellite(settings.satellite_width, settings.satellite_height)
    
    images = {
        'spaceship': spaceship_image,
        'trash': trash_image,
        'asteroid': asteroid_image,
        'satellite': satellite_image
    }
    
    return images


def draw_spaceship(width: int, height: int) -> pygame.Surface:
    """绘制简单的飞船形状"""
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    
    # 飞船主体（三角形）
    pygame.draw.polygon(surface, (100, 200, 255), [
        (width // 2, 0),
        (0, height),
        (width, height)
    ])
    
    # 飞船驾驶舱（椭圆）
    pygame.draw.ellipse(surface, (50, 150, 255), (width // 4, height // 4, width // 2, height // 2))
    
    # 飞船引擎（红色矩形）
    pygame.draw.rect(surface, (255, 100, 50), (width // 4, height - 10, width // 2, 10))
    
    return surface


def draw_trash(width: int, height: int) -> pygame.Surface:
    """绘制简单的垃圾形状（金属碎片）"""
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    
    # 金属碎片（不规则多边形）
    pygame.draw.polygon(surface, (150, 150, 180), [
        (0, height // 2),
        (width // 3, 0),
        (width * 2 // 3, height // 4),
        (width, height // 2),
        (width * 2 // 3, height),
        (width // 3, height * 3 // 4)
    ])
    
    # 高光效果
    pygame.draw.polygon(surface, (200, 200, 220), [
        (width // 4, height // 4),
        (width // 2, height // 3),
        (width // 3, height // 2)
    ])
    
    return surface


def draw_asteroid(width: int, height: int) -> pygame.Surface:
    """绘制简单的陨石形状"""
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    center = (width // 2, height // 2)
    radius = min(width, height) // 2
    
    # 陨石主体（不规则圆形）
    pygame.draw.circle(surface, (100, 80, 60), center, radius)
    
    # 添加陨石坑（深色圆）
    pygame.draw.circle(surface, (70, 50, 40), (width // 3, height // 3), radius // 4)
    pygame.draw.circle(surface, (80, 60, 50), (width * 2 // 3, height * 2 // 3), radius // 5)
    
    # 边缘粗糙效果
    for i in range(8):
        angle = i * 45
        import math
        x = int(center[0] + math.cos(math.radians(angle)) * (radius - 2))
        y = int(center[1] + math.sin(math.radians(angle)) * (radius - 2))
        pygame.draw.circle(surface, (90, 70, 50), (x, y), 3)
    
    return surface


def draw_satellite(width: int, height: int) -> pygame.Surface:
    """绘制简单的卫星形状"""
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    center = (width // 2, height // 2)
    
    # 卫星主体（矩形）
    body_width = width // 2
    body_height = height // 2
    pygame.draw.rect(surface, (200, 200, 220), (
        center[0] - body_width // 2,
        center[1] - body_height // 2,
        body_width,
        body_height
    ))
    
    # 太阳能板（左右两侧）
    panel_width = width // 4
    panel_height = height // 3
    
    # 左侧太阳能板
    pygame.draw.rect(surface, (50, 100, 200), (
        0,
        center[1] - panel_height // 2,
        panel_width,
        panel_height
    ))
    
    # 右侧太阳能板
    pygame.draw.rect(surface, (50, 100, 200), (
        width - panel_width,
        center[1] - panel_height // 2,
        panel_width,
        panel_height
    ))
    
    # 太阳能板线条
    for i in range(3):
        # 左侧
        pygame.draw.line(surface, (100, 150, 255),
                        (i * panel_width // 3, center[1] - panel_height // 2),
                        (i * panel_width // 3, center[1] + panel_height // 2), 1)
        # 右侧
        pygame.draw.line(surface, (100, 150, 255),
                        (width - panel_width + i * panel_width // 3, center[1] - panel_height // 2),
                        (width - panel_width + i * panel_width // 3, center[1] + panel_height // 2), 1)
    
    # 主体细节（小圆圈）
    pygame.draw.circle(surface, (100, 100, 150), center, 5)
    
    # 红色故障指示灯
    pygame.draw.circle(surface, (255, 50, 50), (center[0] + body_width // 4, center[1] - body_height // 4), 4)
    
    return surface


def draw_text(screen: pygame.Surface, text: str, size: int, color: tuple, 
              position: tuple, center: bool = False):
    """
    在屏幕上绘制文本
    :param screen: pygame 屏幕表面
    :param text: 要绘制的文本
    :param size: 字体大小
    :param color: 文本颜色 (R, G, B)
    :param position: 文本位置 (x, y)
    :param center: 是否以 position 为中心
    """
    # 创建字体对象
    try:
        # 尝试使用系统字体
        font = pygame.font.SysFont('simhei', int(size))
    except:
        # 如果失败，使用默认字体
        font = pygame.font.Font(None, int(size))
    
    # 渲染文本
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    
    # 设置位置
    if center:
        text_rect.center = position
    else:
        text_rect.topleft = position
    
    # 绘制到屏幕
    screen.blit(text_surface, text_rect)
