/**
 * Minimax Arena Client Application
 * Handles game interaction, animations, API requests, theme toggle, and SVG/Canvas benchmarking.
 */

document.addEventListener("DOMContentLoaded", () => {
  // State
  let gameState = null;
  let humanPlayer = "X";
  let firstMover = "human";
  let boardSize = 3;
  let difficulty = "hard";
  let algorithm = "alphabeta";
  let useMemo = false;
  let isAiThinking = false;

  // DOM Elements
  const boardEl = document.getElementById("board");
  const turnIndicatorEl = document.getElementById("turnIndicator");
  const aiThinkingBadge = document.getElementById("aiThinkingBadge");
  const hintOutput = document.getElementById("hintOutput");
  const analysisList = document.getElementById("analysisList");
  const historyList = document.getElementById("historyList");
  const metricNodes = document.getElementById("metricNodes");
  const metricTime = document.getElementById("metricTime");
  const metricScore = document.getElementById("metricScore");
  const statWins = document.getElementById("statWins");
  const statDraws = document.getElementById("statDraws");
  const statLosses = document.getElementById("statLosses");
  const themeToggle = document.getElementById("themeToggle");
  const benchmarkModal = document.getElementById("benchmarkModal");
  const closeModalBtn = document.getElementById("closeModalBtn");
  const benchmarkCanvas = document.getElementById("benchmarkCanvas");
  const benchmarkTableWrapper = document.getElementById("benchmarkTableWrapper");

  // Theme Toggle
  themeToggle.addEventListener("click", () => {
    const currentTheme = document.documentElement.getAttribute("data-theme");
    const nextTheme = currentTheme === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", nextTheme);
    localStorage.setItem("minimax_theme", nextTheme);
  });
  const savedTheme = localStorage.getItem("minimax_theme");
  if (savedTheme) {
    document.documentElement.setAttribute("data-theme", savedTheme);
  }

  // Segment Controls
  document.querySelectorAll("[data-player]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      document.querySelectorAll("[data-player]").forEach((b) => b.classList.remove("active"));
      e.target.classList.add("active");
      humanPlayer = e.target.getAttribute("data-player");
    });
  });

  document.querySelectorAll("[data-first]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      document.querySelectorAll("[data-first]").forEach((b) => b.classList.remove("active"));
      e.target.classList.add("active");
      firstMover = e.target.getAttribute("data-first");
    });
  });

  document.getElementById("boardSize").addEventListener("change", (e) => {
    boardSize = parseInt(e.target.value, 10);
  });

  document.getElementById("difficulty").addEventListener("change", (e) => {
    difficulty = e.target.value;
  });

  document.getElementById("algorithm").addEventListener("change", (e) => {
    algorithm = e.target.value;
  });

  document.getElementById("memoToggle").addEventListener("change", (e) => {
    useMemo = e.target.checked;
  });

  document.getElementById("newGameBtn").addEventListener("click", () => startNewGame());
  document.getElementById("undoBtn").addEventListener("click", () => undoMove());
  document.getElementById("hintBtn").addEventListener("click", () => requestHint());
  document.getElementById("benchmarkBtn").addEventListener("click", () => openBenchmark());
  closeModalBtn.addEventListener("click", () => benchmarkModal.classList.add("hidden"));

  // Fetch initial scoreboard
  fetchStats();
  // Start fresh game on load
  startNewGame();

  async function startNewGame() {
    hintOutput.classList.add("hidden");
    analysisList.innerHTML = '<p class="placeholder-text">Analyzing positions...</p>';
    metricNodes.textContent = "-";
    metricTime.textContent = "-";
    metricScore.textContent = "-";

    try {
      const resp = await fetch("/api/new", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          size: boardSize,
          human_player: humanPlayer,
          first_mover: firstMover,
          difficulty: difficulty,
          algo: algorithm,
          memo: useMemo,
        }),
      });
      const data = await resp.json();
      gameState = data.game;
      renderBoard();
      updateStatus();

      // If AI goes first
      if (!gameState.is_over && gameState.current_player !== humanPlayer) {
        triggerAiMove();
      } else {
        fetchAnalysis();
      }
    } catch (err) {
      console.error("Error starting new game:", err);
    }
  }

  function renderBoard() {
    boardEl.innerHTML = "";
    boardEl.className = `board size-${gameState.size}`;

    gameState.cells.forEach((cellVal, idx) => {
      const cellBtn = document.createElement("div");
      cellBtn.className = "cell";
      cellBtn.dataset.index = idx;

      if (cellVal !== " ") {
        cellBtn.classList.add("occupied");
        cellBtn.classList.add(cellVal.toLowerCase());
        cellBtn.textContent = cellVal;
      }

      // Check winning line
      if (gameState.winning_line && gameState.winning_line.includes(idx)) {
        cellBtn.classList.add("winning");
      }

      cellBtn.addEventListener("click", () => handleCellClick(idx));
      boardEl.appendChild(cellBtn);
    });

    renderHistory();
  }

  async function handleCellClick(cellIdx) {
    if (isAiThinking || gameState.is_over) return;
    if (gameState.current_player !== humanPlayer) return;
    if (gameState.cells[cellIdx] !== " ") return;

    try {
      const resp = await fetch("/api/move", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ cell: cellIdx }),
      });
      const data = await resp.json();
      if (data.error) {
        alert(data.error);
        return;
      }
      gameState = data.game;
      renderBoard();
      updateStatus();

      if (gameState.is_over) {
        fetchStats();
      } else {
        triggerAiMove();
      }
    } catch (err) {
      console.error("Move error:", err);
    }
  }

  async function triggerAiMove() {
    isAiThinking = true;
    aiThinkingBadge.classList.remove("hidden");
    turnIndicatorEl.textContent = "AI is thinking...";

    try {
      const resp = await fetch("/api/ai-move", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
      });
      const data = await resp.json();
      isAiThinking = false;
      aiThinkingBadge.classList.add("hidden");

      if (data.error) {
        console.error("AI Move error:", data.error);
        return;
      }

      gameState = data.game;
      metricNodes.textContent = data.nodes.toLocaleString();
      metricTime.textContent = `${data.time_ms} ms`;

      renderBoard();
      updateStatus();
      fetchAnalysis();

      if (gameState.is_over) {
        fetchStats();
      }
    } catch (err) {
      isAiThinking = false;
      aiThinkingBadge.classList.add("hidden");
      console.error("AI Move request failed:", err);
    }
  }

  async function undoMove() {
    if (isAiThinking) return;
    try {
      const resp = await fetch("/api/undo", { method: "POST" });
      const data = await resp.json();
      gameState = data.game;
      renderBoard();
      updateStatus();
      fetchAnalysis();
    } catch (err) {
      console.error("Undo error:", err);
    }
  }

  async function requestHint() {
    if (gameState.is_over) return;
    try {
      const resp = await fetch("/api/hint");
      const data = await resp.json();
      if (data.error) return;

      hintOutput.innerHTML = `<strong>Hint:</strong> Play <strong>Cell ${data.recommended_cell + 1}</strong> (Evaluated score: ${data.score >= 0 ? "+" + data.score : data.score}, searched ${data.nodes} nodes)`;
      hintOutput.classList.remove("hidden");

      // Highlight cell temporarily
      const targetCell = boardEl.children[data.recommended_cell];
      if (targetCell) {
        targetCell.style.outline = "3px solid #eab308";
        setTimeout(() => {
          targetCell.style.outline = "";
        }, 1500);
      }
    } catch (err) {
      console.error("Hint error:", err);
    }
  }

  async function fetchAnalysis() {
    if (gameState.is_over) {
      analysisList.innerHTML = '<p class="placeholder-text">Game Over</p>';
      return;
    }
    try {
      const resp = await fetch("/api/analysis");
      const data = await resp.json();
      if (!data.analysis || data.analysis.length === 0) {
        analysisList.innerHTML = '<p class="placeholder-text">No legal moves available</p>';
        return;
      }

      metricScore.textContent = data.analysis[0].score >= 0 ? `+${data.analysis[0].score}` : data.analysis[0].score;

      analysisList.innerHTML = data.analysis
        .map((item) => {
          let scoreClass = "score-zero";
          if (item.score > 0) scoreClass = "score-pos";
          if (item.score < 0) scoreClass = "score-neg";
          const formattedScore = item.score > 0 ? `+${item.score}` : item.score;
          return `<div class="analysis-item">
            <span>Cell ${item.cell + 1}</span>
            <span class="${scoreClass}">${formattedScore}</span>
          </div>`;
        })
        .join("");
    } catch (err) {
      console.error("Analysis error:", err);
    }
  }

  function updateStatus() {
    if (gameState.is_over) {
      if (gameState.winner) {
        const isHumanWinner = gameState.winner === humanPlayer;
        turnIndicatorEl.textContent = isHumanWinner ? "🏆 You Won!" : "💀 AI Won!";
        turnIndicatorEl.style.color = isHumanWinner ? "var(--color-win)" : "var(--color-o)";
      } else {
        turnIndicatorEl.textContent = "🤝 It's a Draw!";
        turnIndicatorEl.style.color = "var(--color-draw)";
      }
    } else {
      turnIndicatorEl.style.color = "var(--text-primary)";
      if (gameState.current_player === humanPlayer) {
        turnIndicatorEl.textContent = `Your Turn (${humanPlayer})`;
      } else {
        turnIndicatorEl.textContent = `AI's Turn (${gameState.current_player})`;
      }
    }
  }

  function renderHistory() {
    historyList.innerHTML = "";
    if (!gameState.history || gameState.history.length === 0) return;

    gameState.history.forEach((step, idx) => {
      const li = document.createElement("li");
      li.textContent = `Move ${idx + 1}: Player ${step[1]} → Cell ${step[0] + 1}`;
      historyList.appendChild(li);
    });
    historyList.scrollTop = historyList.scrollHeight;
  }

  async function fetchStats() {
    try {
      const resp = await fetch("/api/stats");
      const data = await resp.json();
      const stats = data.stats || { wins: 0, draws: 0, losses: 0 };
      statWins.textContent = stats.wins;
      statDraws.textContent = stats.draws;
      statLosses.textContent = stats.losses;
    } catch (err) {
      console.error("Stats error:", err);
    }
  }

  async function openBenchmark() {
    benchmarkModal.classList.remove("hidden");
    benchmarkTableWrapper.innerHTML = "<p>Running benchmarks...</p>";

    try {
      const resp = await fetch("/api/benchmark");
      const data = await resp.json();
      renderBenchmarkResults(data.results);
    } catch (err) {
      benchmarkTableWrapper.innerHTML = "<p>Failed to run benchmark.</p>";
    }
  }

  function renderBenchmarkResults(results) {
    // 1. Table
    let tableHtml = `<table>
      <thead>
        <tr>
          <th>Position</th>
          <th>Minimax Nodes</th>
          <th>AlphaBeta Nodes</th>
          <th>Pruned %</th>
          <th>Minimax (ms)</th>
          <th>AlphaBeta (ms)</th>
        </tr>
      </thead>
      <tbody>`;

    results.forEach((r) => {
      tableHtml += `<tr>
        <td>${r.name}</td>
        <td>${r.minimax.nodes.toLocaleString()}</td>
        <td><strong>${r.alphabeta.nodes.toLocaleString()}</strong></td>
        <td><strong style="color:var(--color-win)">${r.alphabeta.pruning_pct}%</strong></td>
        <td>${r.minimax.time_ms}</td>
        <td>${r.alphabeta.time_ms}</td>
      </tr>`;
    });
    tableHtml += `</tbody></table>`;
    benchmarkTableWrapper.innerHTML = tableHtml;

    // 2. Pure Canvas Bar Chart
    drawBenchmarkChart(results);
  }

  function drawBenchmarkChart(results) {
    const ctx = benchmarkCanvas.getContext("2d");
    const width = benchmarkCanvas.width;
    const height = benchmarkCanvas.height;
    ctx.clearRect(0, 0, width, height);

    const padLeft = 70;
    const padBottom = 40;
    const padTop = 20;
    const padRight = 20;
    const chartW = width - padLeft - padRight;
    const chartH = height - padTop - padBottom;

    // Find max nodes
    let maxVal = 0;
    results.forEach((r) => {
      if (r.minimax.nodes > maxVal) maxVal = r.minimax.nodes;
    });
    maxVal = maxVal || 1000;

    // Axes
    ctx.strokeStyle = "#475569";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(padLeft, padTop);
    ctx.lineTo(padLeft, height - padBottom);
    ctx.lineTo(width - padRight, height - padBottom);
    ctx.stroke();

    // Bars
    const numGroups = results.length;
    const groupW = chartW / numGroups;
    const barW = groupW * 0.35;

    results.forEach((r, i) => {
      const gx = padLeft + i * groupW + groupW * 0.15;

      const mmH = (r.minimax.nodes / maxVal) * chartH;
      const abH = (r.alphabeta.nodes / maxVal) * chartH;

      // Minimax Bar (Red/Orange)
      ctx.fillStyle = "#f43f5e";
      ctx.fillRect(gx, height - padBottom - mmH, barW, mmH);

      // AlphaBeta Bar (Blue/Cyan)
      ctx.fillStyle = "#38bdf8";
      ctx.fillRect(gx + barW + 4, height - padBottom - abH, barW, abH);

      // Labels
      ctx.fillStyle = "#94a3b8";
      ctx.font = "10px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText(`P${i + 1}`, gx + barW, height - padBottom + 15);
    });

    // Legend
    ctx.fillStyle = "#f43f5e";
    ctx.fillRect(width - 200, 10, 12, 12);
    ctx.fillStyle = "#94a3b8";
    ctx.fillText("Minimax", width - 150, 20);

    ctx.fillStyle = "#38bdf8";
    ctx.fillRect(width - 100, 10, 12, 12);
    ctx.fillStyle = "#94a3b8";
    ctx.fillText("Alpha-Beta", width - 50, 20);
  }
});
