import sys
import random
from collections import Counter

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPainter, QFont, QColor, QBrush, QPen, QBrush, QPen


TOTAL_ROUNDS = 5
DIRECTIONS = ["LEFT", "CENTER", "RIGHT"]
ANIM_FRAMES = 24
GOAL_COLORS = {
    "KEEPER": QColor(0, 0, 255),      # Blue
    "PLAYER": QColor(255, 0, 0),      # Red
    "BALL": QColor(255, 200, 0),      # Gold
    "GRASS": QColor(25, 120, 25),     # Dark green
    "LINE": QColor(255, 255, 255),    # White
}


class GoalkeeperAI:
    def __init__(self):
        self.history = []

    def record(self, shot):
        self.history.append(shot)

    def predict(self):
        if len(self.history) < 2:
            return random.choice(DIRECTIONS)
        if random.random() < 0.7:
            return Counter(self.history).most_common(1)[0][0]
        return random.choice(DIRECTIONS)

    def reset(self):
        self.history.clear()


class Pitch(QWidget):
    def __init__(self):
        super().__init__()
        self.frame = 0
        self.animating = False
        self.shot_dir = "CENTER"
        self.keeper_dir = "CENTER"
        self.last_result = None
        self.result_frame = 0

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)

    def play(self, shot, keeper, done, is_goal):
        self.frame = 0
        self.animating = True
        self.shot_dir = shot
        self.keeper_dir = keeper
        self.done = done
        self.last_result = is_goal
        self.result_frame = 0
        self.timer.start(40)

    def update_frame(self):
        self.frame += 1
        self.result_frame += 1
        self.update()

        if self.frame >= ANIM_FRAMES:
            self.timer.stop()
            self.animating = False
            self.done()

    def paintEvent(self, e):
        p = QPainter(self)

        W = self.width()
        H = self.height()

        # Draw gradient-like grass effect
        p.fillRect(0, 0, W, H, QColor(25, 120, 25))
        p.fillRect(0, H//2, W, H//2, QColor(15, 100, 15))
        
        # Draw field markings
        p.setPen(QPen(QColor(255, 255, 255), 2))
        p.drawLine(0, H//2, W, H//2)
        p.drawEllipse(W//2 - 40, H//2 - 40, 80, 80)
        p.drawLine(W//2, H//2 - 40, W//2, H//2 + 40)

        # Draw goal box (penalty area)
        gx, gy, gw, gh = W//2 - 120, 10, 240, 90
        p.setPen(QPen(QColor(255, 255, 255), 2))
        p.drawRect(gx, gy, gw, gh)
        
        # Draw penalty spot
        p.drawEllipse(W//2 - 3, gy + 60, 6, 6)
        
        # Draw goal crease and net
        p.setPen(QPen(QColor(200, 200, 200), 1))
        for i in range(gx + 5, gx + gw, 15):
            p.drawLine(i, gy, i, gy + gh)
        for i in range(gy + 5, gy + gh, 10):
            p.drawLine(gx, i, gx + gw, i)

        self.draw_keeper(p, gx, gy, gw, gh)
        self.draw_ball(p, W, H, gx, gy, gw, gh)
        self.draw_player(p, W, H)

    def draw_player(self, p, W, H):
        px, py = W//2, H - 30

        # Draw player in red with glow effect
        p.setPen(QPen(QColor(255, 100, 100), 3))
        p.drawLine(px, py, px, py-30)
        
        # Head with shadow
        p.setPen(QPen(QColor(255, 0, 0), 1))
        p.setBrush(QColor(255, 0, 0))
        p.drawEllipse(px-7, py-45, 14, 14)
        
        # Body and limbs
        p.setPen(QPen(QColor(255, 0, 0), 2))
        p.drawLine(px, py, px-12, py+22)
        p.drawLine(px, py, px+12, py+22)
        
        # Feet
        p.setBrush(QColor(255, 100, 0))
        p.drawEllipse(px-14, py+20, 6, 6)
        p.drawEllipse(px+8, py+20, 6, 6)

    def draw_keeper(self, p, gx, gy, gw, gh):
        cx = gx + gw//2
        cy = gy + gh - 5

        t = min(1.0, self.frame / 15)

        if self.keeper_dir == "LEFT":
            cx -= 90 * t
        elif self.keeper_dir == "RIGHT":
            cx += 90 * t

        cx = int(cx)
        cy = int(cy)

        # Draw keeper in blue with bigger frame
        p.setPen(QPen(QColor(0, 0, 255), 2))
        p.setBrush(QColor(0, 100, 255))
        
        # Head with glow
        p.drawEllipse(cx-8, cy-50, 16, 16)
        
        # Body (wider for goalkeeper)
        p.drawLine(cx, cy-34, cx, cy)
        
        # Arms spread out (catching pose)
        arm_spread = int(40 * (1 + 0.3 * (1 - t)))
        p.drawLine(cx, cy-30, cx-arm_spread, cy-20)
        p.drawLine(cx, cy-30, cx+arm_spread, cy-20)
        
        # Gloves
        p.setBrush(QColor(100, 0, 0))
        p.drawEllipse(cx-arm_spread-5, cy-25, 10, 10)
        p.drawEllipse(cx+arm_spread-5, cy-25, 10, 10)

    def draw_ball(self, p, W, H, gx, gy, gw, gh):
        if self.frame < 2:
            return

        sx, sy = W//2, H - 40

        if self.shot_dir == "LEFT":
            tx = gx + 40
        elif self.shot_dir == "RIGHT":
            tx = gx + gw - 40
        else:
            tx = gx + gw//2

        ty = gy + gh//2

        t = min(1.0, self.frame / 20)
        
        # Add arc trajectory (ball rises then falls)
        arc = (1 - (2*t - 1)**2) * 30

        x = sx + (tx - sx) * t
        y = sy + (ty - sy) * t - arc

        # Draw ball with glow and shadow
        x_int, y_int = int(x), int(y)
        
        # Outer glow
        p.setPen(QPen(QColor(255, 200, 0, 100), 1))
        p.setBrush(QColor(255, 200, 0, 50))
        p.drawEllipse(x_int - 8, y_int - 8, 26, 26)
        
        # Ball
        p.setPen(QPen(QColor(255, 255, 255), 1))
        p.setBrush(QColor(255, 200, 0))
        p.drawEllipse(x_int - 5, y_int - 5, 14, 14)
        
        # Ball seams
        p.setPen(QPen(QColor(100, 100, 100), 1))
        p.drawLine(x_int, y_int - 5, x_int, y_int + 5)
        p.drawLine(x_int - 5, y_int, x_int + 5, y_int)
        
        # Draw impact effect if result is determined
        if self.frame > 18 and self.last_result is not None:
            self.draw_impact(p, x_int, y_int)
    
    def draw_impact(self, p, x, y):
        """Draw impact effect when ball reaches goal or keeper"""
        # Draw radiating circles
        for i in range(1, 4):
            alpha = int(255 * (1 - self.result_frame / 10))
            impact_color = QColor(0, 255, 0) if self.last_result else QColor(255, 0, 0)
            p.setPen(QPen(impact_color, 2))
            p.drawEllipse(x - 5*i, y - 5*i, 10*i, 10*i)


class Game(QMainWindow):

    def __init__(self):
        super().__init__()

        self.ai = GoalkeeperAI()

        self.round = 1
        self.player_score = 0
        self.ai_score = 0
        self.game_over = False
        self.consecutive_goals = 0
        self.consecutive_saves = 0

        self.setWindowTitle("Penalty Shootout")
        self.setFixedSize(600, 800)
        self.setStyleSheet("background-color: #1a1a2e;")

        self.build_ui()

    def build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # Title
        self.title = QLabel("⚽ PENALTY SHOOTOUT ⚽")
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setFont(QFont("Arial", 24, QFont.Bold))
        self.title.setStyleSheet("color: #00ff00;")
        layout.addWidget(self.title)

        # Round display
        self.round_label = QLabel("Round 1/5")
        self.round_label.setAlignment(Qt.AlignCenter)
        self.round_label.setFont(QFont("Arial", 12))
        self.round_label.setStyleSheet("color: #ffff00;")
        layout.addWidget(self.round_label)

        self.pitch = Pitch()
        self.pitch.setFixedHeight(300)
        self.pitch.setStyleSheet("border: 2px solid #00ff00;")
        layout.addWidget(self.pitch)

        # Score display
        self.score = QLabel("0 - 0")
        self.score.setAlignment(Qt.AlignCenter)
        self.score.setFont(QFont("Arial", 28, QFont.Bold))
        self.score.setStyleSheet("color: #ff00ff; padding: 10px;")
        layout.addWidget(self.score)

        # Result display
        self.result = QLabel("Choose direction")
        self.result.setAlignment(Qt.AlignCenter)
        self.result.setFont(QFont("Arial", 16, QFont.Bold))
        self.result.setStyleSheet("color: #00ffff; padding: 10px;")
        layout.addWidget(self.result)

        # Streak display
        self.streak = QLabel("🔥 STREAK: 0  |  SAVES: 0 🧤")
        self.streak.setAlignment(Qt.AlignCenter)
        self.streak.setFont(QFont("Arial", 11))
        self.streak.setStyleSheet("color: #ffaa00; padding: 5px;")
        layout.addWidget(self.streak)

        # Direction buttons
        btns = QHBoxLayout()
        btns.setSpacing(10)

        button_style = """
            QPushButton {
                background-color: #ff6b6b;
                color: white;
                border: 2px solid #ff4444;
                padding: 12px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 12px;
                min-height: 40px;
            }
            QPushButton:hover {
                background-color: #ff8787;
                border: 2px solid #ff6666;
            }
            QPushButton:pressed {
                background-color: #ff5252;
                border: 2px solid #ff3333;
            }
            QPushButton:disabled {
                background-color: #666666;
                color: #999999;
                border: 2px solid #555555;
            }
        """

        self.btn_left = QPushButton("← LEFT")
        self.btn_center = QPushButton("↓ CENTER ↓")
        self.btn_right = QPushButton("RIGHT →")

        for btn in [self.btn_left, self.btn_center, self.btn_right]:
            btn.setFont(QFont("Arial", 11, QFont.Bold))
            btn.setStyleSheet(button_style)
            btn.setMinimumHeight(50)

        self.btn_left.clicked.connect(lambda: self.shoot("LEFT"))
        self.btn_center.clicked.connect(lambda: self.shoot("CENTER"))
        self.btn_right.clicked.connect(lambda: self.shoot("RIGHT"))

        btns.addWidget(self.btn_left)
        btns.addWidget(self.btn_center)
        btns.addWidget(self.btn_right)

        layout.addLayout(btns)

        # Restart button
        self.restart = QPushButton("🔄 RESTART GAME")
        self.restart.setFont(QFont("Arial", 12, QFont.Bold))
        self.restart.setMinimumHeight(45)
        self.restart.setStyleSheet("""
            QPushButton {
                background-color: #4ecdc4;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px;
            }
            QPushButton:hover {
                background-color: #6ee7de;
            }
            QPushButton:pressed {
                background-color: #45b8ad;
            }
        """)
        self.restart.clicked.connect(self.reset)
        layout.addWidget(self.restart)

    def shoot(self, direction):
        if self.game_over or self.pitch.animating:
            return

        keeper = self.ai.predict()
        self.ai.record(direction)

        goal = (direction != keeper)

        self.pending_goal = goal

        self.disable_buttons()

        if goal:
            self.result.setText("⚽ GOAL! ⚽")
            self.result.setStyleSheet("color: #00ff00; padding: 10px; font-weight: bold; font-size: 18px;")
        else:
            self.result.setText("🛑 SAVED! 🛑")
            self.result.setStyleSheet("color: #ff6b6b; padding: 10px; font-weight: bold; font-size: 18px;")

        self.pitch.play(direction, keeper, self.after_anim, goal)

    def after_anim(self):
        if self.pending_goal:
            self.player_score += 1
            self.consecutive_goals += 1
            self.consecutive_saves = 0
        else:
            self.ai_score += 1
            self.consecutive_saves += 1
            self.consecutive_goals = 0

        self.score.setText(f"{self.player_score} - {self.ai_score}")
        
        # Update streak display
        streak_text = f"🔥 STREAK: {self.consecutive_goals}" if self.consecutive_goals > 0 else "🔥 STREAK: 0"
        saves_text = f"🧤 SAVES: {self.consecutive_saves}" if self.consecutive_saves > 0 else "🧤 SAVES: 0"
        self.streak.setText(f"{streak_text}  |  {saves_text}")

        if self.round >= TOTAL_ROUNDS:
            self.end_game()
        else:
            self.round += 1
            self.round_label.setText(f"Round {self.round}/{TOTAL_ROUNDS}")
            self.enable_buttons()

    def end_game(self):
        self.game_over = True

        if self.player_score > self.ai_score:
            self.result.setText("🎉 YOU WIN! 🎉")
            self.result.setStyleSheet("color: #00ff00; padding: 10px; font-weight: bold;")
        elif self.player_score < self.ai_score:
            self.result.setText("😢 AI WINS 😢")
            self.result.setStyleSheet("color: #ff0000; padding: 10px; font-weight: bold;")
        else:
            self.result.setText("🤝 DRAW 🤝")
            self.result.setStyleSheet("color: #ffff00; padding: 10px; font-weight: bold;")

    def disable_buttons(self):
        self.btn_left.setEnabled(False)
        self.btn_center.setEnabled(False)
        self.btn_right.setEnabled(False)

    def enable_buttons(self):
        self.btn_left.setEnabled(True)
        self.btn_center.setEnabled(True)
        self.btn_right.setEnabled(True)

    def reset(self):
        self.ai.reset()
        self.round = 1
        self.player_score = 0
        self.ai_score = 0
        self.game_over = False
        self.consecutive_goals = 0
        self.consecutive_saves = 0

        self.round_label.setText(f"Round {self.round}/{TOTAL_ROUNDS}")
        self.score.setText("0 - 0")
        self.result.setText("Choose direction")
        self.result.setStyleSheet("color: #00ffff; padding: 10px;")
        self.streak.setText("🔥 STREAK: 0  |  🧤 SAVES: 0")

        self.enable_buttons()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = Game()
    win.show()
    sys.exit(app.exec_())