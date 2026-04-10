import pygame
import random
import sys

pygame.init()

WINDOW_WIDTH = 640
WINDOW_HEIGHT = 480
GRID_SIZE = 20
GRID_WIDTH = WINDOW_WIDTH // GRID_SIZE
GRID_HEIGHT = WINDOW_HEIGHT // GRID_SIZE
FPS = 60

BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 200, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


class Snake:
    def __init__(self):
        self.reset()

    def reset(self):
        # 初始化蛇身，长度为3格，水平排列在屏幕中央
        self.body = [(GRID_WIDTH // 2, GRID_HEIGHT // 2),
                     (GRID_WIDTH // 2 - 1, GRID_HEIGHT // 2),
                     (GRID_WIDTH // 2 - 2, GRID_HEIGHT // 2)]
        self.direction = RIGHT
        # 使用next_direction缓存下一次移动的方向，防止连续按键时直接反向
        self.next_direction = RIGHT
        self.grow = False

    def change_direction(self, new_direction):
        # 检查新方向是否与当前方向相反，防止直接掉头
        opposite = (-self.direction[0], -self.direction[1])
        if new_direction != opposite:
            self.next_direction = new_direction

    def move(self):
        # 在移动时才应用缓存的方向，确保方向判断基于上一次移动的方向
        self.direction = self.next_direction
        head_x, head_y = self.body[0]
        dir_x, dir_y = self.direction
        # 计算新头部位置
        new_head = (head_x + dir_x, head_y + dir_y)
        # 将新头部插入到身体最前面
        self.body.insert(0, new_head)
        # 如果没有吃到食物，移除尾部；否则保持增长状态
        if not self.grow:
            self.body.pop()
        else:
            self.grow = False

    def grow_snake(self):
        # 标记蛇需要增长，在下次移动时生效
        self.grow = True

    def check_self_collision(self):
        # 检查蛇头是否与身体其他部分重叠
        return self.body[0] in self.body[1:]

    def check_wall_collision(self):
        # 检查蛇头是否超出边界
        head_x, head_y = self.body[0]
        return head_x < 0 or head_x >= GRID_WIDTH or head_y < 0 or head_y >= GRID_HEIGHT

    def draw(self, surface):
        # 绘制蛇身，头部用亮绿色，身体用深绿色
        for i, segment in enumerate(self.body):
            color = GREEN if i == 0 else DARK_GREEN
            rect = pygame.Rect(segment[0] * GRID_SIZE, segment[1] * GRID_SIZE, GRID_SIZE - 1, GRID_SIZE - 1)
            pygame.draw.rect(surface, color, rect)


class Food:
    def __init__(self):
        self.position = (0, 0)

    def randomize(self, snake_body):
        # 在空白位置随机生成食物，确保不与蛇身重叠
        while True:
            pos = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if pos not in snake_body:
                self.position = pos
                break

    def draw(self, surface):
        # 绘制红色食物方块
        rect = pygame.Rect(self.position[0] * GRID_SIZE, self.position[1] * GRID_SIZE, GRID_SIZE - 1, GRID_SIZE - 1)
        pygame.draw.rect(surface, RED, rect)


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("贪吃蛇游戏")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.game_over_font = pygame.font.Font(None, 72)
        self.reset_game()

    def reset_game(self):
        # 重置游戏状态，初始化蛇、食物、分数等
        self.snake = Snake()
        self.food = Food()
        self.food.randomize(self.snake.body)
        self.score = 0
        self.game_over = False
        self.paused = False
        # 移动计时器，控制蛇的移动速度
        self.move_timer = 0
        # 移动间隔（毫秒），随分数增加而减少以加快游戏速度
        self.move_interval = 100

    def handle_events(self):
        # 处理键盘和窗口事件
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    # P键切换暂停状态
                    self.paused = not self.paused
                elif event.key == pygame.K_r and self.game_over:
                    # R键在游戏结束时重新开始
                    self.reset_game()
                elif not self.game_over and not self.paused:
                    # 方向键控制蛇的移动方向
                    if event.key == pygame.K_UP:
                        self.snake.change_direction(UP)
                    elif event.key == pygame.K_DOWN:
                        self.snake.change_direction(DOWN)
                    elif event.key == pygame.K_LEFT:
                        self.snake.change_direction(LEFT)
                    elif event.key == pygame.K_RIGHT:
                        self.snake.change_direction(RIGHT)

    def update(self, dt):
        # 更新游戏逻辑，dt为上一帧到当前帧的时间差（毫秒）
        if self.game_over or self.paused:
            return

        self.move_timer += dt
        # 当计时器达到移动间隔时执行移动
        if self.move_timer >= self.move_interval:
            self.move_timer = 0
            self.snake.move()

            # 检测碰撞：撞墙或撞到自己则游戏结束
            if self.snake.check_wall_collision() or self.snake.check_self_collision():
                self.game_over = True
                return

            # 检测是否吃到食物
            if self.snake.body[0] == self.food.position:
                self.snake.grow_snake()
                self.score += 1
                self.food.randomize(self.snake.body)
                # 每吃一个食物，移动间隔减少2毫秒，最低50毫秒
                if self.move_interval > 50:
                    self.move_interval -= 2

    def draw(self):
        # 渲染游戏画面
        self.screen.fill(BLACK)
        self.snake.draw(self.screen)
        self.food.draw(self.screen)
        # 显示当前得分
        score_text = self.font.render(f"得分: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))

        # 暂停时显示提示
        if self.paused:
            pause_text = self.game_over_font.render("暂停", True, WHITE)
            text_rect = pause_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            self.screen.blit(pause_text, text_rect)

        # 游戏结束时显示Game Over界面
        if self.game_over:
            # 添加半透明遮罩层
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))
            game_over_text = self.game_over_font.render("Game Over", True, RED)
            score_text = self.font.render(f"最终得分: {self.score}", True, WHITE)
            restart_text = self.font.render("按 R 键重新开始", True, GRAY)
            game_over_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 50))
            score_rect = score_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 20))
            restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 70))
            self.screen.blit(game_over_text, game_over_rect)
            self.screen.blit(score_text, score_rect)
            self.screen.blit(restart_text, restart_rect)

        pygame.display.flip()

    def run(self):
        # 主游戏循环
        while True:
            dt = self.clock.tick(FPS)
            self.handle_events()
            self.update(dt)
            self.draw()


if __name__ == "__main__":
    game = Game()
    game.run()
