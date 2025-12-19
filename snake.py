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
    def __init__(self, start, speed=1):
        super().__init__(start, color=(128, 128, 128))
        self.speed = speed
        self.direction = random.choice([(1,0), (-1,0), (0,1), (0,-1)])
        self.move_counter = 0

    def update(self):
        self.move_counter += 1
        if self.move_counter >= self.speed:
            self.pos = (self.pos[0] + self.direction[0], self.pos[1] + self.direction[1])
            self.move_counter = 0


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
                import sys
                sys.exit()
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
    
    # 显示分数
    import os
    font_path = None
    font_paths = [
        os.path.join('C:', os.sep, 'Windows', 'Fonts', 'msyh.ttc'),
        os.path.join('C:', os.sep, 'Windows', 'Fonts', 'simhei.ttf'),
        os.path.join('C:', os.sep, 'Windows', 'Fonts', 'simsun.ttc'),
    ]
    
    for fp in font_paths:
        try:
            font = pygame.font.Font(fp, 20)
            break
        except:
            continue
    else:
        font = pygame.font.SysFont(None, 20)
    
    score_text = font.render(f'得分: {len(s.body)}', True, (255, 255, 255))
    win.blit(score_text, (10, 10))
    
    pygame.display.update()
    pass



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


def createObstacles(rows, start_pos, num_obstacles=5):
    obstacles = []
    for _ in range(num_obstacles):
        while True:
            x = random.randrange(0, rows)
            y = random.randrange(0, rows)
            # 确保障碍物不在出生点3*3范围内
            if abs(x - start_pos[0]) <= 1 and abs(y - start_pos[1]) <= 1:
                continue
            obstacles.append(Obstacle((x, y), speed=random.randint(2, 8)))
            break
    return obstacles


def showModeSelection(win):
    # 使用系统支持的中文字体，通过完整路径或系统字体名称
    import os
    font_paths = [
        os.path.join('C:', os.sep, 'Windows', 'Fonts', 'msyh.ttc'),
        os.path.join('C:', os.sep, 'Windows', 'Fonts', 'simhei.ttf'),
        os.path.join('C:', os.sep, 'Windows', 'Fonts', 'simsun.ttc'),
        os.path.join('C:', os.sep, 'Windows', 'Fonts', 'msyhbd.ttc'),
    ]
    
    font = None
    small_font = None
    
    for font_path in font_paths:
        try:
            font = pygame.font.Font(font_path, 40)
            small_font = pygame.font.Font(font_path, 30)
            break
        except:
            continue
    
    if not font:
        font = pygame.font.SysFont(None, 40)
        small_font = pygame.font.SysFont(None, 30)
    
    while True:
        win.fill((0,0,0))
        
        title = font.render('贪吃蛇游戏', True, (255, 255, 255))
        win.blit(title, (width//2 - title.get_width()//2, 100))
        
        normal_text = small_font.render('1. 正常模式', True, (255, 0, 0))
        win.blit(normal_text, (width//2 - normal_text.get_width()//2, 200))
        
        no_border_text = small_font.render('2. 无边界模式', True, (0, 255, 0))
        win.blit(no_border_text, (width//2 - no_border_text.get_width()//2, 250))
        
        pygame.display.update()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    return 'normal'
                if event.key == pygame.K_2:
                    return 'no_border'


def main():
    global win
    pygame.init()
    win = pygame.display.set_mode((width,height))
    pygame.display.set_caption('贪吃蛇游戏')
    
    mode = showModeSelection(win)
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
        if mode == 'normal':
            if headPos[0] >= 20 or headPos[0] < 0 or headPos[1] >= 20 or headPos[1] < 0:
                print('游戏结束！得分:', len(s.body))
                s.reset((10, 10))
                obstacles = createObstacles(rows, (10,10))
        else: # 无边界模式
            new_x = headPos[0] % rows
            new_y = headPos[1] % rows
            s.head.pos = (new_x, new_y)
            for i, c in enumerate(s.body[1:]):
                c.pos = (c.pos[0] % rows, c.pos[1] % rows)
        
        # 更新障碍物
        for obs in obstacles:
            obs.update()
            # 障碍物边界处理
            obs.pos = (obs.pos[0] % rows, obs.pos[1] % rows)
        
        # 检查是否撞到障碍物
        for obs in obstacles:
            if s.head.pos == obs.pos:
                print('游戏结束！撞到障碍物了！得分:', len(s.body))
                s.reset((10, 10))
                obstacles = createObstacles(rows, (10,10))
                break
            for segment in s.body[1:]:
                if segment.pos == obs.pos:
                    print('游戏结束！身体撞到障碍物了！得分:', len(s.body))
                    s.reset((10, 10))
                    obstacles = createObstacles(rows, (10,10))
                    break
        
        if s.body[0].pos == snack.pos:
            s.addCube()
            snack = cube(randomSnack(rows,s), color=(0,255,0))
            
        for x in range(len(s.body)):
            if s.body[x].pos in list(map(lambda z:z.pos,s.body[x+1:])):
                print('游戏结束！撞到自己了！得分:', len(s.body))
                s.reset((10,10))
                obstacles = createObstacles(rows, (10,10))
                break
                    
        redrawWindow(win, s, snack, obstacles)

main()
    

    
