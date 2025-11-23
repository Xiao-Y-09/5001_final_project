# main.py - 游戏入口
import pygame
import sys

# 初始化
pygame.init()
screen = pygame.display.set_mode((1280, 720))
pygame.display.set_caption("失物招领模拟器 - 原型")
clock = pygame.time.Clock()

# 导入游戏类
from game import SimpleGame

game = SimpleGame(screen)

# 主循环
running = True
while running:
    dt = clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        game.handle_event(event)

    game.update(dt)
    game.draw()
    pygame.display.flip()

pygame.quit()
sys.exit()