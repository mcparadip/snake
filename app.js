const canvas = document.querySelector("#board");
const context = canvas.getContext("2d");
const scoreElement = document.querySelector("#score");
const bestScoreElement = document.querySelector("#best-score");
const speedElement = document.querySelector("#speed");
const overlay = document.querySelector("#overlay");
const startButton = document.querySelector("#start-button");
const pauseButton = document.querySelector("#pause-button");
const restartButton = document.querySelector("#restart-button");

const cells = 24;
const cellSize = canvas.width / cells;
const startingSnake = [
  { x: 8, y: 12 },
  { x: 9, y: 12 },
  { x: 10, y: 12 },
];
const directions = {
  up: { x: 0, y: -1 },
  down: { x: 0, y: 1 },
  left: { x: -1, y: 0 },
  right: { x: 1, y: 0 },
};

let snake;
let direction;
let nextDirection;
let food;
let score;
let bestScore;
let running;
let paused;
let lastStep;
let gameOver;
let frameRequest;

function resetGame() {
  snake = startingSnake.map((segment) => ({ ...segment }));
  direction = directions.right;
  nextDirection = directions.right;
  score = 0;
  running = false;
  paused = false;
  gameOver = false;
  lastStep = 0;
  food = createFood();
  updateHud();
  setOverlay("Ready?", "Press Start or use an arrow key to begin.");
  draw();
}

function createFood() {
  const occupied = new Set(snake.map(({ x, y }) => `${x},${y}`));

  while (true) {
    const candidate = {
      x: Math.floor(Math.random() * cells),
      y: Math.floor(Math.random() * cells),
    };

    if (!occupied.has(`${candidate.x},${candidate.y}`)) {
      return candidate;
    }
  }
}

function updateHud() {
  const speed = getStepSpeed();
  scoreElement.textContent = score.toString();
  bestScoreElement.textContent = bestScore.toString();
  speedElement.textContent = `${Math.round(140 / speed * 10) / 10}x`;
  pauseButton.disabled = !running || gameOver;
  startButton.disabled = running && !paused;
}

function getStepSpeed() {
  return Math.max(70, 140 - Math.floor(score / 30) * 9);
}

function setOverlay(title, message) {
  overlay.querySelector("h2").textContent = title;
  overlay.querySelector("p").textContent = message;
  overlay.classList.remove("hidden");
}

function hideOverlay() {
  overlay.classList.add("hidden");
}

function draw() {
  context.fillStyle = "#06101d";
  context.fillRect(0, 0, canvas.width, canvas.height);
  drawGrid();
  drawFood();
  drawSnake();
}

function drawGrid() {
  context.strokeStyle = "rgba(148, 163, 184, 0.08)";
  context.lineWidth = 1;

  for (let line = cellSize; line < canvas.width; line += cellSize) {
    context.beginPath();
    context.moveTo(line, 0);
    context.lineTo(line, canvas.height);
    context.stroke();
    context.beginPath();
    context.moveTo(0, line);
    context.lineTo(canvas.width, line);
    context.stroke();
  }
}

function drawFood() {
  const centerX = food.x * cellSize + cellSize / 2;
  const centerY = food.y * cellSize + cellSize / 2;
  const radius = cellSize * 0.34;
  const glow = context.createRadialGradient(centerX, centerY, 1, centerX, centerY, cellSize);
  glow.addColorStop(0, "rgba(248, 113, 113, 0.95)");
  glow.addColorStop(1, "rgba(248, 113, 113, 0)");

  context.fillStyle = glow;
  context.fillRect((food.x - 1) * cellSize, (food.y - 1) * cellSize, cellSize * 3, cellSize * 3);
  context.fillStyle = "#fb7185";
  context.beginPath();
  context.arc(centerX, centerY, radius, 0, Math.PI * 2);
  context.fill();
}

function drawSnake() {
  snake.forEach((segment, index) => {
    const isHead = index === snake.length - 1;
    const inset = isHead ? 2 : 3.5;
    const gradient = context.createLinearGradient(
      segment.x * cellSize,
      segment.y * cellSize,
      (segment.x + 1) * cellSize,
      (segment.y + 1) * cellSize,
    );

    gradient.addColorStop(0, isHead ? "#facc15" : "#34d399");
    gradient.addColorStop(1, isHead ? "#f97316" : "#14b8a6");
    context.fillStyle = gradient;
    roundRect(
      segment.x * cellSize + inset,
      segment.y * cellSize + inset,
      cellSize - inset * 2,
      cellSize - inset * 2,
      isHead ? 8 : 6,
    );
  });
}

function roundRect(x, y, width, height, radius) {
  context.beginPath();
  context.roundRect(x, y, width, height, radius);
  context.fill();
}

function startGame() {
  if (gameOver) {
    resetGame();
  }

  running = true;
  paused = false;
  hideOverlay();
  updateHud();
  queueFrame();
}

function pauseGame() {
  if (!running || gameOver) {
    return;
  }

  paused = !paused;

  if (paused) {
    setOverlay("Paused", "Press Space or Resume to keep playing.");
    pauseButton.textContent = "Resume";
  } else {
    hideOverlay();
    pauseButton.textContent = "Pause";
    queueFrame();
  }

  updateHud();
}

function queueFrame() {
  cancelAnimationFrame(frameRequest);
  frameRequest = requestAnimationFrame(loop);
}

function loop(timestamp) {
  if (!running || paused || gameOver) {
    return;
  }

  if (timestamp - lastStep >= getStepSpeed()) {
    step();
    lastStep = timestamp;
  }

  draw();
  frameRequest = requestAnimationFrame(loop);
}

function step() {
  direction = nextDirection;

  const head = snake.at(-1);
  const nextHead = {
    x: wrap(head.x + direction.x),
    y: wrap(head.y + direction.y),
  };

  if (snake.some((segment) => segment.x === nextHead.x && segment.y === nextHead.y)) {
    endGame();
    return;
  }

  snake.push(nextHead);

  if (nextHead.x === food.x && nextHead.y === food.y) {
    score += 10;
    bestScore = Math.max(bestScore, score);
    localStorage.setItem("snake-best-score", bestScore.toString());
    food = createFood();
  } else {
    snake.shift();
  }

  updateHud();
}

function wrap(value) {
  if (value < 0) {
    return cells - 1;
  }

  if (value >= cells) {
    return 0;
  }

  return value;
}

function endGame() {
  running = false;
  gameOver = true;
  pauseButton.textContent = "Pause";
  setOverlay("Game over", `Final score: ${score}. Press Restart to try again.`);
  updateHud();
}

function setDirection(newDirection) {
  const candidate = directions[newDirection];

  if (!candidate) {
    return;
  }

  if (candidate.x + direction.x === 0 && candidate.y + direction.y === 0) {
    return;
  }

  nextDirection = candidate;

  if (!running || paused) {
    startGame();
  }
}

document.addEventListener("keydown", (event) => {
  const keyMap = {
    ArrowUp: "up",
    KeyW: "up",
    ArrowDown: "down",
    KeyS: "down",
    ArrowLeft: "left",
    KeyA: "left",
    ArrowRight: "right",
    KeyD: "right",
  };

  if (event.code === "Space") {
    event.preventDefault();
    pauseGame();
    return;
  }

  if (keyMap[event.code]) {
    event.preventDefault();
    setDirection(keyMap[event.code]);
  }
});

document.querySelectorAll("[data-direction]").forEach((button) => {
  button.addEventListener("click", () => setDirection(button.dataset.direction));
});

startButton.addEventListener("click", startGame);
pauseButton.addEventListener("click", pauseGame);
restartButton.addEventListener("click", () => {
  pauseButton.textContent = "Pause";
  resetGame();
  startGame();
});

bestScore = Number(localStorage.getItem("snake-best-score") || 0);
resetGame();
