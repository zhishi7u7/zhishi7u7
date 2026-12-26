/*
 * 青山农场 · 像素封面场景
 * ------------------------------------------------------------
 * 在 320 × 100（个人主页头图）/ 320 × 160（社交预览）的低分辨率画布上
 * 逐像素绘制，再用 image-rendering: pixelated 整倍放大。
 * 配色与构图参考温馨像素农场游戏，但建筑、人物、动物、植物全部为原创绘制。
 */
(function () {
  "use strict";

  var canvas = document.getElementById("farm");
  if (!canvas) return;

  var query = new URLSearchParams(location.search);
  var social = query.get("size") === "social";
  var W = 320;
  var H = social ? 160 : 100;
  var DY = social ? 58 : 0;
  var ROW_DROP = 2; // 房屋与农场前景整排下沉 2 个像素格（1280 宽头图中为 8px）
  var G = 85; // 地面基准行（头图）

  canvas.width = W;
  canvas.height = H;
  var ctx = canvas.getContext("2d");
  ctx.imageSmoothingEnabled = false;

  var C = {
    skyDeep: "#3681bd",
    skyTop: "#3b88c4",
    horizon: "#ffe3a6",
    ink: "#3a2116",
    outline: "#2a170f",
    soil: "#7a4a30",
    soilDark: "#5e3826",
    soilLight: "#98613e",
    grassDark: "#3f743c",
    grassDeep: "#2f5a35",
    grass: "#5a9745",
    grassMid: "#6eaa51",
    grassLight: "#8cc35f",
    leafHi: "#b4d86c",
    leafSun: "#e5d878",
    cream: "#f7e4b6",
    creamHi: "#fff1c9",
    creamShade: "#d8b47f",
    wood: "#6d3f28",
    woodLight: "#9d6641",
    woodHi: "#c98e58",
    roof: "#c75a37",
    roofLight: "#e77d48",
    roofDark: "#95402b",
    roofDeep: "#7c3226",
    barn: "#b34735",
    barnLight: "#cf5d45",
    barnDark: "#8a312a",
    barnRoof: "#8f3b35",
    barnRoofLight: "#b45345",
    barnRoofDark: "#68292b",
    trim: "#f3dfb3",
    trimShade: "#d8ba87",
    gold: "#f7c454",
    goldLight: "#ffe38c",
    goldDeep: "#df9b37",
    glass: "#ffd573",
    glassHi: "#fff0ae",
    waterDeep: "#2f8ea7",
    water: "#3faabe",
    waterLight: "#57c5ce",
    ripple: "#b6f2e5",
    rippleHi: "#ecfbe5"
  };

  // ---------- 基础像素绘制 ----------
  function R(x, y, w, h, c) {
    ctx.fillStyle = c;
    ctx.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h));
  }
  function P(x, y, c) { R(x, y, 1, 1, c); }
  function L(x0, y0, x1, y1, c, t) {
    t = t || 1;
    var dx = Math.abs(x1 - x0);
    var sx = x0 < x1 ? 1 : -1;
    var dy = -Math.abs(y1 - y0);
    var sy = y0 < y1 ? 1 : -1;
    var err = dx + dy;
    var off = Math.floor((t - 1) / 2);
    for (var i = 0; i < 500; i++) {
      R(x0 - off, y0 - off, t, t, c);
      if (x0 === x1 && y0 === y1) break;
      var e2 = 2 * err;
      if (e2 >= dy) { err += dy; x0 += sx; }
      if (e2 <= dx) { err += dx; y0 += sy; }
    }
  }
  function E(cx, cy, rx, ry, c) {
    for (var y = -ry; y <= ry; y++) {
      var span = Math.round(rx * Math.sqrt(Math.max(0, 1 - (y * y) / (ry * ry))));
      R(cx - span, cy + y, 2 * span + 1, 1, c);
    }
  }
  function disc(cx, cy, r, c) {
    for (var y = -r; y <= r; y++) {
      var span = Math.round(Math.sqrt(Math.max(0, r * r - y * y)));
      R(cx - span, cy + y, 2 * span + 1, 1, c);
    }
  }

  // ---------- 天空 ----------
  function drawSky() {
    var horizon = 45 + DY;
    var bands = [
      "#3b88c4", "#4797d0", "#58a8da", "#70bce2",
      "#8dd0e9", "#acdfe9", "#c8e9df", "#e1efd0", "#f3eab8"
    ];
    for (var y = 0; y < horizon; y++) {
      var d = horizon - y;
      var col;
      if (d > 40) {
        var extra = d - 40;
        col = extra > 48 ? "#3681bd"
          : extra > 36 ? "#3986c2"
          : extra > 24 ? "#3b88c4"
          : extra > 12 ? "#3e8cc7"
          : "#4293cc";
        if (extra > 12 && extra <= 48 && extra % 12 === 0) {
          var prev = extra > 36 ? "#3986c2" : extra > 24 ? "#3b88c4" : extra > 12 ? "#3e8cc7" : "#4293cc";
          for (var xd = 0; xd < W; xd += 2) {
            if ((xd / 2) % 2 === 0) P(xd, y, prev);
          }
        }
      } else {
        var idx = Math.min(8, Math.floor((40 - d) / 5));
        col = bands[idx];
        if (d < 3) col = C.horizon;
        if (d > 2 && d < 40 && d % 5 === 0) {
          var prevCol = bands[Math.max(0, idx - 1)];
          for (var xs = (idx % 2); xs < W; xs += 2) P(xs, y, prevCol);
        }
        if (d === 2) {
          for (var xw = 0; xw < W; xw += 2) P(xw, y, "#f9e7b3");
        }
        if (d === 1) col = "#ffe3a6";
      }
      R(0, y, W, 1, col);
    }
    R(0, horizon - 1, W, 1, C.horizon);
    // 地平线下的薄雾层，衔接暖色天际与蓝色远山，保证画布完全不透明
    var haze = ["#dcebd4", "#c2e1d8", "#a7d3dc", "#8cbed5", "#79abca", "#6c9abf"];
    for (var hi = 0; hi < haze.length; hi++) {
      R(0, horizon + hi * 2, W, 2, haze[hi]);
    }
    R(0, horizon + haze.length * 2, W, 40, "#6c9abf");
  }

  function drawSun(cx, cy) {
    for (var y = -12; y <= 12; y++) {
      for (var x = -12; x <= 12; x++) {
        var d2 = x * x + y * y;
        if (d2 <= 121) {
          var c = d2 > 78 ? "#f7e3a0" : d2 > 45 ? "#ffe17c" : d2 > 20 ? "#ffe892" : "#fff3b8";
          P(cx + x, cy + y, c);
        }
      }
    }
    disc(cx, cy, 4, "#fff7d6");
    P(cx - 1, cy - 2, "#fffdf0");
    P(cx + 1, cy - 2, "#fffdf0");
    P(cx - 2, cy, "#fffdf0");
    // 方块光芒
    R(cx - 16, cy, 3, 1, "#ffe79f");
    R(cx + 14, cy, 3, 1, "#ffe79f");
    R(cx, cy - 16, 1, 3, "#ffe79f");
    R(cx, cy + 14, 1, 3, "#ffe79f");
    P(cx - 11, cy - 11, "#ffe79f");
    P(cx + 11, cy - 11, "#ffe79f");
    P(cx - 11, cy + 11, "#ffe79f");
    P(cx + 11, cy + 11, "#ffe79f");
  }

  function cloudBig(x, y) {
    // 底部冷影
    R(x + 3, y + 6, 33, 2, "#b8dfe8");
    R(x + 8, y + 8, 15, 1, "#b8dfe8");
    // 主体
    R(x + 1, y + 4, 38, 3, "#e8f7f4");
    R(x + 6, y + 2, 13, 3, "#fff7e6");
    R(x + 11, y, 10, 6, "#fff7e6");
    R(x + 19, y + 1, 13, 5, "#f8fcf2");
    R(x + 29, y + 3, 9, 3, "#e8f7f4");
    // 高光/轮廓
    R(x + 13, y, 5, 1, "#ffffff");
    R(x + 22, y + 1, 6, 1, "#ffffff");
    R(x + 7, y + 2, 4, 1, "#fffdf3");
    R(x + 11, y + 5, 14, 1, "#f3faf0");
  }

  function cloudSmall(x, y) {
    R(x + 2, y + 4, 18, 2, "#b8dfe8");
    R(x + 1, y + 2, 22, 2, "#e8f7f4");
    R(x + 5, y + 1, 7, 2, "#fff7e6");
    R(x + 8, y, 6, 4, "#fff7e6");
    R(x + 14, y + 1, 6, 3, "#f8fcf2");
    R(x + 10, y, 3, 1, "#ffffff");
  }

  function bird(x, y, c) {
    P(x - 2, y, c);
    P(x - 1, y + 1, c);
    P(x, y, c);
    P(x + 1, y + 1, c);
    P(x + 2, y, c);
  }

  // 热气球（社交预览加长天空）
  function drawBalloon(cx, top) {
    var cy = top + 11;
    for (var dy = -10; dy <= 10; dy++) {
      var hw = Math.round(9.5 * Math.sqrt(Math.max(0.1, 1 - (dy * dy) / 112)));
      for (var dx = -hw; dx <= hw; dx++) {
        var c;
        if (Math.abs(dx) >= hw) c = "#4b2a1d";
        else if (dx <= -5) c = "#f4db9b";
        else if (dx <= -2) c = "#ffd262";
        else if (dx <= 2) c = "#e66c4f";
        else if (dx <= 5) c = "#ffd262";
        else c = "#73c1dc";
        P(cx + dx, cy + dy, c);
      }
    }
    // 高光与绑带
    R(cx - 6, cy - 6, 3, 1, "#fff2c6");
    R(cx - 7, cy - 4, 2, 2, "#fff2c6");
    R(cx - 8, cy + 3, 17, 1, "#593421");
    R(cx - 5, cy + 8, 11, 1, "#73382b");
    // 绳索
    L(cx - 3, cy + 10, cx - 2, cy + 17, "#5e4a36");
    L(cx + 3, cy + 10, cx + 2, cy + 17, "#5e4a36");
    // 吊篮
    R(cx - 4, cy + 16, 9, 6, "#4b2a1d");
    R(cx - 3, cy + 17, 7, 4, "#9a5b35");
    R(cx - 3, cy + 17, 7, 1, "#c9864e");
    R(cx - 2, cy + 20, 5, 1, "#734024");
  }

  // ---------- 远山 ----------
  function mountain(cx, peakY, baseY, halfW, main, shade, snow) {
    for (var y = peakY; y <= baseY; y++) {
      var t = (y - peakY) / (baseY - peakY);
      var hw = Math.max(1, Math.round(t * halfW));
      R(cx - hw, y, 2 * hw + 1, 1, main);
      var sx = cx + Math.max(0, Math.round(hw * 0.22));
      var sw = cx + hw - sx + 1;
      if (sw > 0 && hw > 1) R(sx, y, sw, 1, shade);
      if (snow && y - peakY <= 3) {
        var swh = y - peakY === 0 ? 1 : y - peakY === 1 ? 2 : 3;
        swh = Math.min(swh, hw);
        R(cx - swh, y, 2 * swh + 1, 1, y - peakY === 3 ? "#d8e7e8" : "#eff6ec");
        if (y === peakY) P(cx, y, "#ffffff");
      }
    }
  }

  function drawMountains() {
    // 最远一层蓝山
    var far = "#7d9fc3", farShade = "#6387b0";
    R(0, 58, W, 15, far);
    mountain(22, 38, 59, 17, far, farShade, false);
    mountain(66, 43, 59, 14, far, farShade, false);
    mountain(101, 38, 59, 16, far, farShade, false);
    mountain(142, 31, 60, 18, far, farShade, true);
    mountain(181, 42, 60, 14, far, farShade, false);
    mountain(226, 35, 60, 18, far, farShade, true);
    mountain(268, 30, 60, 19, far, farShade, true);
    mountain(302, 40, 60, 15, far, farShade, false);
    // 近一层青绿山
    var mid = "#558b92", midShade = "#477780";
    R(0, 62, W, 12, mid);
    mountain(12, 47, 63, 19, mid, midShade, false);
    mountain(50, 49, 63, 16, mid, midShade, false);
    mountain(88, 46, 63, 18, mid, midShade, false);
    mountain(124, 50, 63, 16, mid, midShade, false);
    mountain(160, 47, 63, 19, mid, midShade, false);
    mountain(201, 49, 63, 18, mid, midShade, false);
    mountain(241, 46, 63, 18, mid, midShade, false);
    mountain(283, 48, 63, 17, mid, midShade, false);
    mountain(316, 46, 63, 15, mid, midShade, false);
    // 山脚薄雾
    for (var x = 0; x < W; x += 4) {
      if ((x / 4) % 3 !== 1) R(x, 61, 2, 1, "#a7cfc3");
    }
    // 山脊小松树剪影
    var trees = [4, 9, 15, 79, 84, 91, 157, 163, 170, 250, 257, 294, 300, 308];
    trees.forEach(function (tx, i) {
      var ty = 59 - (i % 3);
      P(tx, ty - 4, "#3f7368");
      R(tx - 1, ty - 3, 3, 2, "#3f7368");
      R(tx - 2, ty - 1, 5, 2, "#3f7368");
      P(tx, ty + 1, "#355f5d");
    });
  }

  // ---------- 起伏草地 ----------
  function hill(baseY, amp, wavelength, phase, color, hi, dark, seed) {
    for (var x = 0; x < W; x++) {
      var t = (x + phase) / wavelength * Math.PI * 2;
      var y = Math.round(baseY - amp * Math.sin(t) - amp * 0.32 * Math.sin(t * 2.3 + 1.1));
      R(x, y, 1, H + 12 - y, color);
      P(x, y, hi);
      if (x > 0 && (x * 13 + seed) % 29 < 2) P(x, y + 1, hi);
      if ((x * 7 + seed) % 17 < 4) P(x, y + 3, dark);
      if ((x * 11 + seed) % 31 < 3) P(x, y + 5, dark);
    }
  }

  // ---------- 松树 ----------
  function pine(x, baseY, h, halfW, main, light, dark) {
    for (var r = 0; r < h; r++) {
      var hw = Math.max(0, Math.round(r * halfW / h));
      var y = baseY - h + r;
      R(x - hw, y, 2 * hw + 1, 1, main);
      if (hw >= 2) {
        R(x - hw, y, Math.max(1, Math.round(hw * 0.45)), 1, light);
        R(x + Math.ceil(hw * 0.45), y, Math.max(1, Math.floor(hw * 0.5)), 1, dark);
      }
    }
    R(x - 1, baseY - 3, 2, 3, "#5e3f2b");
    P(x - 1, baseY - 3, "#8d603f");
  }

  // ---------- 干草/木牌等小物 ----------
  function tuft(x, y, c1, c2) {
    P(x, y - 1, c1);
    P(x - 1, y, c1);
    P(x + 1, y, c2);
    P(x + 2, y - 1, c2);
    P(x - 2, y, c2);
    P(x, y, c1);
    P(x + 1, y - 1, c1);
  }

  function flower(x, y, petal, center) {
    P(x, y + 2, "#4d8b45");
    P(x, y + 3, "#3d743e");
    P(x - 1, y, petal);
    P(x + 1, y, petal);
    P(x, y - 1, petal);
    P(x, y + 1, petal);
    P(x, y, center || "#ffe17c");
  }

  // ---------- 左侧远景松林 ----------
  function drawLeftPines() {
    pine(4, 83, 31, 10, "#3d7148", "#5a9256", "#2f5a3c");
    pine(12, 82, 24, 9, "#356746", "#548d54", "#2a5239");
    pine(19, 80, 16, 7, "#40794c", "#63a05d", "#315d3e");
    // 几株小灌木
    E(7, 82, 5, 3, "#3b7042");
    E(6, 81, 3, 2, "#5d9551");
    P(4, 80, "#82b75f");
  }

  // ---------- 右侧风车 + 小丘 ----------
  function drawWindmill() {
    // 小丘
    E(304, 87, 28, 9, "#6ba653");
    E(303, 85, 23, 7, "#8bc25f");
    E(300, 83, 15, 4, "#a6d36f");
    // 塔身上窄下宽
    var cx = 302;
    for (var y = 57; y <= 82; y++) {
      var hw = 4 + Math.round((y - 57) * 5 / 25);
      R(cx - hw, y, 2 * hw + 1, 1, "#e0c797");
      R(cx - hw, y, 2, 1, "#f4e1b5");
      R(cx + hw - 1, y, 2, 1, "#b6986c");
    }
    // 砖石纹理
    [[-2, 67], [2, 70], [-3, 73], [1, 76], [-1, 79]].forEach(function (p) {
      P(cx + p[0], p[1], "#c5aa7c");
      P(cx + p[0] + 1, p[1], "#ad9168");
    });
    // 门与小窗
    R(cx - 2, 76, 5, 6, "#6e3f29");
    R(cx - 1, 77, 3, 5, "#a76941");
    P(cx + 1, 80, "#ffd56a");
    R(cx - 1, 66, 3, 4, "#5e3827");
    R(cx - 1, 67, 3, 2, "#8bd1dd");
    P(cx, 67, "#e9fbee");
    // 红色塔帽
    for (var ry = 51; ry <= 58; ry++) {
      var hw2 = 1 + Math.round((ry - 51) * 6 / 7);
      R(cx - hw2, ry, 2 * hw2 + 1, 1, "#b54a35");
      R(cx - hw2, ry, Math.max(1, Math.round(hw2 * 0.55)), 1, "#da6f4a");
      R(cx + Math.ceil(hw2 * 0.45), ry, Math.max(1, Math.floor(hw2 * 0.55)), 1, "#87342b");
    }
    R(cx - 7, 58, 15, 1, "#7a2e28");

    // 四片方帆
    function sail(x, y, w, h) {
      R(x - 1, y - 1, w + 2, h + 2, "#57382a");
      R(x, y, w, h, "#f6e3ad");
      R(x, y, w, 1, "#fff2ca");
      for (var yy = y + 2; yy < y + h; yy += 2) R(x, yy, w, 1, "#c89f65");
      R(x + Math.floor(w / 2) - 1, y, 2, h, "#8e5c3d");
      R(x, y + Math.floor(h / 2) - 1, w, 2, "#8e5c3d");
      R(x + 1, y + 1, Math.max(1, Math.floor(w / 3)), 1, "#fff7d7");
    }
    // 帆轴
    R(301, 46, 2, 30, "#5b3a2a");
    R(287, 60, 30, 2, "#5b3a2a");
    sail(298, 46, 9, 12);
    sail(298, 64, 9, 12);
    sail(287, 56, 12, 9);
    sail(307, 56, 9, 9);
    // 轮毂
    R(300, 59, 5, 5, "#5b3a2a");
    R(301, 60, 3, 3, "#f0bd52");
    P(302, 61, "#fff0aa");
    P(303, 62, "#a66b36");
  }

  // ---------- 筒仓 ----------
  function drawSilo() {
    var cx = 274;
    for (var y = 50; y <= 58; y++) {
      var hw = Math.max(1, Math.round((y - 50) * 8 / 8));
      R(cx - hw, y, 2 * hw + 1, 1, "#b44b35");
      R(cx - hw, y, Math.max(1, Math.round(hw * 0.7)), 1, "#da7045");
      R(cx + Math.ceil(hw * 0.45), y, Math.max(1, Math.floor(hw * 0.55)), 1, "#8b332b");
    }
    R(cx - 10, 59, 21, 1, "#c65a3b");
    R(cx - 10, 60, 21, 1, "#7f302a");
    // 筒身
    R(cx - 9, 60, 19, 26, "#d9c8a2");
    R(cx - 9, 60, 4, 26, "#f2e3bd");
    R(cx + 5, 60, 5, 26, "#b29d7b");
    R(cx - 9, 60, 19, 1, "#8e7b61");
    [65, 71, 77, 83].forEach(function (yy) {
      R(cx - 9, yy, 19, 1, "#9d896b");
      R(cx - 9, yy + 1, 3, 1, "#f0dfb7");
    });
    R(cx - 3, 62, 1, 23, "#c3b18f");
    R(cx + 2, 62, 1, 23, "#c3b18f");
    // 小圆窗
    R(cx - 2, 69, 5, 5, "#6d412d");
    R(cx - 1, 70, 3, 3, "#ffe17c");
    P(cx - 1, 70, "#fff3be");
    P(cx, 70, "#fff3be");
  }

  // ---------- 谷仓 ----------
  function drawBarn() {
    var cx = 235;
    // 屋顶：折线双坡
    for (var y = 50; y <= 67; y++) {
      var hw;
      if (y <= 59) hw = 10 + Math.round((y - 50) * 1.0);
      else hw = 19 + Math.round((y - 59) * 1.25);
      R(cx - hw, y, 2 * hw + 1, 1, C.barnRoof);
      var hiW = Math.max(1, Math.round(hw * 0.34));
      R(cx - hw, y, hiW, 1, C.barnRoofLight);
      var sx = cx + Math.round(hw * 0.42);
      R(sx, y, cx + hw - sx + 1, 1, C.barnRoofDark);
      if (y % 3 === 0) {
        R(cx - hw + 3, y, 2 * hw - 6, 1, "#7a2f30");
        R(cx - hw + 4, y + 1, Math.max(1, Math.round(hw * 0.3)), 1, "#a64941");
      }
    }
    // 屋脊与折线白色饰边
    R(cx - 11, 50, 23, 1, "#6c2b2d");
    R(cx - 19, 59, 39, 1, C.trim);
    R(cx - 19, 60, 39, 1, C.trimShade);
    // 屋檐白边
    R(cx - 30, 67, 61, 2, C.trim);
    R(cx - 30, 68, 61, 1, C.trimShade);
    R(cx - 29, 69, 59, 1, "#74332c");

    // 山墙与小窗
    for (var wy = 50; wy <= 56; wy++) {
      var hw3 = Math.max(1, wy - 48);
      R(cx - hw3, wy, 2 * hw3 + 1, 1, "#f0d6a0");
    }
    // 干草阁楼开口
    R(cx - 7, 57, 15, 10, C.trim);
    R(cx - 5, 58, 11, 8, "#462320");
    R(cx - 4, 63, 9, 2, "#f2c357");
    R(cx - 3, 62, 4, 1, "#ffe18a");
    P(cx + 3, 62, "#e4ad48");
    P(cx + 2, 61, "#f7cf6f");
    R(cx - 8, 54, 17, 2, "#7b3b2c");
    R(cx - 7, 54, 12, 1, "#ab5e3e");
    P(cx, 55, "#33201c");
    P(cx, 56, "#33201c");
    // 吊钩
    R(cx + 6, 55, 1, 3, "#4a2c22");
    P(cx + 6, 58, "#e4b24b");
    R(cx - 9, 57, 1, 10, "#6c302a");
    R(cx + 8, 57, 1, 10, "#6c302a");

    // 木板墙
    R(211, 69, 49, 17, C.barn);
    R(211, 69, 3, 17, C.barnLight);
    R(254, 69, 6, 17, C.barnDark);
    R(211, 69, 49, 2, "#7c2d2a");
    [217, 222, 227, 232, 237, 242, 247, 252].forEach(function (x) {
      R(x, 72, 1, 13, "#94342c");
      P(x + 1, 73, "#ca5842");
      P(x + 1, 79, "#ca5842");
    });
    // 白色立柱与基座
    R(210, 69, 2, 17, C.trim);
    R(259, 69, 2, 17, C.trim);
    R(210, 69, 1, 17, "#fff0c9");
    R(211, 85, 49, 1, "#8b7765");
    for (var fs = 0; fs < 48; fs += 6) P(213 + fs, 85, "#6f5e50");

    // 大门
    R(222, 72, 27, 15, C.trim);
    R(223, 72, 25, 1, C.trimShade);
    R(224, 73, 23, 12, "#43221e");
    R(225, 74, 9, 11, "#8c3129");
    R(237, 74, 9, 11, "#8c3129");
    R(234, 74, 3, 11, "#3c1f1c");
    R(226, 74, 2, 11, "#a43d31");
    R(238, 74, 2, 11, "#a43d31");
    L(226, 75, 232, 83, C.trim, 1);
    L(232, 75, 226, 83, C.trim, 1);
    L(238, 75, 244, 83, C.trim, 1);
    L(244, 75, 238, 83, C.trim, 1);
    // 门把手与合页
    P(232, 80, "#ffe18c");
    P(231, 80, "#f4c15a");
    P(240, 80, "#ffe18c");
    [[225, 76], [225, 82], [246, 76], [246, 82]].forEach(function (p) { P(p[0], p[1], "#d6a14c"); });
    // 右侧小窗
    R(250, 76, 7, 6, C.trim);
    R(251, 77, 5, 4, "#42231e");
    R(253, 77, 1, 4, C.trim);
    R(251, 79, 5, 1, C.trim);
    P(251, 77, "#ffd573");
    P(255, 77, "#ffd573");
    // 左侧草垛
    R(212, 81, 8, 4, "#e8b951");
    R(212, 81, 8, 1, "#ffe088");
    R(212, 82, 8, 1, "#c58f39");
    P(214, 82, "#a87631");
    P(218, 82, "#a87631");
    P(212, 83, "#f4ce68");
    // 谷仓灯
    R(248, 73, 2, 2, "#ffe37f");
    P(248, 72, "#5b3828");
    P(248, 75, "#ffd262");

    // 通风塔与风向标
    R(cx - 5, 52, 11, 1, "#f1ddb0");
    R(cx - 5, 53, 11, 5, "#ead2a4");
    R(cx - 5, 53, 2, 5, "#fff0c9");
    R(cx - 1, 54, 3, 4, "#42231e");
    for (var cy = 44; cy <= 51; cy++) {
      var hw4 = Math.max(1, Math.round((cy - 43) * 6 / 8));
      R(cx - hw4, cy, 2 * hw4 + 1, 1, "#a34135");
      R(cx - hw4, cy, Math.max(1, Math.round(hw4 * 0.5)), 1, "#cc614c");
      R(cx + Math.ceil(hw4 * 0.4), cy, Math.max(1, Math.floor(hw4 * 0.6)), 1, "#7c2f2c");
    }
    R(cx - 7, 51, 15, 1, "#6f2b28");
    // 风向标
    R(cx, 36, 1, 8, "#3a2a24");
    R(cx - 6, 38, 13, 1, "#3a2a24");
    P(cx - 7, 38, "#3a2a24");
    P(cx - 6, 37, "#3a2a24");
    P(cx - 6, 39, "#3a2a24");
    // 小公鸡剪影
    R(cx - 1, 34, 4, 2, "#3a2a24");
    P(cx + 3, 33, "#3a2a24");
    P(cx + 4, 33, "#3a2a24");
    P(cx + 4, 32, "#3a2a24");
    P(cx - 2, 33, "#3a2a24");
    P(cx - 3, 32, "#3a2a24");
    P(cx, 36, "#3a2a24");
  }

  // ---------- 大树 ----------
  function drawOak() {
    // 阴影
    E(111, 85, 19, 3, "#3d723e");
    // 树干
    R(109, 63, 8, 22, "#5e3d28");
    R(109, 63, 2, 22, "#8b5b3c");
    R(115, 63, 2, 22, "#422b1f");
    R(105, 83, 7, 2, "#5e3d28");
    R(116, 83, 8, 2, "#5e3d28");
    R(105, 83, 4, 1, "#8b5b3c");
    R(120, 83, 3, 1, "#7b4f35");
    [[111, 68], [113, 72], [110, 76], [114, 80], [112, 82]].forEach(function (p) {
      P(p[0], p[1], "#452b20");
    });
    P(112, 67, "#a96f48");
    P(110, 73, "#a96f48");
    // 枝干
    L(110, 68, 97, 62, "#5e3d28", 3);
    L(116, 66, 129, 61, "#5e3d28", 3);
    L(112, 65, 114, 55, "#5e3d28", 3);
    L(117, 64, 125, 55, "#513422", 2);
    L(108, 64, 102, 57, "#513422", 2);
    // 后层深色树冠
    E(99, 60, 9, 5, "#2f5d39");
    E(121, 59, 10, 5, "#2f5d39");
    E(110, 56, 12, 5, "#2f5d39");
    E(129, 63, 7, 4, "#2f5d39");
    E(94, 65, 6, 3, "#2f5d39");
    // 中层主绿
    E(102, 57, 8, 4, "#458443");
    E(116, 54, 9, 5, "#4f9147");
    E(125, 61, 7, 3, "#458443");
    E(108, 62, 8, 3, "#4f9147");
    E(96, 63, 5, 3, "#458443");
    // 受光层
    E(100, 54, 4, 2, "#6fa94f");
    E(113, 51, 5, 2, "#6fa94f");
    E(123, 56, 4, 2, "#6fa94f");
    E(105, 59, 4, 2, "#6fa94f");
    E(92, 61, 3, 1, "#6fa94f");
    // 高光叶簇
    R(97, 51, 4, 2, "#9bc65c");
    R(94, 52, 2, 1, "#9bc65c");
    R(109, 48, 5, 2, "#a6d063");
    R(118, 50, 4, 2, "#9bc65c");
    R(125, 54, 3, 1, "#9bc65c");
    R(102, 56, 3, 2, "#9bc65c");
    R(91, 59, 2, 1, "#9bc65c");
    // 金色轮廓叶片
    P(97, 50, C.leafSun);
    P(98, 50, "#cfe07a");
    P(110, 47, C.leafSun);
    P(111, 47, "#f0df8b");
    P(119, 49, C.leafSun);
    P(126, 53, "#cfe07a");
    P(103, 55, C.leafSun);
    // 暗部叶片纹理
    [[105, 53], [112, 56], [120, 57], [128, 62], [97, 64], [116, 61], [107, 62], [124, 63], [102, 60]].forEach(function (p) {
      P(p[0], p[1], "#3a7040");
      P(p[0] + 1, p[1], "#3a7040");
    });
    // 苹果
    [[101, 57], [118, 54], [126, 61], [107, 61], [93, 62], [122, 58]].forEach(function (p) {
      P(p[0], p[1], "#d9573e");
      P(p[0] + 1, p[1], "#e96a4d");
      P(p[0], p[1] - 1, "#ff9b6b");
      P(p[0] + 1, p[1] + 1, "#a73b2d");
    });
  }

  // ---------- 农舍 ----------
  function drawHouse() {
    // 地面阴影
    E(52, 85, 38, 3, "#3d703c");
    // 烟囱
    R(67, 45, 8, 12, "#9c8573");
    R(67, 45, 2, 12, "#c3ad97");
    R(73, 47, 2, 10, "#75604f");
    R(65, 43, 11, 2, "#5e4135");
    R(66, 45, 9, 1, "#7e5e4e");
    P(69, 50, "#75604f"); P(70, 50, "#75604f");
    P(72, 54, "#6c5748"); P(71, 57, "#6c5748");
    // 炊烟
    E(71, 41, 2, 1, "#f2ead8");
    E(73, 38, 2, 2, "#ebe3d2");
    E(69, 34, 2, 2, "#f5eedb");
    E(72, 30, 2, 1, "#ebe3d2");
    P(70, 42, "#cfc7b7");
    P(73, 39, "#d8d0be");
    P(70, 35, "#d8d0be");
    P(71, 31, "#d8d0be");

    // 主屋顶（从屋脊向外展开的阶梯坡面）
    for (var y = 52; y <= 66; y++) {
      var hw = Math.round(11 + (y - 52) * 24 / 15);
      R(52 - hw, y, 2 * hw + 1, 1, C.roof);
      // 左坡的亮面
      var hiW = Math.max(2, Math.round(hw * 0.38));
      R(52 - hw, y, hiW, 1, C.roofLight);
      // 右坡阴面
      var sx = 52 + Math.round(hw * 0.36);
      R(sx, y, 52 + hw - sx + 1, 1, C.roofDark);
      // 屋瓦层次
      if (y % 3 === 1) {
        R(52 - hw + 3, y, 2 * hw - 5, 1, "#a64630");
        R(52 - hw + 4, y + 1, Math.max(1, Math.round(hw * 0.32)), 1, "#f2965a");
      }
      if (y % 5 === 0) {
        for (var tx = 52 - hw + 6; tx < 52 + hw - 3; tx += 7) P(tx, y, "#f4a35e");
      }
    }
    // 屋脊压顶
    R(40, 51, 25, 2, C.roofDeep);
    R(42, 51, 18, 1, "#c45b3b");
    P(44, 51, "#e98451");
    P(54, 51, "#e98451");
    // 屋檐
    R(16, 66, 73, 2, "#5e3524");
    R(18, 66, 69, 1, "#a06c47");
    R(17, 68, 70, 1, "#c1976a");

    // 墙面
    R(24, 68, 56, 17, "#f2d6a0");
    R(26, 70, 52, 13, "#f8deb0");
    R(24, 68, 56, 2, "#c59d6e");
    R(24, 68, 2, 17, "#6b402b");
    R(78, 68, 2, 17, "#6b402b");
    P(24, 68, "#9e6b48");
    R(24, 70, 56, 1, "#7c4d33");
    R(25, 83, 54, 1, "#8b5739");
    R(24, 84, 15, 2, "#d2ad7c");
    R(39, 84, 22, 2, "#d2ad7c");
    R(61, 84, 19, 2, "#d2ad7c");
    R(25, 84, 54, 1, "#e2c08f");
    // 石基
    R(24, 84, 56, 2, "#a38b72");
    for (var fx = 26; fx < 78; fx += 7) {
      R(fx, 84, 3, 2, "#8f7862");
      P(fx + 3, 85, "#c3ad91");
    }

    // 老虎窗
    for (var dy = 48; dy <= 53; dy++) {
      var dhw = Math.max(1, dy - 47);
      R(52 - dhw, dy, 2 * dhw + 1, 1, "#c75a37");
      R(52 - dhw, dy, Math.max(1, Math.round(dhw * 0.55)), 1, "#ed8650");
      R(52 + Math.ceil(dhw * 0.4), dy, Math.max(1, Math.floor(dhw * 0.6)), 1, "#95402b");
    }
    R(46, 54, 13, 1, "#5e3524");
    R(48, 55, 9, 12, "#f4d9a5");
    R(48, 55, 9, 1, "#ffeac0");
    R(48, 55, 2, 12, "#fff0c9");
    R(56, 55, 1, 12, "#c59d6e");
    R(50, 57, 6, 7, "#5b3322");
    R(51, 58, 4, 5, C.glass);
    R(51, 58, 4, 2, C.glassHi);
    R(53, 58, 1, 5, "#5b3322");
    R(51, 60, 4, 1, "#5b3322");
    P(51, 61, "#e8a44d");

    // 左窗
    function windowBox(x, y) {
      R(x, y, 12, 9, "#5b3322");
      R(x + 1, y + 1, 10, 7, C.glass);
      R(x + 1, y + 1, 9, 2, C.glassHi);
      R(x + 1, y + 6, 9, 1, "#e8a84e");
      R(x + 5, y + 1, 1, 7, "#5b3322");
      R(x + 1, y + 4, 10, 1, "#5b3322");
      P(x + 2, y + 2, "#fffbe0");
      P(x + 8, y + 5, "#b97834");
      // 窗台花箱
      R(x - 1, y + 9, 14, 2, "#6d3e27");
      R(x - 1, y + 9, 14, 1, "#a56b43");
      R(x, y + 8, 12, 1, "#4e8c45");
      P(x + 1, y + 8, "#78b65a");
      P(x + 4, y + 8, "#78b65a");
      P(x + 8, y + 8, "#78b65a");
      P(x + 10, y + 8, "#78b65a");
      // 花朵
      P(x + 1, y + 7, "#ee6d66");
      P(x + 4, y + 7, "#ffd35a");
      P(x + 7, y + 7, "#f593b5");
      P(x + 10, y + 7, "#fff0c4");
      P(x + 3, y + 8, "#e9a34c");
      P(x + 6, y + 8, "#d9534f");
    }
    windowBox(28, 72);
    windowBox(64, 72);

    // 门廊顶棚与小柱
    R(45, 71, 20, 2, "#9b402d");
    R(46, 70, 18, 1, "#c75a37");
    R(47, 70, 11, 1, "#e8834e");
    R(45, 73, 20, 1, "#5e3524");
    R(45, 74, 2, 11, "#6f412a");
    R(46, 74, 1, 11, "#a17049");
    R(63, 74, 2, 11, "#6f412a");
    R(63, 74, 1, 11, "#a17049");
    R(45, 84, 20, 1, "#b47d4c");
    R(45, 85, 20, 1, "#875a3a");

    // 正门
    R(48, 72, 15, 13, "#5b3322");
    R(50, 74, 11, 11, "#8b4a2d");
    R(50, 74, 2, 11, "#ab643e");
    R(53, 74, 1, 11, "#6a3924");
    R(57, 74, 1, 11, "#6a3924");
    R(60, 74, 1, 11, "#6a3924");
    R(52, 75, 7, 5, C.glass);
    R(52, 75, 7, 1, C.glassHi);
    R(55, 75, 1, 5, "#5b3322");
    R(52, 77, 7, 1, "#5b3322");
    P(59, 82, "#ffe08b");
    P(59, 81, "#c99644");
    R(48, 84, 15, 1, "#b59a7d");
    // 门牌与壁灯
    R(62, 72, 4, 1, "#4f6f79");
    P(63, 73, "#ffe680");
    P(63, 74, "#ffd25a");
    P(64, 73, "#e9b248");

    // 左侧爬山虎
    [[25, 80], [26, 79], [25, 77], [26, 75], [25, 73], [27, 72], [27, 77]].forEach(function (p, i) {
      P(p[0], p[1], i % 2 ? "#5b9850" : "#7fba5e");
      P(p[0] + 1, p[1], "#447a44");
    });
    P(26, 78, "#f08aa0");
    P(25, 74, "#ffd26a");
    P(27, 81, "#f6a4b6");

    // 门廊小盆栽（盆景）
    R(38, 82, 8, 1, "#c86a45");
    R(39, 83, 6, 2, "#a44731");
    R(40, 83, 2, 1, "#d77a4e");
    R(41, 80, 2, 2, "#6d3f28");
    P(40, 79, "#6d3f28");
    P(44, 80, "#6d3f28");
    R(39, 77, 6, 2, "#4c8848");
    R(38, 78, 2, 2, "#5c9b4e");
    R(44, 77, 2, 2, "#5c9b4e");
    R(40, 76, 4, 1, "#85bd5d");
    R(41, 78, 3, 1, "#3e7540");
    P(39, 77, "#b6d96f");
    P(43, 76, "#cfe07a");
  }

  // ---------- 邮箱与风车玩具 ----------
  function drawMailAndPinwheel() {
    // 邮箱
    E(11, 85, 5, 1, "#3f753e");
    R(11, 80, 2, 5, "#5f3d28");
    R(11, 80, 1, 5, "#8b5c3b");
    R(7, 75, 9, 5, "#4e93b8");
    R(8, 74, 7, 1, "#74bdd9");
    R(7, 75, 9, 1, "#8bd2e5");
    R(7, 76, 2, 4, "#356f91");
    R(8, 78, 7, 1, "#3f7fa4");
    P(13, 77, "#fff1c9");
    P(14, 77, "#fff1c9");
    P(15, 78, "#fff1c9");
    // 小红旗
    R(16, 73, 1, 5, "#6a3c28");
    R(16, 73, 3, 2, "#e25643");
    P(16, 73, "#ff8a70");

    // 彩色小风车（frontend 实验的象征）
    R(20, 79, 1, 6, "#7a4c31");
    P(20, 79, "#b47c50");
    var t = "#4b2a1d";
    // 四片不同颜色的叶片
    R(19, 72, 3, 1, t); R(18, 73, 4, 1, t); R(17, 74, 5, 1, "#e76a50");
    R(21, 75, 3, 1, t); R(21, 76, 2, 1, "#ffd15a");
    R(18, 76, 3, 1, t); R(17, 75, 3, 1, "#6ac6de");
    R(20, 73, 3, 3, "#fdf0c3");
    R(20, 74, 2, 2, "#fff7dc");
    P(20, 75, "#4b2a1d");
    P(21, 74, "#f0b24c");
    // 风车叶片边缘的彩色小方块
    P(18, 74, "#ff8a67"); P(22, 73, "#ffe37e"); P(22, 76, "#8bd9e8"); P(17, 75, "#93dbe8");
  }

  // ---------- 树旁长凳、猫、母鸡 ----------
  function drawYardLife() {
    // 长凳
    E(98, 85, 9, 2, "#3c6e3d");
    // 靠背
    R(91, 78, 15, 2, "#a66f47");
    R(91, 78, 15, 1, "#ca9865");
    R(91, 81, 15, 2, "#8d5a3b");
    R(91, 81, 15, 1, "#af7d54");
    R(91, 78, 2, 7, "#6f432c");
    R(104, 78, 2, 7, "#6f432c");
    P(91, 78, "#b8865e");
    P(104, 78, "#b8865e");
    // 座面和腿
    R(89, 82, 19, 2, "#b17b4e");
    R(89, 82, 19, 1, "#d19f6a");
    R(89, 84, 2, 2, "#70432c");
    R(106, 84, 2, 2, "#70432c");
    R(93, 84, 1, 1, "#70432c");
    P(105, 84, "#4b2f22");

    // 橘猫坐在长凳上（面朝左看母鸡）
    R(96, 78, 6, 4, "#e68f47");
    R(96, 78, 2, 4, "#ffc987");
    R(101, 78, 1, 4, "#b96835");
    R(95, 82, 4, 1, "#ffd39a");
    R(94, 75, 6, 4, "#ee9d55");
    P(94, 74, "#ee9d55");
    P(95, 74, "#ffc987");
    P(99, 74, "#ee9d55");
    P(100, 74, "#d98744");
    P(95, 76, "#4f3224");
    P(98, 76, "#4f3224");
    P(95, 78, "#fff0d2");
    P(96, 78, "#fff0d2");
    P(94, 77, "#f6a6a3");
    P(93, 77, "#fff0d2");
    // 尾巴
    R(102, 80, 2, 1, "#e68f47");
    R(103, 81, 2, 1, "#e68f47");
    R(104, 82, 1, 3, "#d6813f");
    P(104, 84, "#a95c30");
    P(102, 80, "#ffc07a");
    P(99, 78, "#c9793c");

    // 母鸡 A（啄食）
    R(103, 81, 5, 3, "#f8ecd0");
    R(103, 81, 3, 1, "#fff8e5");
    R(107, 82, 1, 2, "#ddcba6");
    R(108, 79, 2, 2, "#f0e0be");
    P(109, 78, "#d1bd93");
    R(101, 82, 3, 3, "#fff3d7");
    P(101, 81, "#e05a48");
    P(102, 81, "#e05a48");
    P(100, 83, "#eea43f");
    P(100, 84, "#d98e2c");
    P(102, 83, "#493126");
    R(103, 85, 1, 1, "#e7a545");
    R(105, 85, 1, 1, "#e7a545");
    P(105, 83, "#e5d2ad");
    P(106, 83, "#e5d2ad");
    P(102, 82, "#fff9eb");

    // 母鸡 B（朝右）
    R(110, 81, 5, 3, "#e9d7b3");
    R(110, 81, 3, 1, "#f7e9cb");
    R(114, 82, 1, 2, "#c9b38c");
    R(109, 79, 2, 2, "#d9c49b");
    P(108, 78, "#f7e9cb");
    R(114, 81, 3, 3, "#f2dfbb");
    P(115, 80, "#e05a48");
    P(116, 80, "#e05a48");
    P(117, 83, "#eea43f");
    P(115, 82, "#493126");
    R(111, 85, 1, 1, "#e7a545");
    R(113, 85, 1, 1, "#e7a545");
    P(111, 83, "#bfa97f");
    P(112, 82, "#bfa97f");
    P(114, 83, "#fff7e6");
    // 几粒谷子
    P(99, 84, "#f3c45a");
    P(101, 85, "#e4ad44");
    P(108, 84, "#ffd56f");
  }

  // ---------- 菜园 ----------
  function drawFence() {
    // 后排矮木栅栏
    R(131, 76, 74, 1, "#a97549");
    R(131, 79, 74, 1, "#8a5b3a");
    for (var x = 131; x <= 204; x += 9) {
      R(x, 72, 2, 9, "#805234");
      R(x, 72, 1, 9, "#bd8857");
      P(x, 71, "#d5a16b");
      P(x + 1, 72, "#d5a16b");
    }
    R(131, 76, 74, 1, "#c18c5a");
  }

  function soilBed() {
    // 土壤块面与垄沟
    R(133, 76, 71, 4, C.soil);
    R(128, 80, 77, 4, "#75472e");
    R(125, 84, 81, 2, "#6e412a");
    // 明亮的垄顶
    R(133, 76, 71, 1, C.soilLight);
    R(128, 80, 77, 1, "#96603c");
    R(125, 84, 81, 1, "#8e5a38");
    // 垄间阴影
    R(134, 79, 69, 1, C.soilDark);
    R(129, 83, 75, 1, "#5d3726");
    R(126, 86, 79, 1, "#533120");
    // 土粒
    var grains = [[136, 77], [147, 77], [160, 78], [176, 77], [190, 77], [199, 78], [131, 81], [143, 82], [158, 81], [172, 82], [191, 81], [203, 82], [134, 85], [152, 85], [169, 85], [181, 85], [197, 85]];
    grains.forEach(function (g, i) { P(g[0], g[1], i % 2 ? "#9b6540" : "#5a3524"); });
    // 边缘草叶
    [[133, 75], [140, 75], [150, 75], [159, 75], [171, 75], [196, 75], [204, 75], [128, 79], [136, 79], [155, 79], [171, 79], [185, 79], [200, 79]].forEach(function (p) {
      R(p[0], p[1], 2, 1, "#4e8840");
      P(p[0] + 1, p[1] - 1, "#7db85a");
    });
    // 右侧入口踏石
    R(198, 84, 7, 2, "#d3b17d");
    R(198, 84, 7, 1, "#ecd09d");
    P(203, 85, "#a58055");
  }

  function sunflower(x, baseY, height) {
    var cy = baseY - height + 4;
    var stemTop = cy + 4;
    // 茎与叶
    R(x, stemTop, 2, baseY - stemTop + 1, "#3f7d40");
    P(x, stemTop + 1, "#69a955");
    P(x + 1, stemTop + 4, "#2f6538");
    R(x - 4, cy + 7, 4, 1, "#59a04c");
    P(x - 4, cy + 6, "#7fbd61");
    R(x + 2, cy + 8, 4, 1, "#59a04c");
    P(x + 5, cy + 7, "#7fbd61");
    if (height > 11) {
      R(x - 3, cy + 9, 3, 1, "#4d9047");
      P(x - 3, cy + 8, "#75b35a");
    }
    // 11 × 11 圆润花盘
    var rows = [
      ".....O.....",
      "...OYHYO...",
      "..OYYYYYO..",
      ".OYYYHYYYO.",
      ".YYYCCSYYY.",
      "OYYYCSCYYYO",
      ".YYYCDCYYY.",
      ".OYYYYYYYO.",
      "..OYYYYYO..",
      "...OYHYO...",
      ".....O....."
    ];
    var map = {
      "O": "#e59a2f",
      "Y": "#ffd24a",
      "H": "#ffe98b",
      "C": "#92522e",
      "S": "#c6814b",
      "D": "#6c3a25"
    };
    for (var r = 0; r < rows.length; r++) {
      for (var c = 0; c < rows[r].length; c++) {
        var ch = rows[r].charAt(c);
        if (ch !== ".") P(x - 5 + c, cy - 5 + r, map[ch]);
      }
    }
    // 花瓣边缘的深色点缀与花心暗籽
    P(x - 3, cy - 1, "#7a3f27");
    P(x + 1, cy + 1, "#7a3f27");
    P(x + 2, cy - 1, "#f6bd41");
    P(x - 2, cy + 2, "#f6bd41");
  }

  function corn(x, baseY, height) {
    var top = baseY - height;
    R(x, top, 2, height, "#4a8c3f");
    R(x, top, 1, height, "#73b35a");
    // 玉米穗
    R(x + 2, top + 5, 2, 3, "#f4c456");
    P(x + 2, top + 5, "#ffe38c");
    P(x + 3, top + 6, "#d99f38");
    R(x - 1, top + 7, 2, 2, "#5c9f4c");
    // 叶片
    R(x - 4, top + 4, 4, 1, "#5ca24b");
    P(x - 4, top + 3, "#83bf65");
    R(x + 2, top + 3, 4, 1, "#4a8c3f");
    P(x + 5, top + 2, "#74b45a");
    R(x - 5, top + 8, 5, 1, "#579a48");
    P(x - 5, top + 7, "#7ab85e");
    R(x + 2, top + 9, 4, 1, "#4a8c3f");
    // 顶穗
    R(x - 1, top - 2, 1, 2, "#e7cf74");
    R(x + 2, top - 1, 1, 2, "#e7cf74");
    P(x, top - 2, "#fff0a5");
  }

  function cabbage(x, baseY) {
    var top = baseY - 4;
    R(x + 1, top, 3, 1, "#8fc965");
    R(x, top + 1, 5, 2, "#79b95b");
    R(x + 1, top + 3, 3, 1, "#4f8d47");
    P(x + 1, top, "#c0e28a");
    P(x + 2, top + 1, "#b3dc81");
    P(x + 3, top + 2, "#4d8746");
    P(x + 1, top + 2, "#5f9f50");
    R(x - 1, top + 2, 1, 1, "#5c9f50");
    R(x + 5, top + 2, 1, 1, "#5c9f50");
    P(x + 4, top + 3, "#3e753d");
  }

  function carrot(x, baseY) {
    var top = baseY - 3;
    R(x, top - 3, 1, 3, "#4c9147");
    P(x + 1, top - 2, "#72b25b");
    P(x - 1, top - 2, "#72b25b");
    P(x + 1, top - 4, "#9acd70");
    P(x - 1, top - 1, "#5c9f4d");
    R(x, top, 2, 2, "#e98a3f");
    P(x, top, "#ffb65d");
    P(x + 1, top + 1, "#b75c2e");
  }

  function pumpkin(x, baseY) {
    var top = baseY - 5;
    // 茎
    R(x + 3, top - 1, 2, 2, "#55753a");
    P(x + 4, top - 1, "#84a553");
    // 外轮廓
    R(x + 1, top + 1, 5, 1, "#b64a27");
    R(x, top + 2, 7, 2, "#e8893f");
    R(x + 1, top + 4, 5, 1, "#c66632");
    // 亮面与瓣纹
    R(x + 1, top + 1, 3, 1, "#ffb45f");
    R(x + 1, top + 2, 2, 2, "#ffc36d");
    R(x + 3, top + 2, 1, 3, "#c66531");
    R(x + 5, top + 2, 1, 2, "#b5542b");
    P(x + 2, top + 3, "#ffd489");
    P(x + 6, top + 4, "#994322");
    P(x, top + 3, "#b5542b");
    P(x + 2, top + 5, "#9e4824");
  }

  function strawberry(x, baseY) {
    var top = baseY - 4;
    E(x + 3, top + 2, 4, 3, "#3f7e43");
    E(x + 2, top + 1, 3, 2, "#5b9b4f");
    R(x + 1, top, 3, 1, "#8ec569");
    R(x + 5, top + 1, 2, 1, "#78b55c");
    P(x + 1, top + 2, "#f04f48");
    P(x + 2, top + 2, "#ff7f6b");
    P(x + 5, top + 3, "#e64843");
    P(x + 3, top + 4, "#db3e3d");
    P(x + 6, top + 4, "#ff9a80");
    P(x + 4, top + 3, "#fff1b8");
    P(x, top + 3, "#315f39");
    P(x + 2, top + 5, "#315f39");
    P(x + 5, top + 5, "#315f39");
  }

  function melon(x, baseY) {
    var top = baseY - 5;
    E(x + 3, top + 3, 4, 3, "#2e6a3b");
    E(x + 3, top + 2, 4, 2, "#4b9349");
    R(x + 1, top + 2, 5, 1, "#7dbb5c");
    P(x + 1, top + 2, "#b4df7d");
    R(x + 3, top + 1, 1, 4, "#2f6d3d");
    R(x + 5, top + 3, 1, 3, "#2f6d3d");
    P(x + 6, top + 3, "#8bc86a");
    P(x + 2, top + 4, "#c0e78b");
    R(x + 3, top, 2, 1, "#4d7d3b");
  }

  function drawField() {
    drawFence();
    soilBed();
    // 后排除草高秆：向日葵与玉米
    sunflower(135, 78, 11);
    sunflower(144, 78, 13);
    sunflower(153, 78, 10);
    corn(161, 78, 11);
    corn(168, 78, 9);
    corn(198, 78, 10);
    corn(202, 78, 8);
    // 中排圆白菜与胡萝卜
    [130, 137, 144, 151, 158, 165].forEach(function (x) { cabbage(x, 82); });
    [173, 177, 195, 200].forEach(function (x) { carrot(x, 82); });
    // 前排南瓜、草莓、西瓜
    pumpkin(133, 85);
    pumpkin(147, 85);
    pumpkin(161, 85);
    strawberry(170, 85);
    strawberry(187, 85);
    melon(195, 85);
  }

  // ---------- 稻草人 ----------
  function drawScarecrow() {
    // 影子
    E(182, 85, 10, 2, "#3b6d3d");
    // 木桩与横杆
    R(181, 65, 2, 20, "#7b4d32");
    R(181, 65, 1, 20, "#a16c46");
    R(172, 69, 20, 3, "#845334");
    R(172, 69, 20, 1, "#b67f52");
    R(172, 71, 20, 1, "#6b412c");
    // 稻草手
    R(170, 70, 2, 4, "#e4b44c");
    P(170, 73, "#f4ce6e");
    P(171, 74, "#c79139");
    R(192, 70, 2, 4, "#e4b44c");
    P(193, 73, "#f4ce6e");
    P(192, 74, "#c79139");
    P(170, 69, "#f6d77f");
    P(193, 69, "#f6d77f");

    // 衬衫袖子与身体
    R(175, 69, 6, 4, "#c65441");
    R(184, 69, 6, 4, "#c65441");
    R(175, 69, 5, 1, "#e47758");
    R(185, 69, 5, 1, "#e47758");
    R(176, 70, 2, 2, "#f3c7a0");
    R(186, 70, 2, 2, "#f3c7a0");
    R(178, 69, 8, 5, "#c65441");
    R(179, 70, 2, 2, "#8d362e");
    R(183, 72, 2, 2, "#e27b5c");
    // 背带裤
    R(178, 73, 8, 7, "#5b87a7");
    R(178, 73, 8, 1, "#86b2c8");
    R(178, 73, 2, 5, "#4a7595");
    R(185, 73, 1, 7, "#3e6785");
    R(179, 70, 1, 4, "#5b87a7");
    R(184, 70, 1, 4, "#486f8e");
    P(179, 70, "#d9b051");
    P(184, 70, "#d9b051");
    // 补丁
    R(182, 76, 3, 2, "#f0c36d");
    P(182, 77, "#c89345");
    P(184, 76, "#fff0b0");
    // 裤脚稻草
    R(178, 80, 2, 2, "#e4b44c");
    R(184, 80, 2, 2, "#e4b44c");
    P(179, 82, "#c79139");
    P(185, 82, "#c79139");
    // 头部（麻布袋）
    R(180, 62, 5, 1, "#f4d9a2");
    R(179, 63, 7, 1, "#eac486");
    R(178, 64, 9, 4, "#e7bf7e");
    R(178, 68, 9, 1, "#c99659");
    R(179, 63, 2, 5, "#fbe2ae");
    R(185, 65, 2, 3, "#c99659");
    // 眼睛与微笑
    P(180, 65, "#4f3122");
    P(179, 64, "#4f3122");
    P(181, 64, "#4f3122");
    P(180, 66, "#4f3122");
    P(184, 65, "#4f3122");
    P(183, 64, "#4f3122");
    P(185, 64, "#4f3122");
    P(184, 66, "#4f3122");
    // 腮红与鼻子
    P(179, 67, "#df8d72");
    P(185, 67, "#df8d72");
    P(182, 66, "#e8943c");
    P(182, 67, "#c4732c");
    // 缝线嘴
    P(180, 68, "#6c4329");
    P(181, 68, "#6c4329");
    P(183, 68, "#6c4329");
    P(184, 68, "#6c4329");
    P(182, 68, "#6c4329");

    // 草帽檐与帽冠
    R(174, 62, 17, 1, "#6f4528");
    R(175, 61, 15, 2, "#d8a851");
    R(175, 61, 13, 1, "#f1c970");
    R(189, 61, 1, 2, "#a8753a");
    R(178, 58, 9, 3, "#e5b65a");
    R(178, 58, 2, 3, "#ffe090");
    R(186, 58, 1, 3, "#b88740");
    R(178, 60, 9, 1, "#b74737");
    P(180, 60, "#e8785d");
    P(184, 58, "#fff0a6");
    P(176, 61, "#f8da85");
    P(190, 61, "#c79a4d");
    // 帽檐阴影
    R(179, 63, 7, 1, "#9b6d3c");
    P(174, 62, "#e3b65c");
    P(190, 62, "#b3843f");

    // 停在手臂上的蓝鸟
    R(173, 67, 4, 3, "#58a3d6");
    R(173, 67, 3, 1, "#8cc9eb");
    R(174, 70, 3, 1, "#3e7eae");
    P(172, 66, "#4d95c8");
    P(172, 68, "#8cc9eb");
    P(173, 66, "#3e7eae");
    P(172, 69, "#f4a24b");
    P(174, 68, "#f4a24b");
    P(175, 68, "#fff3d3");
    P(176, 69, "#e57b43");
    P(177, 66, "#3e7eae");
    P(177, 68, "#3e7eae");
    P(173, 71, "#d9a14a");
    P(175, 71, "#d9a14a");
  }

  // ---------- 小机器人农工 ----------
  function drawRobot() {
    E(125, 85, 7, 2, "#3c6f3d");
    // 腿与脚
    R(123, 83, 2, 2, "#8b5a3c");
    R(127, 83, 2, 2, "#7b4e34");
    R(122, 84, 3, 1, "#5a3a29");
    R(127, 84, 3, 1, "#5a3a29");
    P(123, 85, "#443026");
    P(128, 85, "#443026");
    // 身体
    R(122, 79, 7, 4, "#d7874a");
    R(122, 79, 3, 1, "#f4b36e");
    R(128, 79, 1, 4, "#a65c36");
    R(123, 81, 4, 1, "#b96f3c");
    P(124, 80, "#ffe7a2");
    P(127, 80, "#8bbd60");
    // 手臂与浇水壶
    R(121, 80, 1, 2, "#cd7f48");
    R(129, 80, 1, 2, "#b0683b");
    P(130, 81, "#8bb8c5");
    R(131, 81, 3, 3, "#7baab8");
    R(131, 81, 3, 1, "#b7dbe2");
    P(134, 82, "#8bb8c5");
    P(132, 82, "#5e8c9d");
    P(132, 84, "#4f8698");
    P(134, 84, "#9cdbd6");
    P(131, 80, "#5c8696");
    P(130, 83, "#4f8698");
    // 头部
    R(122, 76, 7, 3, "#f2dfb4");
    R(122, 76, 7, 1, "#fff2d0");
    R(128, 76, 1, 3, "#c9ae82");
    R(123, 77, 5, 2, "#2f4a48");
    P(123, 78, "#82e3dd");
    P(125, 78, "#82e3dd");
    P(124, 78, "#4e8e96");
    P(127, 78, "#5e9997");
    // 叶片天线
    R(124, 74, 1, 2, "#4b8a45");
    P(124, 73, "#86c764");
    P(123, 73, "#b7dc75");
    P(125, 73, "#5b9d4f");
    P(124, 72, "#ddf099");
  }

  // ---------- 池塘、芦苇、鸭子 ----------
  function drawPond() {
    // 岸边阴影与泥岸
    E(302, 86, 24, 7, "#37693d");
    E(302, 86, 22, 6, "#d7bd7b");
    E(302, 86, 21, 5, "#b99f64");
    // 水面
    E(302, 86, 20, 5, C.waterDeep);
    E(301, 85, 18, 4, C.water);
    E(300, 84, 14, 2, C.waterLight);
    // 波纹
    R(287, 82, 7, 1, C.ripple);
    R(287, 82, 3, 1, C.rippleHi);
    R(305, 82, 8, 1, C.ripple);
    R(309, 82, 3, 1, C.rippleHi);
    R(293, 84, 8, 1, C.ripple);
    R(296, 84, 3, 1, C.rippleHi);
    R(310, 85, 6, 1, "#8fddd7");
    R(286, 84, 4, 1, "#2c8da4");
    P(298, 83, "#2b8ba1");
    P(308, 83, "#2b8ba1");
    // 睡莲
    E(288, 84, 3, 1, "#5caf57");
    E(288, 84, 2, 1, "#8fd078");
    P(287, 83, "#ffd6df");
    P(288, 83, "#f58fa8");
    P(289, 83, "#ffd6df");
    P(288, 82, "#f9b6c5");
    E(313, 84, 3, 1, "#4fa252");
    P(313, 83, "#8fd078");
    P(315, 84, "#3d8646");
    E(319, 82, 2, 1, "#5caf57");
    P(318, 82, "#9cd787");
    // 小鸭子
    R(296, 81, 6, 3, "#f7e8bf");
    E(299, 82, 4, 2, "#f7e8bf");
    R(296, 84, 7, 1, "#d7c08c");
    R(297, 82, 4, 1, "#fff3d2");
    P(299, 83, "#d9b77d");
    P(300, 83, "#d9b77d");
    R(294, 80, 3, 3, "#fff3d2");
    P(293, 82, "#f2a640");
    P(292, 82, "#dd8c2c");
    P(295, 81, "#3f2b24");
    P(296, 80, "#fff9e8");
    R(290, 85, 6, 1, C.ripple);
    P(290, 85, C.rippleHi);
    // 芦苇和香蒲
    R(279, 73, 1, 12, "#3f8141");
    R(283, 76, 1, 9, "#4d9347");
    R(277, 78, 1, 7, "#5ca54e");
    R(286, 79, 1, 6, "#4a8e45");
    R(279, 71, 2, 5, "#8c5a37");
    P(279, 71, "#bd8857");
    P(280, 74, "#693d27");
    R(282, 75, 2, 4, "#8c5a37");
    P(282, 75, "#bd8857");
    P(283, 78, "#693d27");
    L(280, 79, 276, 75, "#5ea04c");
    L(283, 80, 288, 77, "#4a8e45");
    L(277, 81, 274, 78, "#6ab058");
    // 岸边小石头
    R(288, 83, 3, 1, "#c9b594");
    P(289, 82, "#e5d4b8");
    R(311, 84, 2, 1, "#b9a580");
  }

  // ---------- 蝴蝶与小景 ----------
  function butterfly(x, y, c1, c2) {
    P(x, y, c1);
    P(x + 2, y, c1);
    P(x, y + 1, c2);
    P(x + 2, y + 1, c2);
    P(x + 1, y + 1, "#4a3025");
    P(x + 1, y + 2, "#4a3025");
  }

  function drawDetails() {
    // 草丛
    var tufts = [
      [3, 84, "#8fc766", "#5b9c4e"], [8, 85, "#b0d67c", "#72b158"],
      [14, 84, "#8fc766", "#5b9c4e"], [22, 85, "#a5d276", "#6eaa52"],
      [84, 84, "#9fd076", "#68a656"], [88, 85, "#b5d982", "#73b05a"],
      [108, 84, "#a7d37b", "#6da850"], [117, 85, "#b8dc86", "#79b45d"],
      [128, 85, "#9bcb72", "#639f50"], [159, 84, "#9bcb72", "#5f9a4e"],
      [189, 84, "#8bc067", "#5c9a4f"], [205, 85, "#9bcb72", "#639f50"],
      [264, 84, "#92c46c", "#5e9a4e"], [277, 84, "#b1d67d", "#6ba755"],
      [318, 85, "#9bcb72", "#639f50"]
    ];
    tufts.forEach(function (t) { tuft(t[0], t[1], t[2], t[3]); });

    // 小花
    flower(6, 82, "#fff1c9", "#ffd35a");
    flower(18, 82, "#f7a1ba", "#ffe17c");
    flower(86, 82, "#fff1c9", "#ffcf56");
    flower(120, 82, "#8bd2f0", "#fff1a8");
    flower(158, 83, "#ffd56a", "#c56f2e");
    flower(206, 82, "#fff1c9", "#ffd35a");
    flower(269, 82, "#ffd56a", "#b9632d");
    flower(283, 81, "#f9b5c5", "#fff1a8");
    flower(316, 81, "#fff1c9", "#ffd35a");

    // 蝴蝶
    butterfly(138, 61, "#ffd56a", "#f5926b");
    butterfly(158, 66, "#f7a1ba", "#ffd6df");
    butterfly(126, 74, "#fff1c9", "#8bd2f0");
    butterfly(286, 76, "#ffe17c", "#f7a1ba");
  }

  // 一只风筝（社交预览加长天空）
  function drawKite(cx, top) {
    var rows = [
      "....#....",
      "...###...",
      "..##o##..",
      ".###ooo#.",
      "###ooooo#",
      "###ooooo#",
      ".###ooo#.",
      "..##o##..",
      "...###...",
      "....#...."
    ];
    for (var r = 0; r < rows.length; r++) {
      for (var c = 0; c < rows[r].length; c++) {
        var ch = rows[r].charAt(c);
        if (ch === ".") continue;
        var x = cx - 4 + c;
        var y = top + r;
        var col = ch === "#" ? "#3a2116" : (c <= 4 ? "#f07a58" : "#ffd15a");
        P(x, y, col);
      }
    }
    // 十字骨架与高光
    R(cx - 1, top + 2, 2, 6, "#ffe6a0");
    R(cx - 3, top + 5, 6, 1, "#9c4d2f");
    P(cx - 2, top + 2, "#ffd7a3");
    P(cx - 1, top + 3, "#fff0bf");
    // 飘带尾巴与蝴蝶结
    var tail = [[0, 10], [-1, 11], [-1, 12], [0, 13], [1, 14], [1, 15], [0, 16], [-1, 17], [-2, 18], [-2, 19], [-1, 20], [0, 21], [1, 22], [0, 23], [-1, 24]];
    tail.forEach(function (p, i) { P(cx + p[0], top + p[1], i % 3 === 0 ? "#ffe38c" : "#f2c15d"); });
    P(cx - 2, top + 12, "#f07a58"); P(cx, top + 12, "#f07a58");
    P(cx - 3, top + 17, "#8fd0e0"); P(cx - 1, top + 17, "#8fd0e0");
    P(cx, top + 22, "#9ccf62"); P(cx + 2, top + 22, "#9ccf62");
  }

  // ---------- 场景装配 ----------
  function drawScene() {
    drawSky();

    // 天空高处（不随地面平移，头图/社交预览共用）
    drawSun(300, 16);

    // 社交预览：更长的天空里加入热气球、高空云和更多飞鸟
    if (social) {
      drawBalloon(34, 8);
      drawKite(256, 66);
      cloudBig(64, 12);
      cloudSmall(118, 9);
      cloudSmall(190, 18);
      cloudBig(228, 8);
      cloudSmall(82, 39);
      // 低空云丝
      R(93, 44, 17, 1, "#eaf6ef");
      R(99, 45, 10, 1, "#d5ebe6");
      R(150, 32, 13, 1, "#eaf6ef");
      R(252, 36, 16, 1, "#eaf6ef");
      R(115, 64, 4, 3, "#34536b");
      bird(119, 64, "#34536b");
      bird(125, 62, "#34536b");
      bird(131, 65, "#34536b");
      bird(139, 61, "#34536b");
      bird(182, 76, "#34536b");
      bird(188, 73, "#34536b");
      bird(196, 78, "#34536b");
    }

    ctx.save();
    ctx.translate(0, DY);

    // 中低空云
    cloudBig(6, 23);
    cloudSmall(232, 31);
    cloudSmall(271, 24);
    // 点点白鸟
    bird(47, 33, "#34536b");
    bird(53, 35, "#34536b");
    bird(256, 35, "#34536b");

    // 山与丘陵
    drawMountains();
    hill(62, 4, 120, 12, "#80bd5f", "#a1d073", "#69a34f", 1);
    hill(67, 4, 96, 66, "#6caa52", "#8bc466", "#589047", 2);
    hill(74, 3, 128, 12, "#5a9845", "#79b556", "#46813d", 3);

    // 左侧松林
    // 从松林、风车、谷仓到农舍、菜园、稻草人、池塘与小景整排同步下移，
    // 让简介牌下方留出更舒展的呼吸空间；远山、丘陵和天空保持原位。
    ctx.save();
    ctx.translate(0, ROW_DROP);

    drawLeftPines();

    // 右侧风车、筒仓、谷仓
    drawWindmill();
    drawSilo();
    drawBarn();

    // 大树与农舍
    drawOak();
    drawHouse();
    drawMailAndPinwheel();

    // 菜园、稻草人、机器人小农工
    drawField();
    drawScarecrow();
    drawRobot();

    // 长凳、橘猫、母鸡
    drawYardLife();

    // 池塘、芦苇、小鸭
    drawPond();

    // 草丛、小花、蝴蝶
    drawDetails();

    ctx.restore();
    ctx.restore();
  }

  drawScene();
})();
