import pygame
import random
import sys

WINDOW_WIDTH = 640
WINDOW_HEIGHT = 480
GRID_SIZE = 20
GRID_WIDTH = WINDOW_WIDTH // GRID_SIZE
GRID_HEIGHT = WINDOW_HEIGHT // GRID_SIZE
FPS = 60

COLORS = {
    'background': (0, 0, 0),
    'snake_head': (0, 255, 0),
    'snake_body': (0, 200, 0),
    'food': (255, 0, 0),
    'text': (255, 255, 255),
    'game_over': (255, 0, 0)
}

DIRECTIONS = {
    'UP': (0, -1),
    'DOWN': (0, 1),
    'LEFT': (-1, 0),
    'RIGHT': (1, 0)
}

OPPOSITE_DIRECTIONS = {
    'UP': 'DOWN',
    'DOWN': 'UP',
    'LEFT': 'RIGHT',
    'RIGHT': 'LEFT'
}


class Snake:
    """蛇类：管理蛇的身体、移动和碰撞检测"""
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        """重置蛇到初始状态：位于屏幕中央，长度为3，方向向右"""
        start_x = GRID_WIDTH // 2
        start_y = GRID_HEIGHT // 2
        self.body = [(start_x, start_y), (start_x - 1, start_y), (start_x - 2, start_y)]
        self.direction = 'RIGHT'
        self.next_direction = 'RIGHT'
        self.grow_pending = False
    
    def move(self):
        """移动蛇：根据当前方向计算新头部位置，插入到身体列表前端"""
        self.direction = self.next_direction
        
        head_x, head_y = self.body[0]
        dx, dy = DIRECTIONS[self.direction]
        new_head = (head_x + dx, head_y + dy)
        
        self.body.insert(0, new_head)
        
        if not self.grow_pending:
            self.body.pop()
        else:
            self.grow_pending = False
    
    def grow(self):
        """标记蛇需要增长：下次移动时不删除尾部"""
        self.grow_pending = True
    
    def change_direction(self, new_direction):
        """改变方向：使用 next_direction 缓存，防止连续按键导致直接反向"""
        if new_direction != OPPOSITE_DIRECTIONS[self.direction]:
            self.next_direction = new_direction
    
    def check_collision(self):
        """碰撞检测：检查是否撞墙或撞到自己"""
        head = self.body[0]
        
        if head[0] < 0 or head[0] >= GRID_WIDTH:
            return True
        if head[1] < 0 or head[1] >= GRID_HEIGHT:
            return True
        
        if head in self.body[1:]:
            return True
        
        return False
    
    def draw(self, surface):
        """绘制蛇：头部用亮绿色，身体用暗绿色"""
        for i, segment in enumerate(self.body):
            rect = pygame.Rect(segment[0] * GRID_SIZE, segment[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE)
            color = COLORS['snake_head'] if i == 0 else COLORS['snake_body']
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, (0, 100, 0), rect, 1)


class Food:
    """食物类：管理食物的位置和生成"""
    
    def __init__(self):
        self.position = (0, 0)
    
    def spawn(self, snake_body):
        """在空白位置生成食物：确保不与蛇身重叠"""
        while True:
            x = random.randint(0, GRID_WIDTH - 1)
            y = random.randint(0, GRID_HEIGHT - 1)
            self.position = (x, y)
            if self.position not in snake_body:
                break
    
    def draw(self, surface):
        """绘制食物：红色方块"""
        rect = pygame.Rect(self.position[0] * GRID_SIZE, self.position[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE)
        pygame.draw.rect(surface, COLORS['food'], rect)
        pygame.draw.rect(surface, (200, 0, 0), rect, 1)


class Game:
    """游戏主类：管理游戏循环、事件处理、更新和渲染"""
    
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption('贪吃蛇游戏')
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 72)
        
        self.snake = Snake()
        self.food = Food()
        self.food.spawn(self.snake.body)
        
        self.score = 0
        self.game_over = False
        self.paused = False
        self.move_timer = 0
        self.move_delay = 100
    
    def handle_events(self):
        """事件处理：处理退出、暂停、重启和方向控制"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    if not self.game_over:
                        self.paused = not self.paused
                
                if event.key == pygame.K_r:
                    if self.game_over:
                        self.reset_game()
                
                if not self.game_over and not self.paused:
                    if event.key == pygame.K_UP:
                        self.snake.change_direction('UP')
                    elif event.key == pygame.K_DOWN:
                        self.snake.change_direction('DOWN')
                    elif event.key == pygame.K_LEFT:
                        self.snake.change_direction('LEFT')
                    elif event.key == pygame.K_RIGHT:
                        self.snake.change_direction('RIGHT')
        
        return True
    
    def update(self):
        """游戏逻辑更新：移动蛇、检测碰撞、吃食物"""
        if self.game_over or self.paused:
            return
        
        self.move_timer += self.clock.get_time()
        
        if self.move_timer >= self.move_delay:
            self.move_timer = 0
            self.snake.move()
            
            if self.snake.check_collision():
                self.game_over = True
                return
            
            if self.snake.body[0] == self.food.position:
                self.snake.grow()
                self.score += 1
                self.food.spawn(self.snake.body)
    
    def draw(self):
        """渲染游戏画面：背景、蛇、食物、得分、暂停/游戏结束界面"""
        self.screen.fill(COLORS['background'])
        
        self.snake.draw(self.screen)
        self.food.draw(self.screen)
        
        score_text = self.font.render(f'得分: {self.score}', True, COLORS['text'])
        self.screen.blit(score_text, (10, 10))
        
        if self.paused:
            pause_text = self.big_font.render('暂停', True, COLORS['text'])
            text_rect = pause_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            self.screen.blit(pause_text, text_rect)
        
        if self.game_over:
            game_over_text = self.big_font.render('Game Over', True, COLORS['game_over'])
            text_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 30))
            self.screen.blit(game_over_text, text_rect)
            
            final_score_text = self.font.render(f'最终得分: {self.score}', True, COLORS['text'])
            score_rect = final_score_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 20))
            self.screen.blit(final_score_text, score_rect)
            
            restart_text = self.font.render('按 R 键重新开始', True, COLORS['text'])
            restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 60))
            self.screen.blit(restart_text, restart_rect)
        
        pygame.display.flip()
    
    def reset_game(self):
        """重置游戏：重新初始化蛇、食物和状态"""
        self.snake.reset()
        self.food.spawn(self.snake.body)
        self.score = 0
        self.game_over = False
        self.paused = False
        self.move_timer = 0
    
    def run(self):
        """游戏主循环：事件处理 -> 更新 -> 渲染，以 60 FPS 运行"""
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


if __name__ == '__main__':
    game = Game()
    game.run()
