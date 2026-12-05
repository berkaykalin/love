const canvas = document.getElementById("heart");
const context = canvas.getContext("2d");

const width = canvas.width;
const height = canvas.height;
const centerX = width / 2;
const centerY = height / 2;
const scale = 20;

const words = [
  "Seni seviyorum", "Seni çok seviyorum", "Sana aşığım", "Aşkım",
  "Canım benim", "Kalbimdesin", "Seni özledim", "Hayatımsın",
  "Sensiz olmaz", "Bir tanemsin", "Gönlümdesin", "Sevgilim",
  "Güzelim", "Ruhum", "Nefesim", "Dünyamsın", "Sen benimsin",
  "Sonsuza dek", "Hep seninle", "Kalbim seninle", "Gözümün nuru",
  "İyi ki varsın", "Sen her şeyimsin", "Seni düşünüyorum",
  "Ömrüm", "Yârim", "Meleğim", "Tatlım", "Biriciğim",
  "Sevdam", "Gül yüzlüm", "Gönül sultanım", "Kalbimin sahibi",
  "Hayatımın aşkı", "Yıldızım", "Güneşim", "Mutluluğum",
  "Seni seviyorum aşkım"
];

const colors = ["#ff1f1f", "#e01616", "#ff3b3b", "#d41414", "#ff5252", "#c91212"];

function heartPoint(t) {
  const x = 16 * Math.sin(t) ** 3;
  const y = 13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t);
  return { x: centerX + x * scale, y: centerY - (y + 2.5) * scale };
}

function insideHeart(x, y) {
  const nx = (x - centerX) / (scale * 17);
  const ny = -(y - centerY) / (scale * 17);
  const value = (nx * nx + ny * ny - 1) ** 3 - nx * nx * ny * ny * ny;
  return value <= 0;
}

function randomItem(items) {
  return items[Math.floor(Math.random() * items.length)];
}

let entries = [];
let startTime = performance.now();

function buildHeart() {
  entries = [];
  context.clearRect(0, 0, width, height);
  context.textAlign = "center";
  context.textBaseline = "middle";

  for (let y = 250; y < 610; y += 17) {
    for (let x = 220; x < 680; x += 14) {
      if (!insideHeart(x, y) || Math.random() < 0.18) continue;
      const text = randomItem(words);
      const size = 8 + Math.floor(Math.random() * 4);
      entries.push({
        x,
        y,
        text,
        size,
        color: randomItem(colors),
        delay: Math.random() * 9500,
        phase: Math.random() * Math.PI * 2
      });
    }
  }
  entries.sort((a, b) => Math.hypot(a.x - centerX, a.y - centerY) - Math.hypot(b.x - centerX, b.y - centerY));
}

function draw(now) {
  context.clearRect(0, 0, width, height);
  const elapsed = now - startTime;
  const shimmer = (elapsed / 50) % (Math.PI * 2);

  context.lineWidth = 2;
  context.beginPath();
  for (let i = 0; i <= 600; i++) {
    const point = heartPoint((i / 600) * Math.PI * 2);
    if (i === 0) context.moveTo(point.x, point.y);
    else context.lineTo(point.x, point.y);
  }
  context.strokeStyle = "rgba(255, 40, 40, 0.22)";
  context.stroke();

  for (const entry of entries) {
    if (elapsed < entry.delay) continue;
    const pulse = 0.78 + 0.22 * (Math.sin(shimmer + entry.phase) + 1) / 2;
    context.font = `700 ${entry.size * pulse}px Arial`;
    context.shadowColor = entry.color;
    context.shadowBlur = 7;
    context.fillStyle = entry.color;
    context.fillText(entry.text, entry.x, entry.y);
  }

  context.shadowBlur = 0;
  requestAnimationFrame(draw);
}

function restart() {
  startTime = performance.now();
  buildHeart();
}

document.getElementById("restart").addEventListener("click", restart);
restart();
requestAnimationFrame(draw);
