import tkinter as tk
import random

class PongGame(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.width = 800
        self.height = 600
        self.canvas = tk.Canvas(self, bg='black', width=self.width, height=self.height)
        self.canvas.pack()
        self.pack()

        # Game variables
        self.paddle1 = {'x': 20, 'y': self.height//2 - 50, 'width': 10, 'height': 100, 'dy': 0}
        self.paddle2 = {'x': self.width - 30, 'y': self.height//2 - 50, 'width': 10, 'height': 100, 'dy': 0}
        self.ball = {'x': self.width//2, 'y': self.height//2, 'dx': 8, 'dy': 8, 'radius': 10}  # Increased initial speed
        self.score1 = 0
        self.score2 = 0
        self.power_ups = []
        self.particles = []
        self.blocks = []  # New: List for challenge blocks
        self.game_over = False
        self.speed_increase = 0.2  # Increased speed increment for more adrenaline

        # Colors
        self.paddle_color = 'white'
        self.ball_color = 'red'
        self.power_up_colors = {'enlarge': 'green', 'shrink': 'blue', 'speed': 'yellow', 'slow': 'purple'}
        self.block_color = 'cyan'

        self.setup_game()
        self.canvas.focus_set()
        self.canvas.bind('<KeyPress>', self.key_press)
        self.canvas.bind('<KeyRelease>', self.key_release)

    def setup_game(self):
        self.spawn_blocks()  # Spawn initial blocks
        self.draw_elements()
        self.update_scores()
        self.game_loop()

    def spawn_blocks(self):
        # Spawn 4-6 random blocks in the center for challenge
        self.blocks = []
        for _ in range(random.randint(4, 6)):
            block = {
                'x': random.randint(350, 450),
                'y': random.randint(100, 500),
                'width': 20,
                'height': 20,
                'hits': random.randint(1, 3),  # Blocks can be hit multiple times
                'color': self.block_color
            }
            self.blocks.append(block)

    def draw_elements(self):
        self.canvas.delete('all')
        # Draw paddles
        self.canvas.create_rectangle(self.paddle1['x'], self.paddle1['y'], self.paddle1['x'] + self.paddle1['width'], self.paddle1['y'] + self.paddle1['height'], fill=self.paddle_color)
        self.canvas.create_rectangle(self.paddle2['x'], self.paddle2['y'], self.paddle2['x'] + self.paddle2['width'], self.paddle2['y'] + self.paddle2['height'], fill=self.paddle_color)
        # Draw ball
        self.canvas.create_oval(self.ball['x'] - self.ball['radius'], self.ball['y'] - self.ball['radius'], self.ball['x'] + self.ball['radius'], self.ball['y'] + self.ball['radius'], fill=self.ball_color)
        # Draw power-ups
        for pu in self.power_ups:
            self.canvas.create_oval(pu['x'] - 10, pu['y'] - 10, pu['x'] + 10, pu['y'] + 10, fill=self.power_up_colors[pu['type']])
        # Draw blocks
        for block in self.blocks:
            self.canvas.create_rectangle(block['x'], block['y'], block['x'] + block['width'], block['y'] + block['height'], fill=block['color'], outline='white')
            # Draw hits as text
            self.canvas.create_text(block['x'] + 10, block['y'] + 10, text=str(block['hits']), fill='black', font=('Arial', 10))
        # Draw particles
        for p in self.particles:
            self.canvas.create_oval(p['x'] - 2, p['y'] - 2, p['x'] + 2, p['y'] + 2, fill='orange', outline='')

    def update_scores(self):
        self.canvas.delete('score')
        self.canvas.create_text(self.width//4, 30, text=f'Player 1: {self.score1}', fill='white', font=('Arial', 20), tags='score')
        self.canvas.create_text(3*self.width//4, 30, text=f'Player 2: {self.score2}', fill='white', font=('Arial', 20), tags='score')

    def key_press(self, event):
        key = event.keysym
        if key == 'w':
            self.paddle1['dy'] = -12  # Faster paddle movement
        elif key == 's':
            self.paddle1['dy'] = 12
        elif key == 'Up':
            self.paddle2['dy'] = -12
        elif key == 'Down':
            self.paddle2['dy'] = 12

    def key_release(self, event):
        key = event.keysym
        if key in ['w', 's']:
            self.paddle1['dy'] = 0
        elif key in ['Up', 'Down']:
            self.paddle2['dy'] = 0

    def move_paddles(self):
        # Paddle 1
        self.paddle1['y'] += self.paddle1['dy']
        if self.paddle1['y'] < 0:
            self.paddle1['y'] = 0
        elif self.paddle1['y'] + self.paddle1['height'] > self.height:
            self.paddle1['y'] = self.height - self.paddle1['height']
        # Paddle 2
        self.paddle2['y'] += self.paddle2['dy']
        if self.paddle2['y'] < 0:
            self.paddle2['y'] = 0
        elif self.paddle2['y'] + self.paddle2['height'] > self.height:
            self.paddle2['y'] = self.height - self.paddle2['height']

    def move_ball(self):
        self.ball['x'] += self.ball['dx']
        self.ball['y'] += self.ball['dy']

        # Wall collision
        if self.ball['y'] - self.ball['radius'] <= 0 or self.ball['y'] + self.ball['radius'] >= self.height:
            self.ball['dy'] = -self.ball['dy']
            self.create_particles(self.ball['x'], self.ball['y'])

        # Block collision (adrenaline challenge)
        for block in self.blocks[:]:
            if (self.ball['x'] + self.ball['radius'] > block['x'] and
                self.ball['x'] - self.ball['radius'] < block['x'] + block['width'] and
                self.ball['y'] + self.ball['radius'] > block['y'] and
                self.ball['y'] - self.ball['radius'] < block['y'] + block['height']):
                block['hits'] -= 1
                if block['hits'] <= 0:
                    self.blocks.remove(block)
                    self.score1 += 5  # Bonus points for destroying block
                    self.score2 += 5
                    self.create_particles(block['x'] + 10, block['y'] + 10)
                    # Chance to spawn power-up
                    if random.random() < 0.5:
                        self.spawn_power_up_at(block['x'], block['y'])
                else:
                    # Bounce off block
                    if abs(self.ball['x'] - (block['x'] + block['width']/2)) > abs(self.ball['y'] - (block['y'] + block['height']/2)):
                        self.ball['dx'] = -self.ball['dx']
                    else:
                        self.ball['dy'] = -self.ball['dy']
                    self.ball['dx'] *= 1.1  # Increase speed on block hit for adrenaline
                    self.ball['dy'] *= 1.1
                    self.create_particles(self.ball['x'], self.ball['y'])

        # Paddle collision
        if (self.ball['x'] - self.ball['radius'] <= self.paddle1['x'] + self.paddle1['width'] and
            self.paddle1['y'] <= self.ball['y'] <= self.paddle1['y'] + self.paddle1['height']):
            self.ball['dx'] = abs(self.ball['dx']) + self.speed_increase
            self.ball['dy'] += random.uniform(-3, 3)  # More variation
            self.create_particles(self.ball['x'], self.ball['y'])
        elif (self.ball['x'] + self.ball['radius'] >= self.paddle2['x'] and
              self.paddle2['y'] <= self.ball['y'] <= self.paddle2['y'] + self.paddle2['height']):
            self.ball['dx'] = -abs(self.ball['dx']) - self.speed_increase
            self.ball['dy'] += random.uniform(-3, 3)
            self.create_particles(self.ball['x'], self.ball['y'])

        # Score
        if self.ball['x'] < 0:
            self.score2 += 1
            self.reset_ball()
        elif self.ball['x'] > self.width:
            self.score1 += 1
            self.reset_ball()

        # Check win
        if self.score1 >= 10 or self.score2 >= 10:
            self.game_over = True

    def reset_ball(self):
        self.ball = {'x': self.width//2, 'y': self.height//2, 'dx': random.choice([-8, 8]), 'dy': random.uniform(-8, 8), 'radius': 10}
        if random.random() < 0.4:  # Increased chance for power-up
            self.spawn_power_up()

    def spawn_power_up(self):
        self.power_ups.append({'x': self.width//2, 'y': random.randint(50, self.height-50), 'type': random.choice(list(self.power_up_colors.keys()))})

    def spawn_power_up_at(self, x, y):
        self.power_ups.append({'x': x, 'y': y, 'type': random.choice(list(self.power_up_colors.keys()))})

    def update_power_ups(self):
        for pu in self.power_ups[:]:
            pu['x'] += random.choice([-3, 3])  # Faster movement
            if pu['x'] < 0 or pu['x'] > self.width:
                self.power_ups.remove(pu)
            elif (abs(pu['x'] - self.ball['x']) < 20 and abs(pu['y'] - self.ball['y']) < 20):
                self.apply_power_up(pu['type'])
                self.power_ups.remove(pu)

    def apply_power_up(self, type_):
        if type_ == 'enlarge':
            self.paddle1['height'] += 30
            self.paddle2['height'] += 30
        elif type_ == 'shrink':
            self.paddle1['height'] = max(50, self.paddle1['height'] - 30)
            self.paddle2['height'] = max(50, self.paddle2['height'] - 30)
        elif type_ == 'speed':
            self.ball['dx'] *= 2
            self.ball['dy'] *= 2
        elif type_ == 'slow':
            self.ball['dx'] *= 0.5
            self.ball['dy'] *= 0.5
        self.create_particles(self.ball['x'], self.ball['y'])

    def create_particles(self, x, y):
        for _ in range(15):  # More particles
            self.particles.append({'x': x, 'y': y, 'dx': random.uniform(-5, 5), 'dy': random.uniform(-5, 5), 'life': 30})

    def update_particles(self):
        for p in self.particles[:]:
            p['x'] += p['dx']
            p['y'] += p['dy']
            p['life'] -= 1
            if p['life'] <= 0:
                self.particles.remove(p)

    def game_loop(self):
        if not self.game_over:
            self.move_paddles()
            self.move_ball()
            self.update_power_ups()
            self.update_particles()
            self.draw_elements()
            self.update_scores()
            self.after(12, self.game_loop)  # Faster frame rate for more intensity
        else:
            winner = "Player 1" if self.score1 > self.score2 else "Player 2"
            self.canvas.create_text(self.width//2, self.height//2, text=f'Game Over! Winner: {winner}', fill='red', font=('Arial', 30))
            self.canvas.create_text(self.width//2, self.height//2 + 40, text='Press R to Restart', fill='yellow', font=('Arial', 16))
            self.canvas.bind('<r>', lambda e: self.restart_game())

    def restart_game(self, event=None):
        self.canvas.delete('all')
        self.paddle1 = {'x': 20, 'y': self.height//2 - 50, 'width': 10, 'height': 100, 'dy': 0}
        self.paddle2 = {'x': self.width - 30, 'y': self.height//2 - 50, 'width': 10, 'height': 100, 'dy': 0}
        self.ball = {'x': self.width//2, 'y': self.height//2, 'dx': 8, 'dy': 8, 'radius': 10}
        self.score1 = 0
        self.score2 = 0
        self.power_ups = []
        self.particles = []
        self.blocks = []
        self.game_over = False
        self.setup_game()

if __name__ == '__main__':
    root = tk.Tk()
    root.title('Adrenaline Pong Frenzy')
    game = PongGame(root)
    root.mainloop()
