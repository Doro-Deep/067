import pygame
import sys
from settings import Settings
from game_objects import Spaceship, Trash, Asteroid, Satellite
from game_logic import GameState
from resources import load_images, draw_text


def main():
    pygame.init()
    settings = Settings()
    
    # 设置窗口
    screen = pygame.display.set_mode((settings.screen_width, settings.screen_height))
    pygame.display.set_caption("太空垃圾清理员")
    
    # 加载图像资源
    images = load_images(settings)
    
    # 游戏状态
    game_state = GameState(settings)
    
    # 飞船
    spaceship = Spaceship(settings, images['spaceship'])
    
    # 游戏对象组
    trash_group = pygame.sprite.Group()
    asteroid_group = pygame.sprite.Group()
    satellite_group = pygame.sprite.Group()
    all_sprites = pygame.sprite.Group(spaceship)
    
    # 时钟
    clock = pygame.time.Clock()
    
    # 生成事件
    TRASH_SPAWN_EVENT = pygame.USEREVENT + 1
    ASTEROID_SPAWN_EVENT = pygame.USEREVENT + 2
    SATELLITE_SPAWN_EVENT = pygame.USEREVENT + 3
    
    pygame.time.set_timer(TRASH_SPAWN_EVENT, settings.trash_spawn_delay)
    pygame.time.set_timer(ASTEROID_SPAWN_EVENT, settings.asteroid_spawn_delay)
    pygame.time.set_timer(SATELLITE_SPAWN_EVENT, settings.satellite_spawn_delay)
    
    # 游戏主循环
    running = True
    
    while running:
        # 事件处理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if game_state.game_over:
                        # 重新开始游戏
                        game_state.reset()
                        spaceship.reset()
                        trash_group.empty()
                        asteroid_group.empty()
                        satellite_group.empty()
                        all_sprites.empty()
                        all_sprites.add(spaceship)
                    
                    elif not game_state.game_active:
                        # 开始游戏
                        game_state.start_game()
            
            # 鼠标点击事件支持
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if game_state.game_over:
                    # 重新开始游戏
                    game_state.reset()
                    spaceship.reset()
                    trash_group.empty()
                    asteroid_group.empty()
                    satellite_group.empty()
                    all_sprites.empty()
                    all_sprites.add(spaceship)
                
                elif not game_state.game_active:
                    # 开始游戏
                    game_state.start_game()
            
            # 生成对象事件
            elif event.type == TRASH_SPAWN_EVENT and game_state.game_active and not game_state.game_over:
                trash = Trash(settings, images['trash'])
                trash_group.add(trash)
                all_sprites.add(trash)
            
            elif event.type == ASTEROID_SPAWN_EVENT and game_state.game_active and not game_state.game_over:
                asteroid = Asteroid(settings, images['asteroid'])
                asteroid_group.add(asteroid)
                all_sprites.add(asteroid)
            
            elif event.type == SATELLITE_SPAWN_EVENT and game_state.game_active and not game_state.game_over:
                satellite = Satellite(settings, images['satellite'])
                satellite_group.add(satellite)
                all_sprites.add(satellite)
        
        # 键盘输入处理
        keys = pygame.key.get_pressed()
        if game_state.game_active and not game_state.game_over:
            spaceship.update(keys)
        
        # 更新游戏对象
        if game_state.game_active and not game_state.game_over:
            trash_group.update()
            asteroid_group.update()
            satellite_group.update()
            
            # 检测碰撞
            # 飞船收集垃圾
            trash_hits = pygame.sprite.spritecollide(spaceship, trash_group, True)
            for trash in trash_hits:
                game_state.increase_score(trash.points)
            
            # 飞船碰撞陨石
            asteroid_hits = pygame.sprite.spritecollide(spaceship, asteroid_group, True)
            for asteroid in asteroid_hits:
                game_state.decrease_lives(asteroid.damage)
            
            # 飞船碰撞卫星
            satellite_hits = pygame.sprite.spritecollide(spaceship, satellite_group, True)
            for satellite in satellite_hits:
                game_state.decrease_lives(satellite.damage)
            
            # 检查游戏结束
            if game_state.lives <= 0:
                game_state.game_over = True
            
            # 检查关卡提升
            if game_state.score >= game_state.next_level_score:
                game_state.increase_level()
        
        # 绘制背景
        screen.fill(settings.bg_color)
        
        # 绘制星星背景
        draw_stars(screen, settings)
        
        # 绘制所有游戏对象
        all_sprites.draw(screen)
        
        # 绘制UI
        draw_ui(screen, settings, game_state)
        
        # 游戏开始/结束界面
        if not game_state.game_active:
            draw_start_screen(screen, settings)
        elif game_state.game_over:
            draw_game_over_screen(screen, settings, game_state)
        
        # 更新显示
        pygame.display.flip()
        clock.tick(settings.fps)
    
    pygame.quit()
    sys.exit()


def draw_stars(screen, settings):
    """绘制背景星星"""
    import random
    random.seed(42)  # 固定种子以保持一致的背景
    for _ in range(settings.star_count):
        x = random.randint(0, settings.screen_width)
        y = random.randint(0, settings.screen_height)
        size = random.randint(1, 3)
        pygame.draw.circle(screen, settings.star_color, (x, y), size)


def draw_ui(screen, settings, game_state):
    """绘制UI元素：分数、生命值、关卡"""
    # 分数
    score_text = f"分数: {game_state.score}"
    draw_text(screen, score_text, settings.font_size, settings.text_color, 
              (settings.screen_width // 2, 20), center=True)
    
    # 生命值
    lives_text = f"生命值: {game_state.lives}"
    draw_text(screen, lives_text, settings.font_size, settings.text_color, 
              (20, 20))
    
    # 关卡
    level_text = f"关卡: {game_state.level}"
    draw_text(screen, level_text, settings.font_size, settings.text_color, 
              (settings.screen_width - 100, 20))


def draw_start_screen(screen, settings):
    """绘制开始界面"""
    title = "太空垃圾清理员"
    instruction = "按空格键或点击鼠标开始游戏"
    controls = "方向键或WASD控制飞船移动"
    goal = "收集太空垃圾得分，躲避陨石和故障卫星"
    
    draw_text(screen, title, settings.title_font_size, settings.title_color, 
              (settings.screen_width // 2, settings.screen_height // 2 - 100), center=True)
    
    draw_text(screen, instruction, settings.font_size * 1.5, settings.text_color, 
              (settings.screen_width // 2, settings.screen_height // 2 - 30), center=True)
    
    draw_text(screen, goal, settings.font_size, settings.text_color, 
              (settings.screen_width // 2, settings.screen_height // 2 + 30), center=True)
    
    draw_text(screen, controls, settings.font_size, settings.text_color, 
              (settings.screen_width // 2, settings.screen_height // 2 + 70), center=True)


def draw_game_over_screen(screen, settings, game_state):
    """绘制游戏结束界面"""
    game_over = "游戏结束"
    final_score = f"最终分数: {game_state.score}"
    final_level = f"到达关卡: {game_state.level}"
    restart = "按空格键或点击鼠标重新开始"
    
    draw_text(screen, game_over, settings.title_font_size, settings.danger_color, 
              (settings.screen_width // 2, settings.screen_height // 2 - 100), center=True)
    
    draw_text(screen, final_score, settings.font_size * 1.5, settings.text_color, 
              (settings.screen_width // 2, settings.screen_height // 2 - 40), center=True)
    
    draw_text(screen, final_level, settings.font_size * 1.5, settings.text_color, 
              (settings.screen_width // 2, settings.screen_height // 2 + 20), center=True)
    
    draw_text(screen, restart, settings.font_size * 1.5, settings.text_color, 
              (settings.screen_width // 2, settings.screen_height // 2 + 80), center=True)


if __name__ == "__main__":
    main()
