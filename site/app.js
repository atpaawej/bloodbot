(() => {
  // Sliding 1px crimson underline under active inline tabs
  function positionInk(inkEl, activeBtn) {
    if (!inkEl || !activeBtn) return;
    inkEl.style.width = `${activeBtn.offsetWidth}px`;
    inkEl.style.transform = `translateX(${activeBtn.offsetLeft}px)`;
  }

  const installInk = document.getElementById("install-ink");
  const benchInk = document.getElementById("bench-ink");
  const effInk = document.getElementById("eff-ink");

  function syncAllInks() {
    positionInk(installInk, document.querySelector("[data-install-tab].is-active"));
    positionInk(benchInk, document.querySelector("[data-bench-group].is-active"));
    positionInk(effInk, document.querySelector("[data-eff-tab].is-active"));
  }

  window.addEventListener("resize", syncAllInks);

  // 1. Install switcher + copy
  const installTabs = document.querySelectorAll("[data-install-tab]");
  const installPanels = document.querySelectorAll("[data-install-panel]");

  installTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const target = tab.dataset.installTab;
      installTabs.forEach((t) => {
        const active = t === tab;
        t.classList.toggle("is-active", active);
        t.setAttribute("aria-selected", String(active));
      });
      positionInk(installInk, tab);
      installPanels.forEach((p) => {
        const active = p.dataset.installPanel === target;
        p.classList.toggle("is-active", active);
        p.hidden = !active;
      });
    });
  });

  document.querySelectorAll("[data-copy-target]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const el = document.getElementById(btn.dataset.copyTarget);
      if (!el) return;
      const orig = btn.dataset.origLabel || btn.textContent;
      btn.dataset.origLabel = orig;
      const swapLabel = (txt, copied) => {
        btn.classList.add("is-swapping");
        setTimeout(() => {
          btn.textContent = txt;
          btn.classList.toggle("is-copied", copied);
          btn.classList.remove("is-swapping");
        }, 90);
      };
      try {
        await navigator.clipboard.writeText(el.textContent.trim());
        swapLabel("copied", true);
        setTimeout(() => swapLabel(orig, false), 1400);
      } catch {
        swapLabel("select", false);
        setTimeout(() => swapLabel(orig, false), 1400);
      }
    });
  });

  // 2. Benchmarks table with hatched tracks (Track A: 2026-12-28)
  const benchGroups = {
    latency: [
      { label: "cold start → POST", mult: "457× faster", bb: 22.5, hm: 10289.4, bbText: "22.5 ms", hmText: "10,289.4 ms" },
      { label: "1-turn plain wall", mult: "488× faster", bb: 24.4, hm: 11919.2, bbText: "24.4 ms", hmText: "11,919.2 ms" },
      { label: "5-step loop (post-cold)", mult: "115× faster", bb: 41.0, hm: 4700.7, bbText: "~41.0 ms", hmText: "~4,700.7 ms" },
      { label: "40 KB shell wall", mult: "224× faster", bb: 51.2, hm: 11489.2, bbText: "51.2 ms", hmText: "11,489.2 ms" },
    ],
    footprint: [
      { label: "disk footprint", mult: "1,000× smaller", bb: 2.3, hm: 2300, bbText: "2.3 MB", hmText: "2.3 GB" },
      { label: "peak RSS (wait4)", mult: "3.1× lower", bb: 22.6, hm: 70.2, bbText: "22.6 MB", hmText: "70.2 MB" },
      { label: "tool schemas (14 vs 8)", mult: "2.2× tighter", bb: 4466, hm: 9771, bbText: "4,466 B", hmText: "9,771 B" },
      { label: "turn-1 JSON (clean HOME)", mult: "1.6× smaller", bb: 8288, hm: 13441, bbText: "8,288 B", hmText: "13,441 B" },
    ],
  };

  const benchRowsEl = document.getElementById("bench-rows");
  const benchTabs = document.querySelectorAll("[data-bench-group]");

  function renderBenchGroup(group) {
    const rows = benchGroups[group] || [];
    benchRowsEl.innerHTML = rows
      .map(
        (r) => `
      <div class="bench-row">
        <span class="bench-label">${r.label}</span>
        <div class="bench-track-cell">
          <div class="hatched-track">
            <div class="track-fill" data-ratio="${Math.max(0.012, r.bb / r.hm).toFixed(4)}"></div>
          </div>
          <span class="bench-mult">${r.mult}</span>
        </div>
        <span class="bench-val is-bb">${r.bbText}</span>
        <span class="bench-val is-hm">${r.hmText}</span>
      </div>`
      )
      .join("");

    // Animate scaleX from 0 -> ratio on next frame
    requestAnimationFrame(() => {
      benchRowsEl.querySelectorAll(".track-fill").forEach((bar) => {
        bar.style.transform = `scaleX(${bar.dataset.ratio})`;
      });
    });
  }

  renderBenchGroup("latency");

  benchTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const group = tab.dataset.benchGroup;
      benchTabs.forEach((t) => {
        const active = t === tab;
        t.classList.toggle("is-active", active);
        t.setAttribute("aria-selected", String(active));
      });
      positionInk(benchInk, tab);
      renderBenchGroup(group);
    });
  });

  // 3. Demo video chapters
  const video = document.getElementById("demo-video");
  const videoStatus = document.getElementById("video-status");
  const chapterBtns = document.querySelectorAll(".chapter-btn");

  if (video) {
    chapterBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const sec = Number(btn.dataset.seek || 0);
        chapterBtns.forEach((b) => b.classList.toggle("is-active", b === btn));
        video.currentTime = sec;
        video.play().catch(() => {});
      });
    });

    video.addEventListener("play", () => {
      videoStatus.textContent = "playing";
    });
    video.addEventListener("pause", () => {
      videoStatus.textContent = video.ended ? "done" : "paused";
    });
    video.addEventListener("timeupdate", () => {
      const t = video.currentTime;
      let activeIdx = 0;
      chapterBtns.forEach((btn, idx) => {
        if (t >= Number(btn.dataset.seek || 0)) activeIdx = idx;
      });
      chapterBtns.forEach((btn, idx) =>
        btn.classList.toggle("is-active", idx === activeIdx)
      );
    });
  }

  // 4. Scripted inline scrollback preview
  const tuiLog = document.getElementById("tui-log");
  const tuiVerb = document.getElementById("tui-verb");
  const tuiTimer = document.getElementById("tui-timer");
  const tuiDot = document.getElementById("tui-dot");
  const tuiForm = document.getElementById("tui-form");
  const tuiInput = document.getElementById("tui-input");
  const tuiQueue = document.getElementById("tui-queue");
  const tuiTrigger = document.getElementById("tui-trigger");
  const tuiReset = document.getElementById("tui-reset");

  const verbs = [
    "Thinking.",
    "Wiring.",
    "Polishing.",
    "Distilling.",
    "Orbiting.",
    "Crystallizing.",
    "Marinating.",
  ];
  let busy = false;
  const queued = [];
  let timerId = null;

  function appendLine(text, cls) {
    const div = document.createElement("div");
    div.className = `tui-line ${cls}`;
    div.textContent = text;
    tuiLog.appendChild(div);
    tuiLog.scrollTop = tuiLog.scrollHeight;
  }

  function updateQueue() {
    if (queued.length > 0) {
      tuiQueue.hidden = false;
      tuiQueue.textContent = `queued: ${queued.length}`;
    } else {
      tuiQueue.hidden = true;
    }
  }

  function runTurn(promptText) {
    busy = true;
    tuiDot.classList.add("is-busy");
    appendLine(`> ${promptText}`, "is-prompt");

    const start = performance.now();
    let vIdx = Math.floor(Math.random() * verbs.length);
    tuiVerb.textContent = verbs[vIdx];
    tuiTimer.textContent = "(0.0s)";

    clearInterval(timerId);
    timerId = setInterval(() => {
      const elapsed = ((performance.now() - start) / 1000).toFixed(1);
      if (Math.random() < 0.25) {
        vIdx = (vIdx + 1) % verbs.length;
        tuiVerb.textContent = verbs[vIdx];
      }
      tuiTimer.textContent = `(${elapsed}s)`;
    }, 220);

    setTimeout(() => appendLine("@ Read(src/main.blood) — scanned", "is-tool"), 520);
    setTimeout(() => appendLine("@ Bash(blood check) — 0 errors", "is-tool"), 1100);
    setTimeout(() => {
      clearInterval(timerId);
      appendLine("done. composer never vanished, unchanged rows emitted 0 bytes.", "is-reply");
      busy = false;
      tuiDot.classList.remove("is-busy");
      if (queued.length > 0) {
        const next = queued.shift();
        updateQueue();
        runTurn(next);
      } else {
        tuiVerb.textContent = "idle.";
        tuiTimer.textContent = "";
      }
    }, 1800);
  }

  tuiForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const val = tuiInput.value.trim();
    if (!val) return;
    tuiInput.value = "";
    if (busy) {
      queued.push(val);
      updateQueue();
    } else {
      runTurn(val);
    }
  });

  tuiTrigger.addEventListener("click", () => {
    const sample = "check why startup is 22.5 ms and keep it that way";
    if (busy) {
      queued.push(sample);
      updateQueue();
    } else {
      runTurn(sample);
    }
  });

  tuiReset.addEventListener("click", () => {
    clearInterval(timerId);
    busy = false;
    queued.length = 0;
    updateQueue();
    tuiDot.classList.remove("is-busy");
    tuiVerb.textContent = "idle.";
    tuiTimer.textContent = "";
    tuiLog.querySelectorAll(".tui-line").forEach((el) => el.remove());
  });

  // 5. Features tabs
  const capTabs = document.querySelectorAll("[data-cap-tab]");
  const capPanels = document.querySelectorAll("[data-cap-panel]");

  capTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const target = tab.dataset.capTab;
      capTabs.forEach((t) => {
        const active = t === tab;
        t.classList.toggle("is-active", active);
        t.setAttribute("aria-selected", String(active));
      });
      capPanels.forEach((p) => {
        const active = p.dataset.capPanel === target;
        p.classList.toggle("is-active", active);
        p.hidden = !active;
      });
    });
  });

  // 6. Effects switcher
  const effSnippets = {
    main: {
      file: "illustrative wiring · main",
      note: "terminal + libcurl (simplified)",
      html: `<span class="tk-c">// simplified sketch of root service wiring</span>
<span class="tk-k">fn</span> run_session(cfg: <span class="tk-t">Config</span>) {
  <span class="tk-k">provide</span> <span class="tk-t">Llm</span>   = curl_llm(cfg)
  <span class="tk-k">provide</span> <span class="tk-t">Ui</span>    = inline_tui(controller)
  <span class="tk-k">provide</span> <span class="tk-t">Store</span> = jsonl_store(cfg.state_dir)
  <span class="tk-k">provide</span> <span class="tk-t">Tools</span> = local_tools(cfg.workspace)

  agent.run_loop(cfg)
}`,
    },
    test: {
      file: "illustrative wiring · test",
      note: "in-memory fakes, no network (simplified)",
      html: `<span class="tk-c">// simplified sketch of test service wiring</span>
<span class="tk-k">fn</span> test_tool_roundtrip() {
  <span class="tk-k">provide</span> <span class="tk-t">Llm</span>   = fake_llm([<span class="tk-s">"read_file"</span>, <span class="tk-s">"done"</span>])
  <span class="tk-k">provide</span> <span class="tk-t">Ui</span>    = recording_ui()
  <span class="tk-k">provide</span> <span class="tk-t">Store</span> = memory_store()
  <span class="tk-k">provide</span> <span class="tk-t">Tools</span> = stub_tools()

  agent.run_turn(<span class="tk-s">"inspect package.blood"</span>)
  assert_eq(recorded_events().len(), 3)
}`,
    },
  };

  const effTabs = document.querySelectorAll("[data-eff-tab]");
  const effFile = document.getElementById("eff-file");
  const effNote = document.getElementById("eff-note");
  const effCode = document.getElementById("eff-code");

  function setEffect(key) {
    const s = effSnippets[key];
    if (!s) return;
    effFile.textContent = s.file;
    effNote.textContent = s.note;
    effCode.innerHTML = s.html;
  }

  setEffect("main");

  effTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const key = tab.dataset.effTab;
      effTabs.forEach((t) => {
        const active = t === tab;
        t.classList.toggle("is-active", active);
        t.setAttribute("aria-selected", String(active));
      });
      positionInk(effInk, tab);
      setEffect(key);
    });
  });

  // 7. Commands filter
  const cmdFilter = document.getElementById("cmd-filter");
  const cmdRows = document.querySelectorAll("#cmd-table tbody tr");
  const cmdEmpty = document.getElementById("cmd-empty");

  cmdFilter.addEventListener("input", () => {
    const q = cmdFilter.value.trim().toLowerCase();
    let visible = 0;
    cmdRows.forEach((row) => {
      const match = row.textContent.toLowerCase().includes(q);
      row.hidden = !match;
      if (match) visible += 1;
    });
    cmdEmpty.hidden = visible > 0;
  });

  syncAllInks();
  document.fonts.ready.then(syncAllInks);
})();
