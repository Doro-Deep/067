import pygame
import os
import sys
from settings import Settings

# 全局字体缓存
_font_cache = {}

def get_font(size: int) -> pygame.font.Font:
    """
    获取支持中文的字体
    尝试多种字体，确保在不同系统上都能正常显示中文
    """
    global _font_cache
    
    cache_key = int(size)
    if cache_key in _font_cache:
        return _font_cache[cache_key]
    
    # 尝试的字体列表（按优先级排序）
    font_candidates = [
        # Windows 常用中文字体
        'simhei',           # 黑体
        'microsoftyahei',   # 微软雅黑
        'simsun',           # 宋体
        'simkai',           # 楷体
        # macOS 常用中文字体
        'pingfang sc',      # 苹方
        'stheitisc-medium', # 华文黑体
        # 备用方案
        'noto sans cjk sc', # Google Noto
        'wqy-microhei',     # 文泉驿微米黑
    ]
    
    font = None
    
    # 1. 尝试使用 pygame.freetype（更好的字体支持）
    try:
        pygame.freetype.init()
        
        # 尝试系统字体路径
        system_font_paths = [
            # Windows 字体路径
            'C:\\Windows\\Fonts\\simhei.ttf',
            'C:\\Windows\\Fonts\\msyh.ttc',      # 微软雅黑
            'C:\\Windows\\Fonts\\simsun.ttc',     # 宋体
            # macOS 字体路径
            '/System/Library/Fonts/PingFang.ttc',
            '/Library/Fonts/SimHei.ttf',
            # Linux 字体路径
            '/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf',
            '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
        ]
        
        for font_path in system_font_paths:
            if os.path.exists(font_path):
                try:
                    font = pygame.freetype.Font(font_path, size)
                    # 测试能否渲染中文
                    test_surface, _ = font.render("测试", (255, 255, 255))
                    if test_surface:
                        _font_cache[cache_key] = font
                        return font
                except:
                    continue
    except:
        pass
    
    # 2. 尝试使用 pygame.font.SysFont
    for font_name in font_candidates:
        try:
            font = pygame.font.SysFont(font_name, int(size))
            # 测试能否渲染中文
            test_surface = font.render("测试", True, (255, 255, 255))
            # 检查渲染结果是否有效（不是全透明或乱码）
            if test_surface and test_surface.get_width() > 0:
                _font_cache[cache_key] = font
                return font
        except:
            continue
    
    # 3. 最后尝试使用默认字体
    try:
        font = pygame.font.Font(None, int(size))
        _font_cache[cache_key] = font
        return font
    except:
        pass
    
    # 4. 如果所有方法都失败，创建一个默认字体
    if font is None:
        font = pygame.font.Font(None, int(size))
        _font_cache[cache_key] = font
    
    return font


def render_text_with_font(text: str, size: int, color: tuple) -> pygame.Surface:
    """
    使用支持中文的字体渲染文本
    """
    font = get_font(size)
    
    # 尝试使用 freetype 字体
    if hasattr(font, 'render') and callable(getattr(font, 'render')):
        try:
            # 检查是否是 freetype 字体
            if hasattr(pygame, 'freetype') and isinstance(font, pygame.freetype.Font):
                text_surface, _ = font.render(text, color)
                return text_surface
        except:
            pass
    
    # 使用普通 font 渲染
    try:
        text_surface = font.render(text, True, color)
        return text_surface
    except:
        # 如果渲染失败，尝试使用 Unicode 编码
        try:
            text_surface = font.render(str(text), True, color)
            return text_surface
        except:
            # 最后手段：返回空表面
            empty_surface = pygame.Surface((1, 1), pygame.SRCALPHA)
            return empty_surface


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
    # 使用支持中文的字体渲染文本
    text_surface = render_text_with_font(text, size, color)
    text_rect = text_surface.get_rect()
    
    # 设置位置
    if center:
        text_rect.center = position
    else:
        text_rect.topleft = position
    
    # 绘制到屏幕
    screen.blit(text_surface, text_rect)
