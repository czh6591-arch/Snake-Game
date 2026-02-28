import math
import random
import pygame
import random
import tkinter as tk
from tkinter import messagebox, ttk

# 全局变量用于存储配置
config = {
    'width': 500,
    'height': 500,
    'cols': 25,
    'rows': 20,
    'speed': 10,
    'difficulty': 'medium',
    'border_mode': 'collision',
    'walls': []
}

# 难度对应的速度
DIFFICULTY_SPEED = {
    'easy': 8,
    'medium': 10,
    'hard': 15
}


class cube():
    def __init__(self, start, dirnx=1, dirny=0, color=(255,0,0)):
        self.pos = start
        self.dirnx = dirnx
        self.dirny = dirny # "L", "R", "U", "D"
        self.color = color

    def move(self, dirnx, dirny):
        self.dirnx = dirnx
        self.dirny = dirny
        self.pos  = (self.pos[0] + self.dirnx, self.pos[1] + self.dirny)
            

    def draw(self, surface, eyes=False):
        dis = config['width'] // config['rows']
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
        


class snake():
    body = []
    turns = {}
    
    def __init__(self, color, pos):
        #pos is given as coordinates on the grid ex (1,5)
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
                # 处理边界逻辑
                if config['border_mode'] == 'wrap':
                    if c.dirnx == 1 and c.pos[0] >= config['cols'] - 1:
                        c.pos = (0, c.pos[1])
                    elif c.dirnx == -1 and c.pos[0] <= 0:
                        c.pos = (config['cols'] - 1, c.pos[1])
                    elif c.dirny == 1 and c.pos[1] >= config['rows'] - 1:
                        c.pos = (c.pos[0], 0)
                    elif c.dirny == -1 and c.pos[1] <= 0:
                        c.pos = (c.pos[0], config['rows'] - 1)
                    else:
                        c.move(c.dirnx, c.dirny)
                else:
                    c.move(c.dirnx, c.dirny)
        
        
    def reset(self, pos):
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



def redrawWindow():
    global win
    win.fill((0,0,0))
    drawGrid(config['width'], config['rows'], win)
    # 绘制墙壁
    for wall_pos in config['walls']:
        wall = cube(wall_pos, color=(128,128,128))
        wall.draw(win)
    s.draw(win)
    snack.draw(win)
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
        if (x, y) in config['walls']:
               continue
        else:
               break

    return (x,y)


def generateWalls():
    # 生成随机墙壁
    config['walls'] = []
    
    # 仅在碰撞模式下生成边界墙壁
    if config['border_mode'] == 'collision':
        for i in range(config['rows']):
            config['walls'].append((i, 0))
            config['walls'].append((i, config['rows'] - 1))
            config['walls'].append((0, i))
            config['walls'].append((config['rows'] - 1, i))
    
    # 根据难度生成内部墙壁
    if config['difficulty'] == 'easy':
        num_walls = 5
    elif config['difficulty'] == 'medium':
        num_walls = 10
    else: # hard
        num_walls = 20
    
    # 调整内部墙壁的生成范围，避免在边界模式下生成边界附近的墙壁
    start_x = 2 if config['border_mode'] == 'collision' else 1
    end_x = config['rows'] - 3 if config['border_mode'] == 'collision' else config['rows'] - 2
    start_y = 2 if config['border_mode'] == 'collision' else 1
    end_y = config['rows'] - 3 if config['border_mode'] == 'collision' else config['rows'] - 2
    
    for _ in range(num_walls):
        while True:
            x = random.randint(start_x, end_x)
            y = random.randint(start_y, end_y)
            if (x, y) not in config['walls']:
                config['walls'].append((x, y))
                break

def validate_and_launch():
    # 验证用户输入
    try:
        config['width'] = int(width_entry.get())
        config['height'] = int(height_entry.get())
        config['cols'] = int(cols_entry.get())
        config['rows'] = int(rows_entry.get())
        
        if config['width'] <= 0 or config['height'] <= 0 or config['cols'] <= 0 or config['rows'] <= 0:
            messagebox.showerror("错误", "所有数值必须大于0！")
            return
            
        # 检查网格和窗口尺寸是否合理
        if config['width'] // config['cols'] < 10 or config['height'] // config['rows'] < 10:
            messagebox.showerror("错误", "网格尺寸过小，建议调整参数！")
            return
        
        config['speed'] = int(speed_entry.get())
        if config['speed'] <= 0:
            messagebox.showerror("错误", "速度必须大于0！")
            return
        
        config['difficulty'] = difficulty_var.get()
        config['border_mode'] = border_mode_var.get()
        
        # 生成墙壁
        generateWalls()
        
        # 关闭配置窗口
        config_window.destroy()
        
        # 启动游戏
        start_game()
        
    except ValueError:
        messagebox.showerror("错误", "所有数值必须输入数字！")
        return

def start_game():
    global s, snack, win
    win = pygame.display.set_mode((config['width'], config['height']))
    s = snake((255,0,0), (config['rows']//2, config['rows']//2))
    s.addCube()
    snack = cube(randomSnack(config['rows'], s), color=(0,255,0))
    flag = True
    clock = pygame.time.Clock()
    
    while flag:
        pygame.time.delay(50)
        clock.tick(config['speed'])
        s.move()
        headPos = s.head.pos
        
        # 检查边界碰撞（仅当边界模式为碰撞时）
        if config['border_mode'] == 'collision':
            if headPos[0] >= config['cols'] or headPos[0] < 0 or headPos[1] >= config['rows'] or headPos[1] < 0:
                print("Score:", len(s.body))
                s.reset((config['cols']//2, config['rows']//2))
        
        # 检查墙壁碰撞
        if headPos in config['walls']:
            print("Score:", len(s.body))
            s.reset((config['cols']//2, config['rows']//2))

        # 检查吃到食物
        if s.body[0].pos == snack.pos:
            s.addCube()
            snack = cube(randomSnack(config['rows'], s), color=(0,255,0))
            
        # 检查自撞
        for x in range(len(s.body)):
            if s.body[x].pos in list(map(lambda z:z.pos,s.body[x+1:])):
                print("Score:", len(s.body))
                s.reset((config['cols']//2, config['rows']//2))
                break
                    
        redrawWindow()

def create_config_window():
    global config_window, width_entry, height_entry, cols_entry, rows_entry, speed_entry, difficulty_var, border_mode_var
    
    config_window = tk.Tk()
    config_window.title("贪吃蛇游戏配置")
    
    # 网格和窗口配置
    tk.Label(config_window, text="窗口宽度:").grid(row=0, column=0, padx=5, pady=5)
    width_entry = tk.Entry(config_window)
    width_entry.grid(row=0, column=1, padx=5, pady=5)
    width_entry.insert(0, str(config['width']))
    
    tk.Label(config_window, text="窗口高度:").grid(row=0, column=2, padx=5, pady=5)
    height_entry = tk.Entry(config_window)
    height_entry.grid(row=0, column=3, padx=5, pady=5)
    height_entry.insert(0, str(config['height']))
    
    tk.Label(config_window, text="网格行数:").grid(row=1, column=0, padx=5, pady=5)
    rows_entry = tk.Entry(config_window)
    rows_entry.grid(row=1, column=1, padx=5, pady=5)
    rows_entry.insert(0, str(config['rows']))
    
    tk.Label(config_window, text="网格列数:").grid(row=1, column=2, padx=5, pady=5)
    cols_entry = tk.Entry(config_window)
    cols_entry.grid(row=1, column=3, padx=5, pady=5)
    cols_entry.insert(0, str(config['cols']))
    
    # 速度和难度配置
    tk.Label(config_window, text="速度:").grid(row=2, column=0, padx=5, pady=5)
    speed_entry = tk.Entry(config_window)
    speed_entry.grid(row=2, column=1, padx=5, pady=5)
    speed_entry.insert(0, str(config['speed']))
    
    tk.Label(config_window, text="难度:").grid(row=2, column=2, padx=5, pady=5)
    difficulty_var = tk.StringVar(config_window)
    difficulty_var.set(config['difficulty'])
    difficulty_options = ttk.Combobox(config_window, textvariable=difficulty_var, values=['easy', 'medium', 'hard'], state="readonly")
    difficulty_options.grid(row=2, column=3, padx=5, pady=5)
    
    # 边界模式配置
    tk.Label(config_window, text="边界模式:").grid(row=3, column=0, padx=5, pady=5)
    border_mode_var = tk.StringVar(config_window)
    border_mode_var.set(config['border_mode'])
    collision_radio = tk.Radiobutton(config_window, text="碰撞致死", variable=border_mode_var, value='collision')
    collision_radio.grid(row=3, column=1, padx=5, pady=5)
    wrap_radio = tk.Radiobutton(config_window, text="穿越边界", variable=border_mode_var, value='wrap')
    wrap_radio.grid(row=3, column=2, padx=5, pady=5)
    
    # 开始游戏按钮
    start_button = tk.Button(config_window, text="开始游戏", command=validate_and_launch)
    start_button.grid(row=4, column=0, columnspan=4, pady=10)
    
    config_window.mainloop()

# 启动配置窗口
create_config_window()
    

    
