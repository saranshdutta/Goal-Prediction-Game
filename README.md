# Goal Prediction Game

A desktop **penalty shootout** game written in Python with **PyQt5**. You take the shots; a goalkeeper AI tries to guess where you will aim, and it learns from how you play.

<p align="center"><img src="docs/screenshot.png" width="320" alt="Penalty Shootout game window showing round 4 of 5 and a 2-1 score" /></p>

## How to play

1. Each match has **5 rounds**.
2. Pick a direction for your shot: **LEFT**, **CENTER** or **RIGHT**.
3. The keeper dives at the same moment. If it guesses wrong, it's a **goal** for you. If it guesses right, it's a **save**.
4. The score shows your goals against the keeper's saves, along with your goal streak and save streak.
5. After round 5 the game announces a win, a loss or a draw. Press **RESTART GAME** to play again.

## How the keeper AI works

The keeper remembers every direction you have shot. From the third round on, 70% of its dives go to the direction you have chosen most often, and the other 30% are random. If you always aim the same way it will catch on fast, so mix up your shots.

## Features

- Animated pitch with a player, a goalkeeper and a ball, drawn with Qt's painter (no image files)
- Round counter, score, goal streak and save streak
- Restart at any time

## Requirements

- Python 3.8 or newer
- [PyQt5](https://pypi.org/project/PyQt5/)

## Run it

```bash
git clone https://github.com/saranshdutta/Goal-Prediction-Game.git
cd Goal-Prediction-Game
pip install PyQt5
python main.py
```

## Project structure

```
.
├── main.py     # the whole game: keeper AI, pitch animation and window
├── LICENSE
└── README.md
```

## License

Released under the [MIT License](LICENSE).
