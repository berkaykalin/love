const canvas = document.getElementById("heart");
const context = canvas.getContext("2d");

const width = 900;
const height = 800;
const centerX = width / 2;
const centerY = height / 2;
const scale = 22;
const setupSeconds = 13;
const rowSpacing = 17;
const wordSpacing = 7;
const sizes = [8, 9, 9, 10, 10, 11];

const words = [
  "Seni seviyorum", "Seni çok seviyorum", "Sana aşığım", "Aşkım", "Aşkımsın",
  "Canım benim", "Kalbimdesin", "Seni özledim", "Hayatımsın",
  "Sensiz olmaz", "Bir tanemsin", "Gönlümdesin", "Seni sevdim",
  "Sevgilim", "Güzelim", "Ruhum", "Nefesim", "Dünyamsın", "Sen benimsin",
  "Seni seviyorum canım", "Aşk olsun", "Sonsuza dek", "Hep seninle",
  "Yanımda ol", "Seni bekliyorum", "Kalbim seninle", "Gözümün nuru",
  "İyi ki varsın", "Sana ihtiyacım var", "Sen her şeyimsin",
  "Seni düşünüyorum", "Sana kurban", "Ömrüm", "Yârim", "Meleğim", "Tatlım",
  "Biriciğim", "Canımın içi", "Sevdam", "Gül yüzlüm", "Gönül sultanım",
  "Senden vazgeçmem", "Kalbimin sahibi", "Seni hiç bırakmam",
  "Sen benim hayatımsın", "Seni özlüyorum", "Sana bayılıyorum",
  "Hayatımın aşkı", "Yıldızım", "Güneşim", "Ay parçam", "Sevgi pınarım",
  "Gönlümün efendisi", "Sevgili", "Kalbim senin", "Seni sevmek güzel",
  "Sevdiğim", "Aşkımsın", "Gönül verdim", "Sana sarılmak", "Seni çok özledim",
  "Sevgimsin", "Cananım", "Gülüşün yeter", "Kalbimin kraliçesi",
  "Seni seviyorum hayatım", "Aşk dolu", "Seninleyim", "Yüreğimsin",
  "Mutluluğum", "Sen varsın", "Seni seviyorum aşkım"
];

const reds = ["#ff1f1f", "#e01616", "#ff3b3b", "#d41414", "#ff5252", "#c91212"];
const black = "#000000";
const white = "#ffffff";
const halo = "#ffc4c4";
const darkRed = "#2a0404";

function randomItem(items) {
  return items[Math.floor(Math.random() * items.length)];
}

function shuffle(items) {
  const copy = [...items];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

function hexRgb(hex) {
  return [parseInt(hex.slice(1, 3), 16), parseInt(hex.slice(3, 5), 16), parseInt(hex.slice(5, 7), 16)];
}

function blend(a, b, t) {
  t = Math.max(0, Math.min(1, t));
  const ca = hexRgb(a);
  const cb = hexRgb(b);
  return "#" + ca.map((v, i) => Math.round(v + (cb[i] - v) * t).toString(16).padStart(2, "0")).join("");
}

function heartFrame(count = 600) {
  const points = [];
  for (let i = 0; i < count; i++) {
    const t = 2 * Math.PI * i / count;
    const x = 16 * Math.sin(t) ** 3;
    const y = 13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t);
    points.push([centerX + x * scale, centerY - (y + 2.5) * scale]);
  }
  return points;
}

function scanRanges(frame) {
  const ys = frame.map(point => point[1]);
  const yMin = Math.floor(Math.min(...ys)) - 1;
  const yMax = Math.ceil(Math.max(...ys)) + 2;
  const ranges = {};
  const n = frame.length;

  for (let y = yMin; y <= yMax; y++) {
    const crossings = [];
    for (let i = 0; i < n; i++) {
      const [x1, y1] = frame[i];
      const [x2, y2] = frame[(i + 1) % n];
      if ((y1 <= y && y < y2) || (y2 <= y && y < y1)) {
        crossings.push(x1 + (y - y1) * (x2 - x1) / (y2 - y1));
      }
    }
    crossings.sort((a, b) => a - b);
    ranges[y] = [];
    for (let i = 0; i < crossings.length - 1; i += 2) {
      ranges[y].push([crossings[i], crossings[i + 1]]);
    }
  }
  return { ranges, yMin, yMax };
}

function lightAt(x, y, depth) {
  const heightValue = Math.min(1, depth / 140);
  let glow = 0;
  for (const [lx, ly] of [[centerX - 190, centerY - 150], [centerX - 150, centerY + 20]]) {
    glow = Math.max(glow, Math.exp(-((Math.hypot(x - lx, y - ly) / 130) ** 2)));
  }
  return [Math.max(0, Math.min(1, 0.58 + 0.27 * heightValue + 0.35 * glow)), glow];
}

function measure(text, size) {
  context.save();
  context.font = `700 ${size}px Arial`;
  const width = context.measureText(text).width;
  context.restore();
  return width;
}

function fillHeart() {
  const frame = heartFrame();
  const { ranges, yMin, yMax } = scanRanges(frame);
  const shortWords = [...words].sort((a, b) => a.length - b.length).slice(0, 8);
  const wordsOut = [];

  function rowRanges(rowY) {
    const y0 = Math.floor(rowY - 7.5);
    const ym = Math.floor(rowY);
    const y1 = Math.floor(rowY + 7.5);
    const result = [];

    for (const [left, right] of (ranges[ym] || [])) {
      let leftBound = left;
      let rightBound = right;
      let valid = true;
      for (const yy of [y0, y1]) {
        const matches = (ranges[yy] || []).filter(([a, b]) => a < rightBound && b > leftBound);
        if (!matches.length) {
          valid = false;
          break;
        }
        leftBound = Math.max(leftBound, matches[0][0]);
        rightBound = Math.min(rightBound, matches[0][1]);
      }
      if (valid && rightBound - leftBound > 30) {
        result.push([leftBound + 3, rightBound - 3]);
      }
    }
    return result;
  }

  for (let rowY = yMin + 9; rowY < yMax - 6; rowY += rowSpacing) {
    for (const [left, right] of rowRanges(rowY)) {
      const rowWidth = right - left;
      const selected = [];
      let used = 0;

      while (true) {
        const remaining = rowWidth - used - wordSpacing * selected.length;
        const candidates = [];
        const previousText = selected.length ? selected[selected.length - 1][0] : "";
        const pool = previousText === "Aşkım"
          ? ["Aşkımsın", ...shuffle(words).slice(0, 10), ...shortWords]
          : [...shuffle(words).slice(0, 10), ...shortWords];
        for (const text of shuffle(pool)) {
          const size = randomItem(sizes);
          const textWidth = measure(text, size);
          if (textWidth <= remaining) candidates.push([text, size, textWidth]);
        }
        if (!candidates.length) break;
        const adjacentLove = previousText === "Aşkım"
          ? candidates.find(item => item[0] === "Aşkımsın")
          : null;
        const choice = adjacentLove || (remaining < 160
          ? candidates.reduce((best, item) => item[2] > best[2] ? item : best)
          : randomItem(candidates));
        selected.push(choice);
        used += choice[2];
      }

      if (!selected.length) continue;
      const gap = selected.length === 1 ? 0 : Math.min(24, (rowWidth - used) / (selected.length - 1));
      const total = used + gap * (selected.length - 1);
      let x = left + (rowWidth - total) / 2;
      for (const [text, size, textWidth] of selected) {
        wordsOut.push({ x: x + textWidth / 2, y: rowY, text, size });
        x += textWidth + gap;
      }
    }
  }

  for (const word of wordsOut) {
    let depth = Infinity;
    for (let i = 0; i < frame.length; i += 3) {
      depth = Math.min(depth, Math.hypot(word.x - frame[i][0], word.y - frame[i][1]));
    }
    const angle = (Math.atan2(word.x - centerX, -(word.y - centerY)) % (2 * Math.PI));
    const [light, glow] = lightAt(word.x, word.y, depth);
    let color = blend(darkRed, randomItem(reds), light);
    color = blend(color, "#ff9a9a", 0.55 * Math.max(0, glow - 0.35));
    word.key = [Math.floor(depth / 30), angle];
    word.color = color;
  }

  wordsOut.sort((a, b) => a.key[0] - b.key[0] || a.key[1] - b.key[1]);
  return wordsOut;
}

let heartWords = [];
let frameNumber = 0;
let nextWord = 0;
let active = new Map();
let visible = [];

function restart() {
  context.clearRect(0, 0, width, height);
  frameNumber = 0;
  nextWord = 0;
  active.clear();
  visible = [];
  heartWords = fillHeart();
  const interval = setupSeconds * 60 / Math.max(1, heartWords.length);
  heartWords.forEach((word, i) => word.time = Math.floor(i * interval));
}

function highlight(word, duration = 36) {
  active.set(word, [frameNumber, duration]);
}

function drawWord(word, offsetX = 0, offsetY = 0, sizeExtra = 0, color = word.color) {
  context.save();
  context.textAlign = "center";
  context.textBaseline = "middle";
  context.font = `700 ${word.size + sizeExtra}px Arial`;
  context.fillStyle = color;
  context.fillText(word.text, word.x + offsetX, word.y + offsetY);
  context.restore();
}

function update() {
  frameNumber++;
  context.fillStyle = black;
  context.fillRect(0, 0, width, height);

  while (nextWord < heartWords.length && heartWords[nextWord].time <= frameNumber) {
    const word = heartWords[nextWord];
    visible.push(word);
    highlight(word, 36);
    nextWord++;
  }

  if (frameNumber > 40 && frameNumber % 4 === 0 && visible.length) {
    highlight(randomItem(visible), 40 + Math.floor(Math.random() * 31));
  }

  const sinus = Math.sin(frameNumber * 0.03);
  for (const word of visible) {
    drawWord(word, 4 * (0.9 + 0.9 * sinus), 3.2, 0, blend(black, word.color, 0.20));
    drawWord(word, 2 * (0.9 + 0.9 * sinus), 1.6, 0, blend(black, word.color, 0.42));

    const state = active.get(word);
    if (state) {
      const [start, duration] = state;
      let progress = (frameNumber - start) / duration;
      if (progress >= 1) {
        drawWord(word);
        active.delete(word);
      } else {
        const transition = Math.max(0, (progress - 0.25) / 0.75) ** 0.7;
        drawWord(word, 0, 0, 3, blend(black, halo, 0.8 * (1 - progress) ** 1.5));
        drawWord(word, 0, 0, 0, blend(white, word.color, transition));
      }
    } else {
      drawWord(word);
    }
  }

  requestAnimationFrame(update);
}

document.getElementById("restart").addEventListener("click", restart);
restart();
requestAnimationFrame(update);
