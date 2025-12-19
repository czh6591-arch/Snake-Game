import math
import random
import pygame
import tkinter as tk
from tkinter import messagebox

width = 500
height = 500

cols = 25
rows = 20

class cube():
    rows = 20
    w = 500
    def __init__(self, start, dirnx=1, dirny=0, color=(255,0,0)):
        self.pos = start
        self.dirnx = dirnx
        self.dirny = dirny
        self.color = color

    def move(self, dirnx, dirny):
        self.dirnx = dirnx
        self.dirny = dirny
        self.pos  = (self.pos[0] + self.dirnx, self.pos[1] + self.dirny)
            
    def draw(self, surface, eyes=False):
        dis = self.w // self.rows
        i = self.pos[0]
        j = self.pos[1]
        
        pygame.draw.rect(surface, self.color, (i*dis+1,j*dis+1,dis-2,dis-2))
        if eyes:
            centre = dis//2
            radius = 3
            circleMiddle = (i*dis+centre-radius,j*dis+8)
            circleMiddle2 = (i*dis + dis -radius*2, j*dis+8)
            pygame.draw.circle(surface, (0,0,0), circleMiddle, radius)
            pygame.draw.circle(surface, (0,0,0), circleMiddle2, radius)

class Obstacle(cube):
    def __init__(self, start, color=(128, 128, 128)):
        super().__init__(start, color=color)
        self.speed = random.randint(1, 3)  # 不同障碍物速度不同
        self.direction = random.choice([(1,0), (-1,0), (0,1), (0,-1)])
        self.move_counter = 0

    def update(self, mode):
        self.move_counter += 1
        if self.move_counter >= self.speed:
            self.move_counter = 0
            new_x = self.pos[0] + self.direction[0]
            new_y = self.pos[1] + self.direction[1]

            if mode == "normal":
                # 正常模式下障碍物碰到边界反弹
                if new_x >= rows or new_x < 0 or new_y >= rows or new_y < 0:
                    self.direction = (-self.direction[0], -self.direction[1])
                    new_x = self.pos[0] + self.direction[0]
                    new_y = self.pos[1] + self.direction[1]
            else:  # 无边界模式
                # 无边界模式下障碍物穿越边界
                if new_x >= rows: new_x = 0
                if new_x < 0: new_x = rows - 1
                if new_y >= rows: new_y = 0
                if new_y < 0: new_y = rows - 1

            self.pos = (new_x, new_y)

class snake():
    body = []
    turns = {}
    
    def __init__(self, color, pos):
        self.color = color
        self.head = cube(pos)
        self.body.append(self.head)
        self.dirnx = 0
        self.dirny = 1
    
    def move(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT]:
            self.dirnx = -1
            self.dirny = 0
            self.turns[self.head.pos[:]] = [self.dirnx,self.dirny]
        elif keys[pygame.K_RIGHT]:
            self.dirnx = 1
            self.dirny = 0
            self.turns[self.head.pos[:]] = [self.dirnx,self.dirny]
        elif keys[pygame.K_UP]:
            self.dirny = -1
            self.dirnx = 0
            self.turns[self.head.pos[:]] = [self.dirnx,self.dirny]
        elif keys[pygame.K_DOWN]:
            self.dirny = 1
            self.dirnx = 0
            self.turns[self.head.pos[:]] = [self.dirnx,self.dirny]
        
        for i, c in enumerate(self.body):
            p = c.pos[:]
            if p in self.turns:
                turn = self.turns[p]
                c.move(turn[0], turn[1])
                if i == len(self.body)-1:
                    self.turns.pop(p)
            else:
                c.move(c.dirnx,c.dirny)
        
    def reset(self,pos):
        self.head = cube(pos)
        self.body = []
        self.body.append(self.head)
        self.turns = {}
        self.dirnx = 0
        self.dirny = 1

    def addCube(self):
        tail = self.body[-1]
        dx, dy = tail.dirnx, tail.dirny

        if dx == 1 and dy == 0:
            self.body.append(cube((tail.pos[0]-1,tail.pos[1])))
        elif dx == -1 and dy == 0:
            self.body.append(cube((tail.pos[0]+1,tail.pos[1])))
        elif dx == 0 and dy == 1:
            self.body.append(cube((tail.pos[0],tail.pos[1]-1)))
        elif dx == 0 and dy == -1:
            self.body.append(cube((tail.pos[0],tail.pos[1]+1)))

        self.body[-1].dirnx = dx
        self.body[-1].dirny = dy
    
    def draw(self, surface):
        for i,c in enumerate(self.body):
            if i == 0:
                c.draw(surface, True)
            else:
                c.draw(surface)

def redrawWindow(win, s, snack, obstacles):
    win.fill((0,0,0))
    drawGrid(width, rows, win)
    s.draw(win)
    snack.draw(win)
    for obs in obstacles:
        obs.draw(win)
    pygame.display.update()

def drawGrid(w, rows, surface):
    sizeBtwn = w // rows

    x = 0
    y = 0
    for l in range(rows):
        x = x + sizeBtwn
        y = y +sizeBtwn

        pygame.draw.line(surface, (255,255,255), (x, 0),(x,w))
        pygame.draw.line(surface, (255,255,255), (0, y),(w,y))

def randomSnack(rows, item):
    positions = item.body

    while True:
        x = random.randrange(1,rows-1)
        y = random.randrange(1,rows-1)
        if len(list(filter(lambda z:z.pos == (x,y), positions))) > 0:
               continue
        else:
               break

    return (x,y)
def createObstacles(rows, snake_pos, num_obstacles=5):
    obstacles = []
    for _ in range(num_obstacles):
        while True:
            x = random.randrange(rows)
            y = random.randrange(rows)
            # 确保障碍物不会出现在出生点3*3范围内
            if abs(x - snake_pos[0]) <= 1 and abs(y - snake_pos[1]) <= 1:
                continue
            obstacles.append(Obstacle((x, y), color=(128, 128, 128)))
            break
    return obstacles

def showMenu(win):
    # 使用系统支持的中文字体
    # 尝试获取系统中可用的中文字体
    menu_font = None
    option_font = None
    
    # 尝试多种常见中文字体
    font_paths = [
        "msyh.ttc", "msyhbd.ttc", "msyhl.ttc",  # 微软雅黑系列
        "simhei.ttf", "simsun.ttc", "simkai.ttf",  # 宋体、黑体、楷体
        "mingliu.ttc", "mingliub.ttc",  # 细明体
        "kaiu.ttf", "DFKai-SB.ttf"  # 楷体
    ]
    
    for font_path in font_paths:
        try:
            menu_font = pygame.font.Font(font_path, 40)
            option_font = pygame.font.Font(font_path, 30)
            break
        except:
            continue
    
    # 如果所有中文字体都无法加载，使用系统默认字体
    if menu_font is None:
        menu_font = pygame.font.SysFont(None, 40)
        option_font = pygame.font.SysFont(None, 30)
    
    while True:
        win.fill((0,0,0))
        
        # 标题
        title_text = menu_font.render("贪吃蛇游戏", True, (255,255,255))
        win.blit(title_text, (width/2 - title_text.get_width()/2, 100))
        
        # 正常模式选项
        normal_text = option_font.render("1. 正常模式", True, (255,0,0))
        win.blit(normal_text, (width/2 - normal_text.get_width()/2, 200))
        
        # 无边界模式选项
        no_border_text = option_font.render("2. 无边界模式", True, (0,255,0))
        win.blit(no_border_text, (width/2 - no_border_text.get_width()/2, 250))
        
        pygame.display.update()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None  # 只返回None，不调用pygame.quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    return "normal"
                if event.key == pygame.K_2:
                    return "no_border"

def main():
    global win
    pygame.init()
    win = pygame.display.set_mode((width,height))
    pygame.display.set_caption("贪吃蛇游戏")
    
    mode = showMenu(win)
    if mode is None:
        return
    
    s = snake((255,0,0), (10,10))
    s.addCube()
    snack = cube(randomSnack(rows,s), color=(0,255,0))
    obstacles = createObstacles(rows, (10,10))
    
    flag = True
    clock = pygame.time.Clock()
    
    while flag:
        pygame.time.delay(50)
        clock.tick(10)
        s.move()
        headPos = s.head.pos
        
        # 处理模式
        if mode == "normal":
            if headPos[0] >= 20 or headPos[0] < 0 or headPos[1] >= 20 or headPos[1] < 0:
                print("Score:", len(s.body))
                s.reset((10, 10))
                obstacles = createObstacles(rows, (10,10))
        else:  # 无边界模式
            # 穿越边界
            new_head_x = headPos[0]
            new_head_y = headPos[1]
            if new_head_x >= rows: new_head_x = 0
            if new_head_x < 0: new_head_x = rows - 1
            if new_head_y >= rows: new_head_y = 0
            if new_head_y < 0: new_head_y = rows - 1
            s.head.pos = (new_head_x, new_head_y)
        
        # 更新障碍物
        for obs in obstacles:
            obs.update(mode)
            # 检查是否撞到障碍物
            if s.head.pos == obs.pos:
                print("Score:", len(s.body))
                s.reset((10, 10))
                obstacles = createObstacles(rows, (10,10))
                break
            for segment in s.body:
                if segment.pos == obs.pos:
                    print("Score:", len(s.body))
                    s.reset((10, 10))
                    obstacles = createObstacles(rows, (10,10))
                    break
        
        if s.body[0].pos == snack.pos:
            s.addCube()
            snack = cube(randomSnack(rows,s), color=(0,255,0))
            
        for x in range(len(s.body)):
            if s.body[x].pos in list(map(lambda z:z.pos,s.body[x+1:])):
                print("Score:", len(s.body))
                s.reset((10,10))
                obstacles = createObstacles(rows, (10,10))
                break
                    
        redrawWindow(win, s, snack, obstacles)

main()
