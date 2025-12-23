import math
import random
import pygame
import random
import tkinter as tk
from tkinter import messagebox

# Initialize pygame
pygame.init()

width = 500
height = 500

cols = 25
rows = 20

game_mode = 0  # 0: normal mode, 1: borderless mode


class cube():
    rows = 20
    w = 500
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


class obstacle():
    rows = 20
    w = 500
    def __init__(self, start, dirnx=1, dirny=0, color=(255, 255, 0), speed=1):
        self.pos = start
        self.dirnx = dirnx
        self.dirny = dirny
        self.color = color
        self.speed = speed
        self.move_count = 0

    def move(self):
        self.move_count += 1
        if self.move_count >= self.speed:
            self.pos = (self.pos[0] + self.dirnx, self.pos[1] + self.dirny)
            self.move_count = 0
        
    def draw(self, surface):
        dis = self.w // self.rows
        i = self.pos[0]
        j = self.pos[1]
        
        pygame.draw.rect(surface, self.color, (i*dis+1,j*dis+1,dis-2,dis-2))
        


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
                quit()
        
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



def redrawWindow():
    global win, obstacles
    win.fill((0,0,0))
    drawGrid(width, rows, win)
    s.draw(win)
    snack.draw(win)
    for obs in obstacles:
        obs.draw(win)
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


def mode_select():
    global game_mode
    win = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Snake Game - Mode Selection")
    
    font = pygame.font.SysFont("comicsans", 40)
    font_small = pygame.font.SysFont("comicsans", 25)
    
    running = True
    while running:
        win.fill((0, 0, 0))
        
        title = font.render("Snake Game", True, (255, 255, 255))
        win.blit(title, (width//2 - title.get_width()//2, height//2 - 150))
        
        normal_mode_text = font_small.render("1. Normal Mode", True, (255, 0, 0))
        borderless_mode_text = font_small.render("2. Borderless Mode", True, (0, 255, 0))
        instruction_text = font_small.render("Press 1 or 2 to select mode", True, (255, 255, 255))
        
        win.blit(normal_mode_text, (width//2 - normal_mode_text.get_width()//2, height//2 - 50))
        win.blit(borderless_mode_text, (width//2 - borderless_mode_text.get_width()//2, height//2))
        win.blit(instruction_text, (width//2 - instruction_text.get_width()//2, height//2 + 80))
        
        pygame.display.update()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    game_mode = 0
                    running = False
                elif event.key == pygame.K_2:
                    game_mode = 1
                    running = False

def randomObstacle(rows, snake_pos, num_obstacles=5):
    obstacles = []
    # Generate directions: left, right, up, down
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    
    # Get snake's head position
    snake_head_pos = snake_pos.head.pos
    
    for _ in range(num_obstacles):
        while True:
            x = random.randrange(0, rows)
            y = random.randrange(0, rows)
            # Check if obstacle is too close to snake's starting position
            if abs(x - snake_head_pos[0]) <= 1 and abs(y - snake_head_pos[1]) <= 1:
                continue
            # Check if obstacle is not on snake's body
            snake_positions = [c.pos for c in snake_pos.body] if hasattr(snake_pos, 'body') else []
            if (x, y) not in snake_positions:
                break
        
        # Random direction and speed (1-3)
        dirnx, dirny = random.choice(directions)
        speed = random.randint(1, 3)
        obstacles.append(obstacle((x, y), dirnx, dirny, speed=speed))
    
    return obstacles


def main():
    global s, snack, win, obstacles
    mode_select()
    
    win = pygame.display.set_mode((width,height))
    pygame.display.set_caption(f"Snake Game - {'Normal Mode' if game_mode == 0 else 'Borderless Mode'}")
    s = snake((255,0,0), (10,10))
    s.addCube()
    snack = cube(randomSnack(rows,s), color=(0,255,0))
    obstacles = randomObstacle(rows, s)
    flag = True
    clock = pygame.time.Clock()
    
    while flag:
        pygame.time.delay(50)
        clock.tick(10)
        s.move()
        headPos = s.head.pos
        
        # Handle borderless mode
        if game_mode == 1:
            new_x = headPos[0] % rows
            new_y = headPos[1] % rows
            s.head.pos = (new_x, new_y)
            # Update all body positions
            for i, c in enumerate(s.body):
                if i == 0:
                    continue  # already updated head
                c.pos = (c.pos[0] % rows, c.pos[1] % rows)
        else:
            # Normal mode border collision
            if headPos[0] >= rows or headPos[0] < 0 or headPos[1] >= rows or headPos[1] < 0:
                print("Score:", len(s.body))
                s.reset((10, 10))
                obstacles = randomObstacle(rows, s)

        # Move obstacles
        for obs in obstacles:
            obs.move()
            # Handle obstacle border collision
            if obs.pos[0] < 0 or obs.pos[0] >= rows or obs.pos[1] < 0 or obs.pos[1] >= rows:
                # Change direction when hitting border
                # Try to move towards the center
                directions = []
                if obs.pos[0] < 0:
                    # Hit left border, prefer moving right or up/down
                    directions = [(1, 0), (0, -1), (0, 1)]
                elif obs.pos[0] >= rows:
                    # Hit right border, prefer moving left or up/down
                    directions = [(-1, 0), (0, -1), (0, 1)]
                elif obs.pos[1] < 0:
                    # Hit top border, prefer moving down or left/right
                    directions = [(0, 1), (-1, 0), (1, 0)]
                elif obs.pos[1] >= rows:
                    # Hit bottom border, prefer moving up or left/right
                    directions = [(0, -1), (-1, 0), (1, 0)]
                else:
                    # Default directions if none of the above
                    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
                
                obs.dirnx, obs.dirny = random.choice(directions)
                # Reset position to be within bounds
                obs.pos = (max(0, min(obs.pos[0], rows-1)), max(0, min(obs.pos[1], rows-1)))

        # Check collision with obstacles
        head_pos = s.head.pos
        for obs in obstacles:
            if head_pos == obs.pos:
                print("Score:", len(s.body))
                s.reset((10, 10))
                obstacles = randomObstacle(rows, s)
                break
        
        if s.body[0].pos == snack.pos:
            s.addCube()
            snack = cube(randomSnack(rows,s), color=(0,255,0))
            
        for x in range(len(s.body)):
            if s.body[x].pos in list(map(lambda z:z.pos,s.body[x+1:])):
                print("Score:", len(s.body))
                s.reset((10,10))
                obstacles = randomObstacle(rows, s)
                break
                    
        redrawWindow()

main()
    

    
