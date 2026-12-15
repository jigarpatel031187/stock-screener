"""
Tab 4 Fragment Generator: Sector Rotation, Interactive JdK RRG & Astro-Quant Terminal.
Produces fully scoped CSS, HTML, and JS embedded inside #view-sector so it merges
cleanly into AntiGravity Dual Track Radar without colliding with Track A/B/Ledger.
"""

import json


def render_tab4_fragments(sector_rotation_data, trade_plan=None, confirm_945=None):
    """Returns (sr_css, sr_html, sr_js) ready for embedding into generate_dashboard.py."""
    payload_json = json.dumps(sector_rotation_data or {}, ensure_ascii=False).replace("</", "<\\/")
    trade_plan_json = json.dumps(trade_plan or {}, ensure_ascii=False).replace("</", "<\\/")
    confirm_945_json = json.dumps(confirm_945 or {}, ensure_ascii=False).replace("</", "<\\/")

    sr_css = """
    /* =====================================================================
       TAB 4: SCOPED SECTOR ROTATION, JdK RRG & ASTRO-QUANT STYLES
       ===================================================================== */
    #view-sector {
      background: #070a0f;
      border: 1px solid #1d2738;
      border-radius: 14px;
      overflow: hidden;
      color: #e8eef5;
      font-size: 12.5px;
      box-shadow: 0 12px 35px rgba(0, 0, 0, 0.45);
    }
    #view-sector * { box-sizing: border-box; }
    #view-sector .sr-mono { font-family: 'JetBrains Mono', monospace; font-variant-numeric: tabular-nums; }
    #view-sector .sr-num { text-align: right !important; font-family: 'JetBrains Mono', monospace; font-variant-numeric: tabular-nums; }
    #view-sector .sr-pos { color: #00e676; }
    #view-sector .sr-neg { color: #ff3b5c; }
    #view-sector .sr-warn { color: #ffb300; }
    #view-sector .sr-info { color: #00d4ff; }
    #view-sector .sr-vio { color: #c084fc; }
    #view-sector .sr-muted { color: #8c99ad; }
    #view-sector .sr-bold { font-weight: 700; }

    /* Top Market Tape */
    #view-sector .sr-tape {
      background: #05070a;
      border-bottom: 1px solid #1d2738;
      padding: 8px 14px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      overflow-x: auto;
      white-space: nowrap;
      scrollbar-width: thin;
      scrollbar-color: #243044 #05070a;
    }
    #view-sector .sr-tape::-webkit-scrollbar { height: 4px; }
    #view-sector .sr-tape::-webkit-scrollbar-track { background: #05070a; }
    #view-sector .sr-tape::-webkit-scrollbar-thumb { background: #243044; border-radius: 3px; }
    #view-sector .sr-tape-group { display: flex; align-items: center; gap: 11px; }
    #view-sector .sr-tape-item { display: inline-flex; align-items: baseline; gap: 5px; font-family: 'JetBrains Mono', monospace; font-size: 11px; }
    #view-sector .sr-tape-lbl { color: #8c99ad; font-size: 10px; font-weight: 600; }
    #view-sector .sr-tape-val { color: #e8eef5; font-weight: 700; }
    #view-sector .sr-tape-div { width: 1px; height: 12px; background: #1d2738; }
    #view-sector .sr-live-badge {
      display: inline-flex; align-items: center; gap: 6px;
      padding: 2px 8px; border-radius: 4px;
      background: rgba(0, 230, 118, 0.1); border: 1px solid rgba(0, 230, 118, 0.35);
      color: #00e676; font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700;
    }
    #view-sector .sr-pulse-dot { width: 6px; height: 6px; border-radius: 50%; background: #00e676; box-shadow: 0 0 6px #00e676; }

    /* Sub-Navigation Ribbon */
    #view-sector .sr-cmd-bar {
      background: #0d121a;
      border-bottom: 1px solid #1d2738;
      padding: 8px 14px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }
    #view-sector .sr-brand {
      font-family: 'JetBrains Mono', monospace; font-weight: 700; font-size: 12.5px; color: #00d4ff;
      display: flex; align-items: center; gap: 8px;
    }
    #view-sector .sr-ver-pill {
      font-size: 10px; padding: 1px 6px; border-radius: 3px;
      background: rgba(0, 212, 255, 0.12); border: 1px solid rgba(0, 212, 255, 0.35); color: #00d4ff;
    }
    #view-sector .sr-nav-tabs { display: flex; align-items: center; gap: 4px; flex-wrap: wrap; }
    #view-sector .sr-nav-tab {
      background: transparent; border: 1px solid transparent; color: #8c99ad;
      padding: 5px 9px; border-radius: 5px; cursor: pointer; font-size: 11.5px; font-weight: 500;
      display: inline-flex; align-items: center; gap: 5px; transition: all 0.15s; font-family: inherit;
    }
    #view-sector .sr-nav-tab:hover { background: #131a26; color: #e8eef5; border-color: #1d2738; }
    #view-sector .sr-nav-tab.active {
      background: rgba(0, 212, 255, 0.12); border-color: rgba(0, 212, 255, 0.45);
      color: #00d4ff; font-weight: 600;
    }
    #view-sector .sr-fkey {
      font-family: 'JetBrains Mono', monospace; font-size: 9.5px; padding: 1px 4px; border-radius: 3px;
      background: #070a0f; border: 1px solid #1d2738; color: #5c6a7e;
    }
    #view-sector .sr-nav-tab.active .sr-fkey { color: #00d4ff; border-color: rgba(0, 212, 255, 0.4); }

    #view-sector .sr-action-cluster { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
    #view-sector .sr-btn {
      background: #131a26; border: 1px solid #1d2738; color: #e8eef5;
      padding: 5px 10px; border-radius: 5px; font-size: 11.5px; font-weight: 500; cursor: pointer;
      display: inline-flex; align-items: center; gap: 5px; transition: all 0.15s; font-family: inherit;
    }
    #view-sector .sr-btn:hover { border-color: #33435c; background: #1a2434; }
    #view-sector .sr-btn.active { background: rgba(0, 212, 255, 0.14); border-color: #00d4ff; color: #00d4ff; font-weight: 600; }
    #view-sector .sr-btn.cyan { background: #00d4ff; border-color: #00d4ff; color: #05090e; font-weight: 700; }
    #view-sector .sr-btn.cyan:hover { filter: brightness(1.08); }
    #view-sector .sr-btn.violet { background: rgba(168, 85, 247, 0.18); border-color: #a855f7; color: #e9d5ff; font-weight: 600; }
    #view-sector .sr-btn.amber { background: rgba(255, 179, 0, 0.14); border-color: #ffb300; color: #ffb300; font-weight: 600; }

    #view-sector .sr-input, #view-sector .sr-select {
      background: #090d14; border: 1px solid #1d2738; color: #e8eef5;
      padding: 5px 8px; border-radius: 5px; font-size: 11.5px; outline: none; font-family: inherit;
    }
    #view-sector .sr-input:focus, #view-sector .sr-select:focus { border-color: #00d4ff; }

    #view-sector .sr-workspace { padding: 12px 14px; }
    #view-sector .sr-tab-view { display: none; }
    #view-sector .sr-tab-view.active { display: block; }

    #view-sector .sr-panel {
      background: #0d121a; border: 1px solid #1d2738;
      border-radius: 6px; overflow: hidden; margin-bottom: 12px;
    }
    #view-sector .sr-panel-hdr {
      background: #131a26; border-bottom: 1px solid #1d2738;
      padding: 8px 12px; display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap;
    }
    #view-sector .sr-panel-title {
      font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; letter-spacing: 0.4px;
      text-transform: uppercase; color: #e8eef5; display: flex; align-items: center; gap: 7px;
    }
    #view-sector .sr-panel-body { padding: 12px; }

    #view-sector .sr-pill {
      display: inline-flex; align-items: center; gap: 4px; padding: 2px 6px; border-radius: 4px;
      font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; white-space: nowrap;
      border: 1px solid transparent;
    }
    #view-sector .pill-emerald { background: rgba(0, 230, 118, 0.12); color: #00e676; border-color: rgba(0, 230, 118, 0.35); }
    #view-sector .pill-cyan { background: rgba(0, 212, 255, 0.12); color: #00d4ff; border-color: rgba(0, 212, 255, 0.35); }
    #view-sector .pill-blue { background: rgba(59, 130, 246, 0.14); color: #60a5fa; border-color: rgba(59, 130, 246, 0.35); }
    #view-sector .pill-amber { background: rgba(255, 179, 0, 0.12); color: #ffb300; border-color: rgba(255, 179, 0, 0.35); }
    #view-sector .pill-crimson { background: rgba(255, 59, 92, 0.12); color: #ff3b5c; border-color: rgba(255, 59, 92, 0.35); }
    #view-sector .pill-violet { background: rgba(168, 85, 247, 0.15); color: #d8b4fe; border-color: rgba(168, 85, 247, 0.38); }
    #view-sector .pill-p3 {
      background: rgba(232, 121, 249, 0.16); color: #f5d0fe; border-color: rgba(232, 121, 249, 0.78);
      box-shadow: 0 0 8px rgba(232, 121, 249, 0.28);
    }
    #view-sector .pill-p2 {
      background: rgba(168, 85, 247, 0.16); color: #e9d5ff; border-color: rgba(168, 85, 247, 0.62);
    }
    #view-sector .pill-p1 {
      background: rgba(56, 189, 248, 0.12); color: #bae6fd; border-color: rgba(56, 189, 248, 0.52);
    }
    #view-sector .pill-neutral { background: #121822; color: #8c99ad; border-color: #1d2738; }

    #view-sector .sr-sm-radar-bar {
      background: linear-gradient(90deg, rgba(232, 121, 249, 0.11), rgba(168, 85, 247, 0.08), rgba(56, 189, 248, 0.06), rgba(13, 18, 26, 0.96));
      border: 1px solid rgba(232, 121, 249, 0.52); border-radius: 6px;
      padding: 9px 12px; margin-bottom: 12px; display: flex; flex-direction: column; gap: 7px;
      box-shadow: 0 0 14px rgba(232, 121, 249, 0.10);
    }

    #view-sector .sr-gann-pill {
      display: inline-flex; align-items: center; gap: 4px; padding: 2px 6px; border-radius: 4px;
      background: rgba(255, 179, 0, 0.08); border: 1px dashed rgba(255, 179, 0, 0.5);
      color: #ffb300; font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 600;
    }

    #view-sector .sr-kpi-strip { display: grid; grid-template-columns: repeat(auto-fit, minmax(195px, 1fr)); gap: 10px; margin-bottom: 12px; }
    #view-sector .sr-kpi-card {
      background: #0d121a; border: 1px solid #1d2738; border-radius: 6px;
      padding: 10px 12px; display: flex; flex-direction: column; gap: 3px;
    }
    #view-sector .sr-kpi-lbl { font-family: 'JetBrains Mono', monospace; font-size: 10px; color: #8c99ad; text-transform: uppercase; }
    #view-sector .sr-kpi-val { font-family: 'JetBrains Mono', monospace; font-size: 15px; font-weight: 700; }
    #view-sector .sr-kpi-sub { font-family: 'JetBrains Mono', monospace; font-size: 10.5px; color: #8c99ad; }

    #view-sector .sr-grid-rrg { display: grid; grid-template-columns: 1.48fr 1fr; gap: 12px; align-items: start; }
    #view-sector .sr-grid-main { display: grid; grid-template-columns: 1.35fr 1fr; gap: 12px; align-items: start; }
    #view-sector .sr-grid-equal { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; align-items: start; }
    @media (max-width: 1180px) {
      #view-sector .sr-grid-rrg,
      #view-sector .sr-grid-main,
      #view-sector .sr-grid-equal { grid-template-columns: 1fr; }
    }

    #view-sector .sr-cap-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(195px, 1fr)); gap: 8px; }
    #view-sector .sr-cap-card {
      background: #070a0f; border: 1px solid #1d2738; border-radius: 5px;
      padding: 8px 10px; cursor: pointer; transition: border-color 0.15s, transform 0.12s;
    }
    #view-sector .sr-cap-card:hover { border-color: #00d4ff; transform: translateY(-1px); }
    #view-sector .sr-cap-card.sr-cap-p3 {
      border-color: rgba(232, 121, 249, 0.78); background: rgba(232, 121, 249, 0.08);
      box-shadow: 0 0 12px rgba(232, 121, 249, 0.18), inset 3px 0 0 #e879f9;
    }
    #view-sector .sr-cap-card.sr-cap-p2 {
      border-color: rgba(168, 85, 247, 0.62); background: rgba(168, 85, 247, 0.07);
      box-shadow: inset 3px 0 0 #a855f7;
    }
    #view-sector .sr-cap-card.sr-cap-p1 {
      border-color: rgba(56, 189, 248, 0.50); background: rgba(56, 189, 248, 0.05);
      box-shadow: inset 3px 0 0 #38bdf8;
    }

    #view-sector .sr-breadcrumb {
      background: linear-gradient(90deg, rgba(0, 212, 255, 0.14), rgba(168, 85, 247, 0.1));
      border: 1px solid rgba(0, 212, 255, 0.48);
      border-radius: 6px; padding: 8px 12px; margin-bottom: 12px;
      display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap;
    }

    #view-sector .sr-canvas-wrap {
      background: #05080c; position: relative; display: flex; justify-content: center; align-items: center; overflow: hidden;
    }
    #view-sector canvas { display: block; width: 100%; height: auto; cursor: grab; }
    #view-sector canvas:active { cursor: grabbing; }

    #view-sector .sr-zoom-hud {
      position: absolute; bottom: 10px; left: 10px; display: flex; align-items: center; gap: 5px;
      background: rgba(13, 18, 26, 0.9); border: 1px solid #1d2738;
      padding: 4px 8px; border-radius: 5px; font-family: 'JetBrains Mono', monospace; font-size: 10px;
    }

    #view-sector .sr-dock-list {
      max-height: 545px; overflow-y: auto; padding: 8px; display: flex; flex-direction: column; gap: 6px;
    }
    #view-sector .sr-dock-hdr {
      font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; color: #00d4ff;
      padding: 4px 4px 3px 4px; border-bottom: 1px solid #1d2738; text-transform: uppercase;
      display: flex; justify-content: space-between;
    }
    #view-sector .sr-dock-card {
      background: #070a0f; border: 1px solid #1d2738; border-radius: 5px;
      padding: 7px 9px; cursor: pointer; transition: all 0.14s;
    }
    #view-sector .sr-dock-card:hover { border-color: #00d4ff; background: #131a26; }
    #view-sector .sr-dock-card.highlighted { border-color: #00d4ff; background: rgba(0, 212, 255, 0.1); box-shadow: inset 3px 0 0 #00d4ff; }
    #view-sector .sr-dock-card.sr-dock-p3 { border-color: rgba(232, 121, 249, 0.72); background: rgba(232, 121, 249, 0.07); box-shadow: inset 3px 0 0 #e879f9; }
    #view-sector .sr-dock-card.sr-dock-p2 { border-color: rgba(168, 85, 247, 0.58); background: rgba(168, 85, 247, 0.06); box-shadow: inset 3px 0 0 #a855f7; }
    #view-sector .sr-dock-card.sr-dock-p1 { border-color: rgba(56, 189, 248, 0.48); background: rgba(56, 189, 248, 0.045); box-shadow: inset 3px 0 0 #38bdf8; }

    #view-sector .sr-flow-track { height: 5px; background: #162030; border-radius: 3px; overflow: hidden; margin-top: 4px; }
    #view-sector .sr-flow-pos { height: 100%; background: #00e676; }
    #view-sector .sr-flow-neg { height: 100%; background: #ff3b5c; }

    #view-sector .sr-table-wrap { width: 100%; overflow-x: auto; }
    #view-sector table.sr-table { width: 100%; border-collapse: collapse; font-size: 11.5px; }
    #view-sector table.sr-table th {
      text-align: left; padding: 8px 9px; background: #090d14;
      border-bottom: 1px solid #33435c; color: #8c99ad;
      font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; text-transform: uppercase;
      white-space: nowrap; cursor: pointer; user-select: none;
    }
    #view-sector table.sr-table th:hover { color: #00d4ff; }
    #view-sector table.sr-table td {
      padding: 7px 9px; border-bottom: 1px solid #141c28; white-space: nowrap; vertical-align: middle;
    }
    #view-sector table.sr-table tr:hover td { background: rgba(0, 212, 255, 0.045); }
    #view-sector table.sr-table tr.sr-row-p3 td { background: rgba(232, 121, 249, 0.075); }
    #view-sector table.sr-table tr.sr-row-p3 td:first-child { border-left: 3px solid #e879f9; }
    #view-sector table.sr-table tr.sr-row-p2 td { background: rgba(168, 85, 247, 0.055); }
    #view-sector table.sr-table tr.sr-row-p2 td:first-child { border-left: 3px solid #a855f7; }
    #view-sector table.sr-table tr.sr-row-p1 td { background: rgba(56, 189, 248, 0.04); }
    #view-sector table.sr-table tr.sr-row-p1 td:first-child { border-left: 3px solid #38bdf8; }
    #view-sector .sr-row-click { cursor: pointer; }
    #view-sector .sr-ticker-btn { font-family: 'JetBrains Mono', monospace; font-weight: 700; color: #e8eef5; cursor: pointer; }
    #view-sector .sr-ticker-btn:hover { color: #00d4ff; text-decoration: underline; }

    #view-sector .sr-meth-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 10px; }
    #view-sector .sr-insp-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
    @media (max-width: 720px) { #view-sector .sr-insp-grid { grid-template-columns: 1fr; } }
    #view-sector .sr-meth-card {
      background: #070a0f; border: 1px solid #1d2738; border-radius: 5px;
      padding: 10px 12px; font-size: 11.5px; line-height: 1.52;
    }
    #view-sector .sr-meth-card h4 { font-family: 'JetBrains Mono', monospace; font-size: 10.5px; color: #00d4ff; margin-bottom: 5px; text-transform: uppercase; }
    #view-sector .sr-formula-box {
      background: #06090e; border: 1px solid #1c2636; border-radius: 4px;
      padding: 5px 8px; margin: 4px 0; font-family: 'JetBrains Mono', monospace; font-size: 10.5px; color: #e2e8f0;
    }

    #view-sector .sr-editable { border-bottom: 1px dashed #475569; padding: 1px 4px; cursor: text; }
    #view-sector .sr-editable:hover { background: #182232; border-bottom-color: #00d4ff; }
    #view-sector .sr-editable:focus { outline: 1px solid #00d4ff; background: #070a0f; }

    #view-sector .sr-eph-strip { display: grid; grid-template-columns: repeat(auto-fit, minmax(145px, 1fr)); gap: 7px; }
    #view-sector .sr-eph-box {
      background: #070a0f; border: 1px solid #1d2738; border-radius: 5px;
      padding: 7px 9px; font-family: 'JetBrains Mono', monospace; font-size: 10.5px;
    }
    #view-sector .sr-syn-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 8px; }
    #view-sector .sr-syn-card { background: #070a0f; border: 1px solid #1d2738; border-radius: 5px; padding: 9px 11px; font-size: 11.5px; line-height: 1.45; }
    #view-sector .sr-tg-box {
      background: #06090d; border: 1px solid #1d2738; border-radius: 5px; padding: 12px;
      font-family: 'JetBrains Mono', monospace; font-size: 11.5px; line-height: 1.55; white-space: pre-wrap;
      max-height: 410px; overflow-y: auto; color: #d1d9e0;
    }

    #view-sector .sr-switch { position: relative; display: inline-block; width: 34px; height: 18px; }
    #view-sector .sr-switch input { opacity: 0; width: 0; height: 0; }
    #view-sector .sr-slider { position: absolute; cursor: pointer; inset: 0; background: #263244; border-radius: 18px; transition: 0.2s; }
    #view-sector .sr-slider:before { position: absolute; content: ""; height: 12px; width: 12px; left: 3px; bottom: 3px; background: #fff; border-radius: 50%; transition: 0.2s; }
    #view-sector input:checked + .sr-slider { background: #a855f7; }
    #view-sector input:checked + .sr-slider:before { transform: translateX(16px); }

    #view-sector .sr-modal-bg {
      display: none; position: fixed; inset: 0; background: rgba(4, 7, 11, 0.84);
      backdrop-filter: blur(4px); z-index: 4000; justify-content: center; align-items: center; padding: 16px;
    }
    #view-sector .sr-modal-box {
      background: #0d121a; border: 1px solid #00d4ff; border-radius: 8px;
      width: 960px; max-width: 100%; max-height: 92vh; display: flex; flex-direction: column; overflow: hidden;
      box-shadow: 0 24px 60px rgba(0, 0, 0, 0.88);
    }
    #view-sector .sr-modal-body { padding: 14px; overflow-y: auto; }

    #view-sector .sr-hud-tip {
      position: fixed; background: rgba(9, 13, 20, 0.97); border: 1px solid #00d4ff;
      border-radius: 6px; padding: 9px 12px; font-family: 'JetBrains Mono', monospace; font-size: 11px;
      pointer-events: none; z-index: 5000; display: none; min-width: 260px;
      box-shadow: 0 10px 28px rgba(0, 0, 0, 0.88); color: #e8eef5;
    }

    #view-sector .sr-toast {
      position: fixed; bottom: 24px; right: 16px; background: #131a26;
      border: 1px solid #00d4ff; color: #e8eef5; font-family: 'JetBrains Mono', monospace;
      font-size: 11.5px; padding: 8px 14px; border-radius: 6px; z-index: 6000;
      opacity: 0; transform: translateY(10px); pointer-events: none; transition: all 0.2s;
    }
    #view-sector .sr-toast.show { opacity: 1; transform: translateY(0); }

    #view-sector .sr-footer-bar {
      background: #05070a; border-top: 1px solid #1d2738; padding: 6px 14px;
      display: flex; justify-content: space-between; align-items: center; font-family: 'JetBrains Mono', monospace;
      font-size: 10px; color: #8c99ad; overflow-x: auto; white-space: nowrap; gap: 12px;
    }
    """

    sr_html = """
    <div id="view-sector" style="display: none;">
      <!-- Top Institutional Market Tape -->
      <div class="sr-tape">
        <div class="sr-tape-group">
          <div class="sr-tape-item"><span class="sr-tape-lbl">NIFTY 50</span><span class="sr-tape-val" id="sr-tape-nifty">--</span><span id="sr-tape-nifty-chg">--</span></div>
          <div class="sr-tape-div"></div>
          <div class="sr-tape-item"><span class="sr-tape-lbl">SENSEX</span><span class="sr-tape-val" id="sr-tape-sensex">--</span><span id="sr-tape-sensex-chg">--</span></div>
          <div class="sr-tape-div"></div>
          <div class="sr-tape-item"><span class="sr-tape-lbl">NIFTY BANK</span><span class="sr-tape-val" id="sr-tape-bank">--</span><span id="sr-tape-bank-chg">--</span></div>
          <div class="sr-tape-div"></div>
          <div class="sr-tape-item"><span class="sr-tape-lbl">INDIA VIX</span><span class="sr-tape-val" id="sr-tape-vix">--</span><span id="sr-tape-vix-chg">--</span></div>
          <div class="sr-tape-div"></div>
          <div class="sr-tape-item"><span class="sr-tape-lbl">USD/INR</span><span class="sr-tape-val" id="sr-tape-usdinr">--</span><span id="sr-tape-usdinr-chg">--</span></div>
          <div class="sr-tape-div"></div>
          <div class="sr-tape-item"><span class="sr-tape-lbl">UNIVERSE BREADTH</span><span class="sr-pos" id="sr-tape-adv">-- Adv</span><span class="sr-muted">/</span><span class="sr-neg" id="sr-tape-dec">-- Dec</span></div>
        </div>
        <div class="sr-tape-group">
          <div class="sr-tape-item"><span class="sr-tape-lbl">FII CASH</span><span class="sr-bold" id="sr-hdr-fii">Live / EOD</span></div>
          <div class="sr-tape-div"></div>
          <div class="sr-tape-item"><span class="sr-tape-lbl">DII CASH</span><span class="sr-bold" id="sr-hdr-dii">Live / EOD</span></div>
          <div class="sr-tape-div"></div>
          <div class="sr-live-badge"><span class="sr-pulse-dot"></span><span id="sr-hdr-date">Live EOD</span></div>
        </div>
      </div>

      <!-- Command Ribbon & F1-F6 Sub-Tabs -->
      <div class="sr-cmd-bar">
        <div style="display:flex; align-items:center; gap:12px; flex-wrap:wrap;">
          <div class="sr-brand">◈ NSE SECTOR ROTATION, JdK RRG &amp; ASTRO-QUANT <span class="sr-ver-pill">v5.0 LIVE</span></div>
          <div class="sr-nav-tabs">
            <button class="sr-nav-tab active" data-srtab="f1" onclick="SR.app.switchTab('f1')"><span class="sr-fkey">F1</span> Overview</button>
            <button class="sr-nav-tab" data-srtab="f2" onclick="SR.app.switchTab('f2')"><span class="sr-fkey">F2</span> Interactive RRG &amp; Drill-Down</button>
            <button class="sr-nav-tab" data-srtab="f3" onclick="SR.app.switchTab('f3')"><span class="sr-fkey">F3</span> Alpha &amp; Breadth Heatmap</button>
            <button class="sr-nav-tab" data-srtab="f4" onclick="SR.app.switchTab('f4')"><span class="sr-fkey">F4</span> Fair Value Screener</button>
            <button class="sr-nav-tab" data-srtab="f5" onclick="SR.app.switchTab('f5')"><span class="sr-fkey">F5</span> 1-2M &amp; 8-12M Trade Plan</button>
            <button class="sr-nav-tab" data-srtab="f6" onclick="SR.app.switchTab('f6')"><span class="sr-fkey">F6</span> Astro-Quant &amp; Broadcast</button>
          </div>
        </div>

        <div class="sr-action-cluster">
          <input type="text" id="sr-quick-search" class="sr-input sr-mono" style="width:185px;" placeholder="Jump Ticker / Sector..." onkeydown="if(event.key==='Enter') SR.app.quickJump(this.value)">
          <button class="sr-btn amber" onclick="SR.methodologyModal.open()">📐 Buy/SL/Target Logic</button>
          <button class="sr-btn cyan" onclick="SR.csvModal.open()">⬆ EOD CSV</button>
        </div>
      </div>

      <!-- Main Tab 4 Workspace -->
      <div class="sr-workspace">

        <!-- [F1] COMMAND OVERVIEW -->
        <section id="sr-view-f1" class="sr-tab-view active">
          <div class="sr-kpi-strip">
            <div class="sr-kpi-card">
              <span class="sr-kpi-lbl">Market Breadth &amp; VIX</span>
              <span class="sr-kpi-val sr-pos" id="sr-f1-regime">LIVE BREADTH</span>
              <span class="sr-kpi-sub" id="sr-f1-regime-sub">--</span>
            </div>
            <div class="sr-kpi-card">
              <span class="sr-kpi-lbl">Cap-Tier Rotation Leader</span>
              <span class="sr-kpi-val sr-info" id="sr-f1-cap-leader">--</span>
              <span class="sr-kpi-sub" id="sr-f1-cap-sub">--</span>
            </div>
            <div class="sr-kpi-card">
              <span class="sr-kpi-lbl">Leading / Improving Sectors</span>
              <span class="sr-kpi-val sr-pos" id="sr-f1-quad-count">--</span>
              <span class="sr-kpi-sub" id="sr-f1-quad-sub">--</span>
            </div>
            <div class="sr-kpi-card">
              <span class="sr-kpi-lbl">Confirm 8–12M Core Upside</span>
              <span class="sr-kpi-val sr-pos" id="sr-f1-fv-kpi">--</span>
              <span class="sr-kpi-sub" id="sr-f1-fv-sub">Live Stage-2 + Yahoo Q-Check (ROE &ge;12%)</span>
            </div>
            <div class="sr-kpi-card">
              <span class="sr-kpi-lbl">Astro-Quant Seg-3 Routing</span>
              <span class="sr-kpi-val sr-vio" id="sr-f1-astro-val">AUTO-UPDATING...</span>
              <span class="sr-kpi-sub" id="sr-f1-astro-sub">Live Sidereal Lahiri Transit Gatekeeper</span>
            </div>
          </div>

          <div id="sr-f1-sm-bar" class="sr-sm-radar-bar" style="display:none;"></div>
          <div id="sr-f1-confirm-bar" class="sr-panel" style="display:none; border-color: rgba(255, 179, 0, 0.45); margin-bottom:12px;"></div>

          <div class="sr-panel">
            <div class="sr-panel-hdr">
              <span class="sr-panel-title">◆ MARKET-CAP &amp; BENCHMARK ROTATION (CLICK ANY CAP INDEX TO LAUNCH CONSTITUENT STOCK RRG)</span>
              <button class="sr-btn" onclick="SR.app.openCapInRRG()">Open Cap Indices in RRG [F2] →</button>
            </div>
            <div class="sr-panel-body">
              <div id="sr-f1-cap-grid" class="sr-cap-grid"></div>
            </div>
          </div>

          <div class="sr-grid-main">
            <div class="sr-panel">
              <div class="sr-panel-hdr">
                <span class="sr-panel-title">◎ CURATED JdK RRG OVERVIEW (CLICK ANY NODE TO DRILL INTO STOCK RRG)</span>
                <button class="sr-btn cyan" onclick="SR.app.switchTab('f2')">Full Interactive RRG [F2] →</button>
              </div>
              <div class="sr-canvas-wrap">
                <canvas id="sr-f1-rrg-canvas" width="660" height="400"></canvas>
              </div>
            </div>

            <div class="sr-panel">
              <div class="sr-panel-hdr">
                <span class="sr-panel-title" id="sr-f1-gems-title">🔥 LIVE COMMON IN BOTH — 1–2M SWING &amp; 8–12M CORE</span>
                <button class="sr-btn" onclick="SR.app.switchTab('f5')">Trade Plan &amp; Formulas [F5] →</button>
              </div>
              <div class="sr-table-wrap">
                <table class="sr-table">
                  <thead>
                    <tr>
                      <th>Ticker</th>
                      <th class="sr-num">Live CMP</th>
                      <th>Entry Zone</th>
                      <th class="sr-num">Hard SL</th>
                      <th class="sr-num">1-2M T1</th>
                      <th class="sr-num">12M FV</th>
                      <th>Seg-3</th>
                    </tr>
                  </thead>
                  <tbody id="sr-f1-gems-tbody"></tbody>
                </table>
              </div>
            </div>
          </div>
        </section>

        <!-- [F2] INTERACTIVE SECTOR & STOCK RRG -->
        <section id="sr-view-f2" class="sr-tab-view">
          <div class="sr-breadcrumb">
            <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;" class="sr-mono">
              <span class="sr-pill pill-cyan" id="sr-rrg-mode-badge">MACRO SECTOR &amp; CAP RRG</span>
              <span id="sr-rrg-crumb-trail" style="font-size:11.5px; font-weight:700;">All Sectors &amp; Cap Indices</span>
            </div>
            <div style="display:flex; align-items:center; gap:8px;" id="sr-rrg-crumb-actions">
              <span class="sr-muted sr-mono" style="font-size:10.5px;">Click any sector/index node or row to drill into live Constituent Stock RRG</span>
            </div>
          </div>

          <div class="sr-panel">
            <div class="sr-panel-hdr">
              <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap;" id="sr-rrg-macro-filters">
                <span class="sr-panel-title">UNIVERSE:</span>
                <select id="sr-rrg-universe-select" class="sr-select" onchange="SR.rrgEngine.setUniverse(this.value)">
                  <option value="curated_10">Curated Leaders &amp; Market Cap Indices</option>
                  <option value="all_23" selected>All NSE Sectors + Market Cap Indices</option>
                  <option value="sm_active">🏦 Smart Money Active (All 3 Phases)</option>
                  <option value="sm_p3">★ Phase 3: Markup Ready Only</option>
                  <option value="sm_p2">◈ Phase 2: Supply Absorption Only</option>
                  <option value="sm_p1">◎ Phase 1: Early Base Only</option>
                  <option value="cap_5">Market Cap Indices Only (5 Nodes)</option>
                  <option value="sectors_18">All NSE Sectors Only</option>
                  <option value="leading_only">Leading Quadrant Only</option>
                  <option value="improving_only">Improving Quadrant Only</option>
                </select>
                <button class="sr-btn active" id="sr-rrg-tf-daily" onclick="SR.rrgEngine.setTimeframe('daily')">Daily</button>
                <button class="sr-btn" id="sr-rrg-tf-weekly" onclick="SR.rrgEngine.setTimeframe('weekly')">Weekly</button>
              </div>

              <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                <div style="display:flex; align-items:center; gap:4px;">
                  <span class="sr-mono sr-muted" style="font-size:10px;">LABELS:</span>
                  <select id="sr-rrg-label-mode" class="sr-select" onchange="SR.rrgEngine.setLabelMode(this.value)">
                    <option value="all">All (De-Overlapped)</option>
                    <option value="top">Top Movers + Active</option>
                    <option value="hover">Hover / Active Only</option>
                  </select>
                </div>
                <div style="display:flex; align-items:center; gap:5px;" class="sr-mono">
                  <span class="sr-muted" style="font-size:10px;">TRAIL:</span>
                  <input type="range" id="sr-rrg-trail-slider" min="3" max="16" value="8" style="width:82px;" oninput="SR.rrgEngine.setTrail(this.value)">
                  <span id="sr-rrg-trail-val" class="sr-info sr-bold" style="font-size:11px;">8</span>
                </div>
                <button class="sr-btn" id="sr-rrg-play-btn" onclick="SR.rrgEngine.togglePlay()">▶ Play</button>
                <button class="sr-btn" onclick="SR.rrgEngine.resetZoom()">⌖ Reset Zoom</button>
              </div>
            </div>
          </div>

          <div class="sr-grid-rrg">
            <div class="sr-panel">
              <div class="sr-panel-hdr">
                <span class="sr-panel-title" id="sr-rrg-canvas-title">JdK RELATIVE ROTATION GRAPH — SCROLL TO ZOOM • DRAG TO PAN • CLICK NODE FOR STOCK RRG</span>
                <span class="sr-mono sr-muted" style="font-size:10px;">◆ Cap | ● Sector | <span style="color:#e879f9;">★ P3 Markup</span> · <span style="color:#c084fc;">◈ P2 Absorp</span> · <span style="color:#38bdf8;">◎ P1 Base</span></span>
              </div>
              <div class="sr-canvas-wrap">
                <canvas id="sr-main-rrg-canvas" width="840" height="550"></canvas>
                <div class="sr-zoom-hud">
                  <span class="sr-muted">ZOOM:</span>
                  <span id="sr-rrg-zoom-lbl" class="sr-info sr-bold">100%</span>
                  <button class="sr-btn" style="padding:1px 6px; font-size:10px;" onclick="SR.rrgEngine.zoomBy(1.2)">+</button>
                  <button class="sr-btn" style="padding:1px 6px; font-size:10px;" onclick="SR.rrgEngine.zoomBy(0.83)">−</button>
                  <button class="sr-btn" style="padding:1px 6px; font-size:10px;" onclick="SR.rrgEngine.resetZoom()">Reset</button>
                </div>
              </div>
            </div>

            <div class="sr-panel">
              <div class="sr-panel-hdr">
                <span class="sr-panel-title sr-info" id="sr-dock-title">SECTOR &amp; CAP ROTATION DIRECTORY</span>
                <span class="sr-mono sr-muted" id="sr-dock-subtitle" style="font-size:10px;">Hover to isolate • Click to drill</span>
              </div>
              <div id="sr-dock-context-bar" style="padding:7px 10px; background:#090d14; border-bottom:1px solid #1d2738; font-size:11px; display:none;"></div>
              <div id="sr-rrg-right-list" class="sr-dock-list"></div>
            </div>
          </div>
        </section>

        <!-- [F3] ALPHA & BREADTH HEATMAP -->
        <section id="sr-view-f3" class="sr-tab-view">
          <div class="sr-panel">
            <div class="sr-panel-hdr">
              <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                <span class="sr-panel-title">▤ LIVE ALPHA, BREADTH &amp; BREAKOUT DENSITY HEATMAP</span>
                <button class="sr-btn active" id="sr-hm-btn-abs" onclick="SR.heatmapEngine.setMetric('abs')">Absolute % Return</button>
                <button class="sr-btn" id="sr-hm-btn-alpha" onclick="SR.heatmapEngine.setMetric('alpha')">Alpha vs NIFTY 50</button>
                <select id="sr-hm-filter-type" class="sr-select" onchange="SR.heatmapEngine.render()">
                  <option value="all">All Sectors &amp; Cap Indices</option>
                  <option value="sm_active">🏦 Smart Money Active (Phase 1–3)</option>
                  <option value="sm_p3">★ Phase 3: Markup Ready Only</option>
                  <option value="cap">Market Cap &amp; Benchmark Indices</option>
                  <option value="sector">NSE Sectors Only</option>
                </select>
              </div>
              <span class="sr-mono sr-muted" style="font-size:10.5px;">Click column headers to sort • Click any row to launch Constituent Stock RRG</span>
            </div>
            <div class="sr-table-wrap" id="sr-heatmap-table-wrap"></div>
          </div>
        </section>

        <!-- [F4] INTRINSIC FAIR VALUE SCREENER -->
        <section id="sr-view-f4" class="sr-tab-view">
          <div class="sr-panel">
            <div class="sr-panel-hdr">
              <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                <span class="sr-panel-title">⚖ LIVE STAGE-2 FUNDAMENTAL &amp; FAIR VALUE SCREENER</span>
                <span class="sr-gann-pill">Gann Sq9 Shown Strictly as Non-Execution Reference</span>
              </div>
              <span id="sr-f4-count" class="sr-mono sr-info" style="font-size:11px;">Live Stocks</span>
            </div>
            <div class="sr-panel-body" style="border-bottom:1px solid #1d2738; display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
              <select id="sr-f4-sec-flt" class="sr-select" onchange="SR.screenerEngine.render()"></select>
              <select id="sr-f4-verdict-flt" class="sr-select" onchange="SR.screenerEngine.render()">
                <option value="ALL">All Fair Value Verdicts</option>
                <option value="UNDERVALUED">UNDERVALUED</option>
                <option value="FAIRLY VALUED">FAIRLY VALUED</option>
                <option value="OVERVALUED">OVERVALUED</option>
                <option value="UNVERIFIED">UNVERIFIED</option>
              </select>
              <select id="sr-f4-sort" class="sr-select" onchange="SR.screenerEngine.render()">
                <option value="mos">Sort: Fair Value Upside % (High-Low)</option>
                <option value="sm">Sort: Smart Money Score (High-Low)</option>
                <option value="roe">Sort: Live ROE % (High-Low)</option>
                <option value="pe">Sort: P/E Ratio (Low-High)</option>
                <option value="ticker">Sort: Ticker (A-Z)</option>
              </select>
              <input type="text" id="sr-f4-search" class="sr-input" style="flex:1; min-width:180px;" placeholder="Search ticker, sector, valuation model..." oninput="SR.screenerEngine.render()">
            </div>
            <div class="sr-table-wrap">
              <table class="sr-table">
                <thead>
                  <tr>
                    <th>Ticker / Sector</th>
                    <th>Valuation Model</th>
                    <th class="sr-num">Live CMP (₹)</th>
                    <th class="sr-num">Live P/E</th>
                    <th class="sr-num">D/E</th>
                    <th class="sr-num">SM Score</th>
                    <th class="sr-num">150-DMA SL</th>
                    <th class="sr-num">Live ROE %</th>
                    <th class="sr-num">Base Target</th>
                    <th class="sr-num">Upside %</th>
                    <th>Fair Value Verdict</th>
                    <th>Yahoo Gate</th>
                    <th>Gann Ref (Non-Exec)</th>
                  </tr>
                </thead>
                <tbody id="sr-f4-tbody"></tbody>
              </table>
            </div>
          </div>
        </section>

        <!-- [F5] 1-2M & 8-12M TRADE PLAN -->
        <section id="sr-view-f5" class="sr-tab-view">
          <div class="sr-panel" style="border-color: rgba(0, 212, 255, 0.42);">
            <div class="sr-panel-hdr" style="background: linear-gradient(90deg, rgba(0,212,255,0.12), #131a26);">
              <span class="sr-panel-title sr-info">📐 TRANSPARENT BUY, HARD SL &amp; TARGET FORMULA ENGINE (1–2M SWING vs. 8–12M CORE)</span>
              <div style="display:flex; gap:6px;">
                <button class="sr-btn active" id="sr-btn-toggle-formulas" onclick="SR.execEngine.toggleFormulaDrawer()">Hide Formula Cards</button>
                <button class="sr-btn amber" onclick="SR.methodologyModal.open()">Full Audit Modal</button>
              </div>
            </div>
            <div class="sr-panel-body" id="sr-f5-formula-drawer">
              <div class="sr-meth-grid">
                <div class="sr-meth-card">
                  <h4>⚡ Confirm 1–2M Logic (Sector P2/P3 + Stock P3 / Track A-B P2)</h4>
                  <div class="sr-formula-box">Gate: (Stock P3 OR Track A/B P2) + Sector P2/P3 (&le;2/Sec, Max 10 Swings) · Track A/B in P1 = 0.5R Watch</div>
                  <div class="sr-formula-box">Size &amp; Pyramid: 1.25R Common+Dual+Track | 40% Pivot / 45% +1R EMA / 15% Sec RS&gt;100</div>
                  <div class="sr-formula-box">Exit &amp; Runner: 40% T1 (+2R &rarr; 0% Heat) | 35% T2 (+3.5R) | 25% Uncapped 20-EMA Runner | 18D Time-Stop</div>
                  <div class="sr-muted" style="font-size:10.5px;">Never chases &gt;2.5&times;ATR above 20-DMA. EOD 1R SL (3:15 PM) sits 4%–8% below entry; Hard GTT breaker sits 0.5&times;ATR deeper.</div>
                </div>
                <div class="sr-meth-card">
                  <h4>🏛 Confirm 8–12M Logic (Live Yahoo Q-Check + 150-DMA)</h4>
                  <div class="sr-formula-box">Gate: Live Stage-2 P1–P3 w/ Yahoo ROE &ge;12%, Sector D/E Cap &amp; Val Sanity</div>
                  <div class="sr-formula-box">Scale &amp; Stop: 40% Pilot / 35% Confirm / 25% GTT Dip | Dual Stop: 150-DMA&minus;1&times;ATR / KPI Breach</div>
                  <div class="sr-formula-box">Common in Both: Intersection of Confirm 1–2M &amp; Confirm 8–12M (Max Conviction)</div>
                  <div class="sr-muted" style="font-size:10.5px;">Yahoo .info fundamentals fetched ONLY on Stage-2 candidates (~40–65 stocks) &amp; cached 7 days in CI.</div>
                </div>
                <div class="sr-meth-card" style="border-color:rgba(168,85,247,0.4);">
                  <h4 style="color:#c084fc;">🪐 Daily Delta (5 PM) &amp; Weekly Friday Dispatch</h4>
                  <div class="sr-formula-box">Mon–Thu 5 PM: Delta Change Summary + Rationale across all 5 Trade Plan Buckets</div>
                  <div class="sr-formula-box">Friday 5 PM: Weekly Delta + Full Existing Summary (Confirm 1–2M, 8–12M &amp; Common Dual)</div>
                  <div class="sr-muted" id="sr-f5-astro-note" style="font-size:10.5px;">Astro Seg 1–3 routes dynamically via live Sidereal Lahiri transits; Gann Sq9 remains reference-only (never inside SL math).</div>
                </div>
              </div>
            </div>
          </div>

          <div class="sr-panel">
            <div class="sr-panel-hdr">
              <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap;">
                <span class="sr-panel-title">EXECUTION AGENT:</span>
                <button class="sr-btn active" id="sr-bkt-confirm_swing" onclick="SR.execEngine.setBucket('confirm_swing')">⚡ Confirm 1–2M</button>
                <button class="sr-btn" id="sr-bkt-confirm_core" onclick="SR.execEngine.setBucket('confirm_core')">🏛 Confirm 8–12M</button>
                <button class="sr-btn" id="sr-bkt-common_dual" onclick="SR.execEngine.setBucket('common_dual')">🔥 Common in Both</button>
                <button class="sr-btn" id="sr-bkt-watchlist" onclick="SR.execEngine.setBucket('watchlist')">📋 Watchlist</button>
                <button class="sr-btn" id="sr-bkt-open_ledger" onclick="SR.execEngine.setBucket('open_ledger')">🛡️ Open Ledger &amp; Runners</button>
              </div>
              <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap;">
                <input type="text" id="sr-exec-stock-lookup" class="sr-input sr-mono" style="width:170px;" placeholder="Ticker ticket (e.g. DCBBANK)" onkeydown="if(event.key==='Enter') SR.execEngine.lookupTicker()">
                <button class="sr-btn cyan" onclick="SR.execEngine.lookupTicker()">Analyze Stock →</button>
              </div>
            </div>
            <div class="sr-panel-body" style="display:flex; flex-direction:column; gap:10px;">
              <div id="sr-exec-regime-strip" class="sr-kpi-strip" style="margin-bottom:0;"></div>
              <div style="display:flex; gap:18px; align-items:center; flex-wrap:wrap; padding-top:6px; border-top:1px solid #182130;">
                <div>
                  <div class="sr-kpi-lbl">Total Capital (₹)</div>
                  <input type="number" id="sr-exec-cap-input" class="sr-input sr-mono sr-bold" style="width:140px; margin-top:3px;" value="1000000" step="100000" oninput="SR.execEngine.updateCap(this.value)">
                </div>
                <div>
                  <div class="sr-kpi-lbl">1R Swing Risk (%)</div>
                  <input type="number" id="sr-exec-risk-input" class="sr-input sr-mono sr-bold" style="width:92px; margin-top:3px;" value="0.75" step="0.25" min="0.25" max="2.5" oninput="SR.execEngine.updateRisk(this.value)">
                </div>
                <div style="min-width:195px;">
                  <div class="sr-kpi-lbl">Phase 2 GTT Cash Reserve: <span id="sr-exec-gtt-lbl" class="sr-info">25%</span></div>
                  <input type="range" id="sr-exec-gtt-slider" min="0" max="70" value="25" style="width:100%; margin-top:6px;" oninput="SR.execEngine.updateGtt(this.value)">
                </div>
                <div>
                  <div class="sr-kpi-lbl">Active Deployment</div>
                  <div id="sr-exec-p1-val" class="sr-mono sr-pos sr-bold" style="font-size:14px; margin-top:3px;">₹7,50,000</div>
                </div>
                <div>
                  <div class="sr-kpi-lbl">GTT Reserve Cash</div>
                  <div id="sr-exec-p2-val" class="sr-mono sr-info sr-bold" style="font-size:14px; margin-top:3px;">₹2,50,000</div>
                </div>
                <div>
                  <div class="sr-kpi-lbl">1R Max Loss / Ticket</div>
                  <div id="sr-exec-sum-val" class="sr-mono sr-bold sr-warn" style="font-size:14px; margin-top:3px;">₹7,500</div>
                </div>
              </div>
            </div>
          </div>

          <div id="sr-exec-confirm945-panel" style="display:none; margin-bottom:12px;"></div>

          <div id="sr-exec-ledger-audit" style="display:none; margin-bottom:12px;"></div>

          <div class="sr-panel">
            <div class="sr-table-wrap">
              <table class="sr-table">
                <thead id="sr-exec-thead"></thead>
                <tbody id="sr-exec-tbody"></tbody>
              </table>
            </div>
          </div>
        </section>

        <!-- [F6] ASTRO-QUANT & TELEGRAM BROADCAST -->
        <section id="sr-view-f6" class="sr-tab-view">
          <div class="sr-grid-equal">
            <div>
              <div class="sr-panel">
                <div class="sr-panel-hdr">
                  <span class="sr-panel-title" id="sr-f6-seg1-title">🪐 SEGMENT 1: SIDEREAL LAHIRI EPHEMERIS (LIVE TRANSIT)</span>
                  <span class="sr-pill pill-violet">Auto-Updated Daily</span>
                </div>
                <div class="sr-panel-body">
                  <div class="sr-eph-strip" id="sr-f6-eph-strip"></div>
                  <div id="sr-f6-seg1-note" style="margin-top:9px; padding:8px 10px; background:rgba(168,85,247,0.08); border:1px solid rgba(168,85,247,0.3); border-radius:5px; font-size:11.5px; line-height:1.5;">
                    <strong class="sr-vio">Seg-1 Regime Gate:</strong> Computing live Sidereal Lahiri positions against BSE (01-Apr-1875) &amp; NIFTY (03-Nov-1995) natal axes.
                  </div>
                </div>
              </div>

              <div class="sr-panel">
                <div class="sr-panel-hdr">
                  <span class="sr-panel-title">🧬 SEGMENT 3: FAMILY ACCOUNT SYNASTRY GATEKEEPERS</span>
                  <span class="sr-pill pill-cyan" id="sr-f6-seg3-badge">Auto-Updating Live Transits</span>
                </div>
                <div class="sr-panel-body">
                  <div class="sr-syn-grid" id="sr-f6-syn-grid"></div>
                </div>
              </div>

              <div class="sr-panel">
                <div class="sr-panel-hdr">
                  <span class="sr-panel-title" id="sr-f6-seg2-title">🏛 SEGMENT 2: LIVE PORTFOLIO, DUAL-CONFIRM &amp; SECTOR PLANET GATE MATRIX</span>
                </div>
                <div class="sr-table-wrap" style="max-height:285px; overflow-y:auto;">
                  <table class="sr-table">
                    <thead>
                      <tr>
                        <th>Ticker / Bucket</th>
                        <th>Sector Ruler</th>
                        <th>Live Sector Planet &amp; Smart Money Gate</th>
                        <th>Seg-3 Account</th>
                      </tr>
                    </thead>
                    <tbody id="sr-f6-seg2-tbody"></tbody>
                  </table>
                </div>
              </div>
            </div>

            <div class="sr-panel">
              <div class="sr-panel-hdr">
                <span class="sr-panel-title">📱 TELEGRAM CHANNEL BROADCAST STUDIO</span>
                <label style="display:flex; align-items:center; gap:7px; cursor:pointer; font-size:11px;">
                  <span class="sr-muted">Public Mode (Masks Names + SEBI Disclaimer)</span>
                  <label class="sr-switch">
                    <input type="checkbox" id="sr-tg-public-mode" checked onchange="SR.tgModule.render()">
                    <span class="sr-slider"></span>
                  </label>
                </label>
              </div>
              <div class="sr-panel-body" style="display:flex; flex-direction:column; gap:10px;">
                <div style="display:flex; gap:6px; flex-wrap:wrap;">
                  <button class="sr-btn active" id="sr-tg-tpl-rrg" onclick="SR.tgModule.setTpl('rrg')">1. Sector &amp; Cap RRG</button>
                  <button class="sr-btn" id="sr-tg-tpl-heatmap" onclick="SR.tgModule.setTpl('heatmap')">2. Alpha &amp; Breadth Heatmap</button>
                  <button class="sr-btn" id="sr-tg-tpl-valuation" onclick="SR.tgModule.setTpl('valuation')">3. Fair Value Picks</button>
                  <button class="sr-btn" id="sr-tg-tpl-plan" onclick="SR.tgModule.setTpl('plan')">4. 1-12M Trade Plan</button>
                </div>

                <div id="sr-tg-preview-box" class="sr-tg-box"></div>

                <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
                  <input type="text" id="sr-tg-bot-token" class="sr-input sr-mono" placeholder="Bot Token (Optional: 123456:ABC...)">
                  <input type="text" id="sr-tg-channel-id" class="sr-input sr-mono" placeholder="Channel ID (Optional: -100...)">
                </div>

                <div style="display:flex; gap:8px; flex-wrap:wrap;">
                  <button class="sr-btn cyan" onclick="SR.tgModule.copyText()">📋 Copy Text</button>
                  <button class="sr-btn" onclick="SR.tgModule.copyHtml()">🌐 Copy HTML</button>
                  <button class="sr-btn violet" style="margin-left:auto;" onclick="SR.tgModule.autoPublish()">🚀 Auto-Publish</button>
                </div>
              </div>
            </div>
          </div>
        </section>
      </div>

      <div class="sr-footer-bar">
        <div><span class="sr-pos">●</span> JdK RELATIVE ROTATION &amp; SECTOR BREADTH ENGINE • LIVE COMPUTED FROM NSE INDICES &amp; 750-STOCK UNIVERSE</div>
        <div>CONTROLS: <span class="sr-info">CLICK NODE</span> FOR CONSTITUENT STOCK RRG • <span class="sr-info">WHEEL</span> ZOOM • <span class="sr-info">DRAG</span> PAN</div>
      </div>

      <!-- Tab 4 Scoped Modals & Overlays -->
      <div id="sr-inspector-modal" class="sr-modal-bg" onclick="if(event.target===this) SR.inspectorModal.close()">
        <div class="sr-modal-box">
          <div class="sr-panel-hdr" style="background:#101722;">
            <span class="sr-panel-title sr-info" id="sr-insp-hdr-title" style="font-size:13px;">EQUITY BUY / SL / TARGET DERIVATION &amp; LIVE TECHNICAL AUDIT</span>
            <button class="sr-btn" onclick="SR.inspectorModal.close()">✕ Close [ESC]</button>
          </div>
          <div id="sr-insp-modal-body" class="sr-modal-body"></div>
        </div>
      </div>

      <div id="sr-methodology-modal" class="sr-modal-bg" onclick="if(event.target===this) SR.methodologyModal.close()">
        <div class="sr-modal-box" style="width:860px;">
          <div class="sr-panel-hdr" style="background:#101722;">
            <span class="sr-panel-title sr-info">📐 COMPLETE BUY, STOP-LOSS &amp; TARGET FORMULA SPECIFICATION</span>
            <button class="sr-btn" onclick="SR.methodologyModal.close()">✕ Close [ESC]</button>
          </div>
          <div class="sr-modal-body">
            <div class="sr-meth-grid">
              <div class="sr-meth-card">
                <h4>1. 1–2 Month Swing Trade Formulas</h4>
                <div class="sr-formula-box">Entry Zone = [20-DMA / Retest, CMP + 0.5×ATR(14)]</div>
                <div class="sr-formula-box">Hard SL = Swing Low − 1.5×ATR(14) (5%–8% Max Risk)</div>
                <div class="sr-formula-box">T1 = Entry Mid + 2.0×Risk | T2 = Entry Mid + 3.5×Risk</div>
                <p>Anchored strictly to Stage 2 volatility structure. Entries are rejected if extended &gt;1.5×ATR(14) above the 20-DMA.</p>
              </div>
              <div class="sr-meth-card">
                <h4>2. 8–12 Month Core Investment Formulas</h4>
                <div class="sr-formula-box">Accumulation = [Intrinsic FV × 0.85, FV × 0.95] / 150-DMA</div>
                <div class="sr-formula-box">Dual Stop = 150-DMA − 1×ATR OR KPI Thesis Stop</div>
                <div class="sr-formula-box">Base = FY28E EPS × Justified P/E | Bull = +15% Rerating</div>
                <p>Uses sector-matched intrinsic valuation: <em>P/B-ROE Gordon Growth</em> (Banks), <em>EV/EBITDA + DCF</em> (Telecom/Auto/Power), and <em>Forward P/E + PEG</em> (IT/Exchanges/Precision/Defence/Pharma).</p>
              </div>
              <div class="sr-meth-card" style="border-color:rgba(168,85,247,0.45);">
                <h4 style="color:#c084fc;">3. Astro-Quant Gatekeeper (Auto-Updating Timing &amp; Account Only)</h4>
                <p id="sr-meth-astro-desc">Evaluates Seg-1 (live Sidereal Lahiri transits over BSE 1875 &amp; NIFTY 1995 natal axes), Seg-2 (Sector planet &amp; Stock structure), and Seg-3 (auto-updating Family Account synastry gatekeepers across Kritika, Vina, Jigar &amp; Dipak). Never modifies price levels.</p>
              </div>
              <div class="sr-meth-card" style="border-color:rgba(255,179,0,0.45);">
                <h4 style="color:#ffb300;">4. Gann Square of 9 (Strictly Non-Execution Reference)</h4>
                <p>Gann Sq9 <code>90°</code> and <code>180°</code> levels (<code>(√CMP + deg/180)²</code>) are displayed in a separate reference column only and <strong>never</strong> enter Buy, SL, or Target math.</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div id="sr-csv-modal" class="sr-modal-bg" onclick="if(event.target===this) SR.csvModal.close()">
        <div class="sr-modal-box" style="width:580px;">
          <div class="sr-panel-hdr" style="background:#101722;">
            <span class="sr-panel-title sr-info">⬆ EOD OVERRIDE / CSV IMPORT</span>
            <button class="sr-btn" onclick="SR.csvModal.close()">✕ Close</button>
          </div>
          <div class="sr-modal-body" style="display:flex; flex-direction:column; gap:10px;">
            <p class="sr-muted" style="font-size:11.5px;">Paste CSV rows (<code>Ticker_or_Sector, RRG_Angle, RRG_Radius, Chg%, Alpha%, Price, FII_Flow_Cr</code>) to override live RRG coordinates or prices in-session.</p>
            <textarea id="sr-csv-textarea" class="sr-input sr-mono" style="height:130px; resize:vertical;" placeholder="Financials, 28.0, 107.0, 2.20, 0.80, 28771.75, 51200"></textarea>
            <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:8px;">
              <div><div class="sr-kpi-lbl">EOD Date</div><input type="text" id="sr-csv-date" class="sr-input sr-mono" style="width:100%; margin-top:3px;" value="Live EOD"></div>
              <div><div class="sr-kpi-lbl">FII Cash</div><input type="text" id="sr-csv-fii" class="sr-input sr-mono" style="width:100%; margin-top:3px;" value="Live / EOD"></div>
              <div><div class="sr-kpi-lbl">DII Cash</div><input type="text" id="sr-csv-dii" class="sr-input sr-mono" style="width:100%; margin-top:3px;" value="Live / EOD"></div>
            </div>
            <div style="display:flex; justify-content:flex-end; gap:8px; margin-top:6px;">
              <button class="sr-btn" onclick="SR.csvModal.close()">Cancel</button>
              <button class="sr-btn cyan" onclick="SR.csvModal.process()">Process &amp; Re-Render</button>
            </div>
          </div>
        </div>
      </div>

      <div id="sr-hud-tip" class="sr-hud-tip"></div>
      <div id="sr-toast" class="sr-toast"></div>
    </div>
    """

    sr_js = """
    const SR_LIVE_DATA = __SECTOR_ROTATION_JSON__;
    const TRADE_PLAN_DB = __TRADE_PLAN_JSON__;
    const CONFIRM_945_DB = __CONFIRM_945_JSON__;

    window.SR = (function () {
      const UNIVERSE_DB = (SR_LIVE_DATA.universe_nodes || []).map(n => ({ ...n }));
      const ALL_SCORED_DB = SR_LIVE_DATA.all_stocks_scored || SR_LIVE_DATA.curated_stocks || [];
      const SECTOR_CONSTITUENTS = SR_LIVE_DATA.sector_constituents || {};
      const UNIVERSE_LOOKUP = TRADE_PLAN_DB.stock_lookup || {};
      const LIVE_TAPE = SR_LIVE_DATA.tape || {};
      const BENCH_NAME = SR_LIVE_DATA.benchmark_name || 'NIFTY 500';
      const ASTRO_DB = (
        (CONFIRM_945_DB && CONFIRM_945_DB.astro_quant && CONFIRM_945_DB.astro_quant.asOfDate >= ((TRADE_PLAN_DB.astro_quant && TRADE_PLAN_DB.astro_quant.asOfDate) || ''))
          ? CONFIRM_945_DB.astro_quant
          : (TRADE_PLAN_DB.astro_quant || null)
      );

      function resolveAccount(sector, fallback) {
        const router = ASTRO_DB && ASTRO_DB.seg3 && ASTRO_DB.seg3.sectorRouter;
        if (router && sector && router[sector]) return router[sector];
        return fallback || 'Kritika';
      }

      function getLiveScreenPool() {
        const seen = new Set();
        const out = [];
        const addList = (arr, srcTag) => {
          (arr || []).forEach(t => {
            if (!t || !t.ticker || seen.has(t.ticker)) return;
            seen.add(t.ticker);
            out.push({ ...t, _liveBucket: t._liveBucket || srcTag });
          });
        };
        addList(TRADE_PLAN_DB.common_dual, 'COMMON DUAL');
        addList(TRADE_PLAN_DB.confirm_swing || TRADE_PLAN_DB.swing_queue, 'CONFIRM 1-2M');
        addList(TRADE_PLAN_DB.confirm_core || TRADE_PLAN_DB.core_queue, 'CONFIRM 8-12M');
        addList(TRADE_PLAN_DB.watchlist, 'WATCHLIST');
        if (!out.length) {
          ALL_SCORED_DB.slice(0, 40).forEach(s => {
            if (s && s.ticker && !seen.has(s.ticker)) {
              seen.add(s.ticker);
              out.push({ ...(UNIVERSE_LOOKUP[s.ticker] || s), _liveBucket: 'UNIVERSE' });
            }
          });
        }
        return out;
      }

      function getLiveSeg2Matrix() {
        const seen = new Set();
        const rows = [];
        const pushRow = (tk, tag, badgeCls, sectorHint, cmpHint, accountHint, tierHint, scoreHint, s2Hint) => {
          if (!tk || seen.has(tk)) return;
          seen.add(tk);
          const tkt = UNIVERSE_LOOKUP[tk] || {};
          const rawNode = ALL_SCORED_DB.find(x => x.ticker === tk) || {};
          const sector = sectorHint || tkt.sector || rawNode.sector || 'Equities';
          const secNode = UNIVERSE_DB.find(n => n.group === sector);
          const ruler = (secNode && secNode.ruler) || 'Jupiter';
          const secTier = tkt.sectorTier || rawNode.sectorTier || (secNode && secNode.preExplodeTier) || 'NEUTRAL';
          const stkTier = tierHint || tkt.stockTier || rawNode.preExplodeTier || 'NEUTRAL';
          const stkScore = scoreHint ?? tkt.stockScore ?? rawNode.preExplodeScore ?? 0;
          const isS2 = (s2Hint !== undefined) ? s2Hint : !!(tkt.stage2Pass ?? rawNode.stage2Pass);
          const acct = resolveAccount(sector, accountHint || tkt.account || ((secNode && /IT|Capital Markets|Telecom|Auto|FMCG|Consumer|Media|Textiles|Services/.test(sector)) ? 'Kritika' : 'Vina'));
          rows.push({
            ticker: tk,
            tag,
            badgeCls,
            sector,
            price: cmpHint || tkt.price || rawNode.price || 0,
            ruler,
            secTier,
            stkTier,
            stkScore,
            isS2,
            signalTag: tkt.signalTag || rawNode.signalTag,
            assigned: acct
          });
        };
        const openList = (TRADE_PLAN_DB.portfolio_audit && TRADE_PLAN_DB.portfolio_audit.open_actions) || [];
        openList.forEach(a => pushRow(a.symbol, a.status === 'SPRING_RECLAIM' ? 'SPRING' : (a.status === 'PENDING_TRIGGER' ? 'PENDING GTT' : 'OPEN'), a.freeRoll ? 'pill-emerald' : 'pill-cyan', a.sector, a.cmp, null, a.stockTier, null, true));
        (TRADE_PLAN_DB.common_dual || []).forEach(t => pushRow(t.ticker, 'COMMON DUAL', 'pill-p3', t.sector, t.price, t.account, t.stockTier, t.stockScore, t.stage2Pass));
        (TRADE_PLAN_DB.confirm_swing || TRADE_PLAN_DB.swing_queue || []).forEach(t => pushRow(t.ticker, '1-2M SWING', 'pill-violet', t.sector, t.price, t.account, t.stockTier, t.stockScore, t.stage2Pass));
        (TRADE_PLAN_DB.confirm_core || TRADE_PLAN_DB.core_queue || []).forEach(t => pushRow(t.ticker, '8-12M CORE', 'pill-blue', t.sector, t.price, t.account, t.stockTier, t.stockScore, t.stage2Pass));
        (TRADE_PLAN_DB.watchlist || []).slice(0, Math.max(0, 35 - rows.length)).forEach(t => pushRow(t.ticker, 'WATCH COIL', 'pill-neutral', t.sector, t.price, t.account, t.stockTier, t.stockScore, t.stage2Pass));
        return rows;
      }

      const EPHEMERIS_FALLBACK = [
        { body: 'Sun', pos: "3°12' Sco", nak: 'Anuradha', motion: 'Direct' },
        { body: 'Mars', pos: "3°11' Leo", nak: 'Magha', motion: 'Direct' },
        { body: 'Jupiter', pos: "1°55' Leo", nak: 'Magha', motion: 'Direct' },
        { body: 'Mercury', pos: "13°47' Lib", nak: 'Swati', motion: 'Direct' },
        { body: 'Saturn', pos: "14°05' Pis", nak: 'U.Bhadra', motion: 'Retrograde' },
        { body: 'Rahu', pos: "0°50' Aqu", nak: 'Dhanishta', motion: 'Mean' },
        { body: 'Ketu', pos: "0°50' Leo", nak: 'Magha', motion: 'Mean' }
      ];

      function deriveQuadrant(angle) {
        const a = ((angle % 360) + 360) % 360;
        if (a < 90) return 'Leading';
        if (a < 180) return 'Improving';
        if (a < 270) return 'Lagging';
        return 'Weakening';
      }

      function quadColor(q) {
        if (q === 'Leading') return '#00e676';
        if (q === 'Improving') return '#3b82f6';
        if (q === 'Weakening') return '#ffb300';
        return '#ff3b5c';
      }

      function quadPill(q) {
        if (q === 'Leading') return 'pill-emerald';
        if (q === 'Improving') return 'pill-blue';
        if (q === 'Weakening') return 'pill-amber';
        return 'pill-crimson';
      }

      function verdictPill(v) {
        if (v === 'UNDERVALUED') return 'pill-emerald';
        if (v === 'FAIRLY VALUED') return 'pill-cyan';
        if (v === 'OVERVALUED') return 'pill-crimson';
        if (v === 'UNVERIFIED') return 'pill-neutral';
        if (v === 'GROWTH PREMIUM / GARP') return 'pill-violet';
        return 'pill-amber';
      }

      function smPill(regime) {
        if (!regime) return 'pill-neutral';
        if (regime.startsWith('Accumulating')) return 'pill-emerald';
        if (regime.startsWith('FII')) return 'pill-cyan';
        if (regime.startsWith('DII') || regime.startsWith('Early')) return 'pill-blue';
        return 'pill-crimson';
      }

      function computeHeading(tail) {
        if (!tail || tail.length < 2) return 'E';
        const p1 = tail[tail.length - 2];
        const p2 = tail[tail.length - 1];
        const deg = (Math.atan2(p2.y - p1.y, p2.x - p1.x) * 180) / Math.PI;
        const n = deg < 0 ? deg + 360 : deg;
        if (n > 337.5 || n <= 22.5) return 'E';
        if (n <= 67.5) return 'NE';
        if (n <= 112.5) return 'N';
        if (n <= 157.5) return 'NW';
        if (n <= 202.5) return 'W';
        if (n <= 247.5) return 'SW';
        if (n <= 292.5) return 'S';
        return 'SE';
      }

      function generateSmoothTail(item, periods, stepDeg) {
        const label = item.group || item.ticker || 'NODE';
        const seed = label.split('').reduce((s, c) => s + c.charCodeAt(0), 0);
        const dist = Math.max(0.5, ((item.radius || 100) - 100.0) * 1.15);
        const pts = [];
        for (let i = 0; i < periods; i++) {
          const rad = (((item.angle || 45) + i * stepDeg) * Math.PI) / 180;
          const wave = Math.sin((i * 0.65) + seed * 0.1) * 0.42;
          const r = Math.max(0.3, dist - i * 0.14 + wave);
          pts.push({ x: r * Math.cos(rad), y: r * Math.sin(rad) });
        }
        return pts.reverse();
      }

      function gannSq9Ref(price) {
        const root = Math.sqrt(Math.max(1, price));
        return { r90: Math.pow(root + 0.5, 2), r180: Math.pow(root + 1.0, 2) };
      }

      function evaluateSeg3(stock) {
        const raw = String((stock && stock.assigned) || 'Kritika');
        const primary = raw.split(/[\s(/]/)[0].trim() || 'Kritika';
        const byKey = ASTRO_DB && ASTRO_DB.seg3 && ASTRO_DB.seg3.byKey;
        if (byKey && byKey[primary]) {
          const m = byKey[primary];
          return {
            person: m.name || `${primary} Patel`,
            status: m.status || 'pass',
            pill: m.pill || (m.status === 'fail' ? 'pill-crimson' : (m.status === 'guard' ? 'pill-amber' : 'pill-emerald')),
            badge: m.badge || 'SEG-3 PASS'
          };
        }
        const postDec5 = new Date().toISOString().slice(0, 10) > '2026-12-05';
        if (primary === 'Dipak') {
          return postDec5
            ? { person: 'Dipak Patel', status: 'pass', pill: 'pill-emerald', badge: 'SEG-3 PASS' }
            : { person: 'Dipak Patel', status: 'fail', pill: 'pill-crimson', badge: 'VETO < DEC 5' };
        }
        if (primary === 'Jigar') {
          return postDec5
            ? { person: 'Jigar Patel', status: 'guard', pill: 'pill-amber', badge: '0.5x PILOT WATCH' }
            : { person: 'Jigar Patel', status: 'fail', pill: 'pill-crimson', badge: 'VETO < DEC 5' };
        }
        if (primary === 'Kritika') {
          return { person: 'Kritika Patel', status: 'pass', pill: 'pill-emerald', badge: 'PASS (Merc/Ven)' };
        }
        return { person: 'Vina Patel', status: 'pass', pill: 'pill-emerald', badge: 'PASS (Jup/Sat)' };
      }

      function getConstituentsForNode(node) {
        if (!node) return [];
        const liveList = SECTOR_CONSTITUENTS[node.id] || [];
        return liveList.map(item => {
          const tkt = UNIVERSE_LOOKUP[item.ticker];
          return tkt ? { ...item, roePct: tkt.roePct, peRatio: tkt.peRatio, qualifiesCore: tkt.qualifiesCore } : { ...item };
        });
      }

      const ui = {
        timer: null,
        escAttr: (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;'),
        copyFallback: (text) => {
          const ta = document.createElement('textarea');
          ta.value = text;
          document.body.appendChild(ta);
          ta.select();
          document.execCommand('copy');
          document.body.removeChild(ta);
        },
        toast: (msg) => {
          const el = document.getElementById('sr-toast');
          if (!el) return;
          el.textContent = msg;
          el.classList.add('show');
          clearTimeout(ui.timer);
          ui.timer = setTimeout(() => el.classList.remove('show'), 2500);
        },
        fmtCr: (v) => {
          if (v === null || v === undefined || isNaN(v)) return 'N/A';
          const sign = v > 0 ? '+' : '';
          if (Math.abs(v) >= 100000) return `${sign}₹${(v / 100000).toFixed(2)}L Cr`;
          return `${sign}₹${Math.round(v).toLocaleString('en-IN')} Cr`;
        },
        fmtInr: (v) => {
          if (Math.abs(v) >= 100000) return `₹${(v / 100000).toFixed(2)}L`;
          return `₹${Math.round(v).toLocaleString('en-IN')}`;
        },
        fmtSignedInr: (v, exact = false) => {
          const n = Number(v) || 0;
          const sign = n > 0 ? '+' : (n < 0 ? '-' : '');
          const abs = Math.abs(n);
          if (!exact && abs >= 100000) return `${sign}₹${(abs / 100000).toFixed(2)}L`;
          return `${sign}₹${Math.round(abs).toLocaleString('en-IN')}`;
        }
      };

      const app = {
        currentTab: 'f1',
        initialized: false,
        init: () => {
          if (app.initialized) return;
          app.initialized = true;
          app.renderTape();
          rrgEngine.build();
          overviewEngine.render();
          rrgEngine.init();
          heatmapEngine.render();
          screenerEngine.init();
          execEngine.render();
          astroEngine.render();
          tgModule.render();

          window.addEventListener('keydown', (e) => {
            if (typeof currentTab !== 'undefined' && currentTab !== 'sector') return;
            if (e.key === 'Escape') {
              inspectorModal.close();
              methodologyModal.close();
              csvModal.close();
            }
            if (['F1', 'F2', 'F3', 'F4', 'F5', 'F6'].includes(e.key)) {
              e.preventDefault();
              app.switchTab(e.key.toLowerCase());
            }
          });
        },

        renderTape: () => {
          const setItem = (idVal, idChg, obj, invColor) => {
            const vEl = document.getElementById(idVal);
            const cEl = document.getElementById(idChg);
            if (!vEl || !cEl || !obj) return;
            vEl.textContent = Number(obj.last || 0).toLocaleString('en-IN', { maximumFractionDigits: 2 });
            const c = Number(obj.chg || 0);
            cEl.textContent = `${c > 0 ? '+' : ''}${c.toFixed(2)}%`;
            cEl.className = invColor ? (c > 0 ? 'sr-warn' : 'sr-pos') : (c >= 0 ? 'sr-pos' : 'sr-neg');
          };
          setItem('sr-tape-nifty', 'sr-tape-nifty-chg', LIVE_TAPE.nifty50, false);
          setItem('sr-tape-sensex', 'sr-tape-sensex-chg', LIVE_TAPE.sensex, false);
          setItem('sr-tape-bank', 'sr-tape-bank-chg', LIVE_TAPE.banknifty, false);
          setItem('sr-tape-vix', 'sr-tape-vix-chg', LIVE_TAPE.vix, true);
          setItem('sr-tape-usdinr', 'sr-tape-usdinr-chg', LIVE_TAPE.usdinr, true);

          document.getElementById('sr-tape-adv').textContent = `${LIVE_TAPE.adv || 0} Adv`;
          document.getElementById('sr-tape-dec').textContent = `${LIVE_TAPE.dec || 0} Dec`;
          const dtLbl = LIVE_TAPE.date_label || SR_LIVE_DATA.generated_at || 'Live EOD';
          document.getElementById('sr-hdr-date').textContent = dtLbl;
          document.getElementById('sr-csv-date').value = dtLbl;

          const fiiEl = document.getElementById('sr-hdr-fii');
          const diiEl = document.getElementById('sr-hdr-dii');
          const fRoll = LIVE_TAPE.fii_dii_rolling || TRADE_PLAN_DB.fii_dii_rolling || null;
          if (LIVE_TAPE.fii_day_cr !== null && LIVE_TAPE.fii_day_cr !== undefined) {
            const rollF = (fRoll && fRoll.n5d >= 2 && fRoll.fii5dCr != null) ? ` (${fRoll.n5d}D ${ui.fmtCr(fRoll.fii5dCr)})` : '';
            fiiEl.textContent = ui.fmtCr(LIVE_TAPE.fii_day_cr) + rollF;
            fiiEl.className = `sr-bold ${LIVE_TAPE.fii_day_cr >= 0 ? 'sr-pos' : 'sr-neg'}`;
            document.getElementById('sr-csv-fii').value = ui.fmtCr(LIVE_TAPE.fii_day_cr);
          }
          if (LIVE_TAPE.dii_day_cr !== null && LIVE_TAPE.dii_day_cr !== undefined) {
            const rollD = (fRoll && fRoll.n5d >= 2 && fRoll.dii5dCr != null) ? ` (${fRoll.n5d}D ${ui.fmtCr(fRoll.dii5dCr)})` : '';
            diiEl.textContent = ui.fmtCr(LIVE_TAPE.dii_day_cr) + rollD;
            diiEl.className = `sr-bold ${LIVE_TAPE.dii_day_cr >= 0 ? 'sr-pos' : 'sr-neg'}`;
            document.getElementById('sr-csv-dii').value = ui.fmtCr(LIVE_TAPE.dii_day_cr);
          }
        },

        switchTab: (tab) => {
          app.currentTab = tab;
          document.querySelectorAll('#view-sector .sr-nav-tab').forEach(b => b.classList.toggle('active', b.dataset.srtab === tab));
          document.querySelectorAll('#view-sector .sr-tab-view').forEach(v => v.classList.toggle('active', v.id === `sr-view-${tab}`));
          if (tab === 'f1') overviewEngine.render();
          if (tab === 'f2') rrgEngine.renderAll();
          if (tab === 'f3') heatmapEngine.render();
          if (tab === 'f4') screenerEngine.render();
          if (tab === 'f5') execEngine.render();
          if (tab === 'f6') { astroEngine.render(); tgModule.render(); }
        },

        openPreExplodeInRRG: () => {
          app.switchTab('f2');
          rrgEngine.mode = 'macro';
          rrgEngine.universe = 'all_23';
          const uSel = document.getElementById('sr-rrg-universe-select');
          if (uSel) uSel.value = 'all_23';
          rrgEngine.renderAll();
          ui.toast('Highlighted ★ P3 Markup, ◈ P2 Absorption & ◎ P1 Early Base on RRG');
        },

        openCapInRRG: () => {
          app.switchTab('f2');
          rrgEngine.exitDrilldown();
          document.getElementById('sr-rrg-universe-select').value = 'cap_5';
          rrgEngine.setUniverse('cap_5');
        },

        drillSectorFromAnywhere: (id) => {
          app.switchTab('f2');
          rrgEngine.drillIntoNode(id);
        },

        quickJump: (q) => {
          const term = q.trim().toUpperCase();
          if (!term) return;
          const tpHit = UNIVERSE_LOOKUP[term] || Object.values(UNIVERSE_LOOKUP).find(s => s.ticker.includes(term) || (s.name && s.name.toUpperCase().includes(term)));
          if (tpHit) { inspectorModal.open(tpHit.ticker); return; }
          for (const secId of Object.keys(SECTOR_CONSTITUENTS)) {
            const hit = (SECTOR_CONSTITUENTS[secId] || []).find(s => s.ticker === term || s.ticker.includes(term));
            if (hit) { inspectorModal.open(hit.ticker, secId); return; }
          }
          const node = rrgEngine.macroNodes.find(n => n.group.toUpperCase().includes(term) || n.short.includes(term));
          if (node) { app.drillSectorFromAnywhere(node.id); return; }
          ui.toast(`No match for "${q}"`);
        }
      };

      const overviewEngine = {
        render: () => {
          const adv = LIVE_TAPE.adv || 0;
          const dec = LIVE_TAPE.dec || 0;
          const vixVal = LIVE_TAPE.vix ? LIVE_TAPE.vix.last : '--';
          const breadthPct = (adv + dec) > 0 ? Math.round((adv / (adv + dec)) * 100) : 50;
          const regEl = document.getElementById('sr-f1-regime');
          regEl.textContent = breadthPct >= 50 ? 'WEINSTEIN STAGE 2' : 'SELECTIVE ROTATION';
          regEl.className = `sr-kpi-val ${breadthPct >= 50 ? 'sr-pos' : 'sr-warn'}`;
          document.getElementById('sr-f1-regime-sub').textContent = `${adv} Adv / ${dec} Dec (${breadthPct}% Adv) • VIX ${vixVal}`;

          const caps = rrgEngine.macroNodes.filter(n => n.kind === 'cap');
          const capSorted = [...caps].sort((a, b) => (b.m1 + b.chg) - (a.m1 + a.chg));
          if (capSorted.length) {
            const topCap = capSorted[0];
            document.getElementById('sr-f1-cap-leader').textContent = `${topCap.short} (${topCap.chg > 0 ? '+' : ''}${topCap.chg.toFixed(2)}%)`;
            document.getElementById('sr-f1-cap-sub').textContent = `${topCap.quadrant} (${topCap.heading}) • 1M ${topCap.m1 > 0 ? '+' : ''}${topCap.m1.toFixed(1)}%`;
          }

          const sectors = rrgEngine.macroNodes.filter(n => n.kind === 'sector');
          const leadCount = sectors.filter(n => n.quadrant === 'Leading').length;
          const impCount = sectors.filter(n => n.quadrant === 'Improving').length;
          const sortScore = (a, b) => (b.preExplodeScore || 0) - (a.preExplodeScore || 0);
          const p3Nodes = rrgEngine.macroNodes.filter(n => n.preExplodeTier === 'PHASE_3').sort(sortScore);
          const p2Nodes = rrgEngine.macroNodes.filter(n => n.preExplodeTier === 'PHASE_2').sort(sortScore);
          const p1Nodes = rrgEngine.macroNodes.filter(n => n.preExplodeTier === 'PHASE_1').sort(sortScore);
          document.getElementById('sr-f1-quad-count').textContent = `${leadCount} Lead • ${impCount} Imp • P3:${p3Nodes.length} / P2:${p2Nodes.length}`;
          document.getElementById('sr-f1-quad-sub').textContent = `Out of ${sectors.length} NSE Sectors (JdK vs ${BENCH_NAME})`;

          const smBar = document.getElementById('sr-f1-sm-bar');
          if (smBar) {
            const totalActive = p3Nodes.length + p2Nodes.length + p1Nodes.length;
            if (!totalActive) {
              smBar.style.display = 'none';
            } else {
              smBar.style.display = 'flex';
              const makeChip = (n, cls, icon, tag) => {
                const safeId = ui.escAttr(n.id);
                const reasons = (n.preExplodeReasons || []).join(' • ');
                const kp = n.kind === 'cap' ? '◆ ' : '';
                return `<button class="sr-pill ${cls}" style="cursor:pointer;" onclick="SR.app.drillSectorFromAnywhere('${safeId}')" title="${ui.escAttr(reasons)}">${icon} ${kp}${n.short} ${n.preExplodeScore} (${tag})</button>`;
              };
              const primaryChips = [
                ...p3Nodes.map(n => makeChip(n, 'pill-p3', '★', 'P3 MARKUP')),
                ...p2Nodes.map(n => makeChip(n, 'pill-p2', '◈', 'P2 ABSORP'))
              ].join('');
              const p1Chips = p1Nodes.map(n => makeChip(n, 'pill-p1', '◎', 'P1 BASE')).join('');
              smBar.innerHTML = `
                <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap; width:100%; justify-content:space-between;">
                  <div style="display:flex; align-items:center; gap:7px; flex-wrap:wrap;">
                    <span class="sr-mono" style="color:#f5d0fe; font-weight:800; font-size:11px; letter-spacing:0.4px;">🏦 SMART MONEY ROTATION RADAR:</span>
                    ${primaryChips || '<span class="sr-muted sr-mono" style="font-size:10.5px;">No Phase 2/3 triggers yet</span>'}
                  </div>
                  <button class="sr-btn" style="border-color:#e879f9; color:#f5d0fe; padding:3px 9px; font-size:10.5px;" onclick="SR.app.openPreExplodeInRRG()">Highlight on RRG [F2] →</button>
                </div>
                ${p1Nodes.length ? `
                <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap; padding-top:5px; border-top:1px solid rgba(56, 189, 248, 0.16);">
                  <span class="sr-mono" style="color:#bae6fd; font-weight:700; font-size:10px;">P1 · EARLY BASE (${p1Nodes.length}):</span>
                  ${p1Chips}
                </div>` : ''}
              `;
            }
          }

          const badgeEl = document.getElementById('badge-sector');
          if (badgeEl) badgeEl.textContent = p3Nodes.length > 0 ? `${leadCount} Lead • P3:${p3Nodes.length}` : `${leadCount} Lead`;

          const seg3Live = ASTRO_DB && ASTRO_DB.seg3;
          const astroValEl = document.getElementById('sr-f1-astro-val');
          const astroSubEl = document.getElementById('sr-f1-astro-sub');
          if (astroValEl) {
            astroValEl.textContent = (seg3Live && seg3Live.kpiHeadline) || 'KRITIKA, VINA & DIPAK ACTIVE';
          }
          if (astroSubEl) {
            astroSubEl.textContent = (seg3Live && seg3Live.kpiSub) || 'Dynamic Seg-3 Transit Routing';
          }
          const f5AstroNote = document.getElementById('sr-f5-astro-note');
          if (f5AstroNote && seg3Live) {
            f5AstroNote.textContent = `Astro Seg 1–3 (${seg3Live.dateLabel || ''}): ${seg3Live.summaryBadge || 'Dynamic Routing'}; Gann Sq9 remains reference-only (never inside SL math).`;
          }

          const confBar = document.getElementById('sr-f1-confirm-bar');
          if (confBar) {
            if (!CONFIRM_945_DB || !CONFIRM_945_DB.generated_at) {
              confBar.style.display = 'none';
            } else {
              const rot = CONFIRM_945_DB.rotation || {};
              const cf = CONFIRM_945_DB.confirmations || {};
              const buys = cf.confirmedBuys || [];
              const skips = cf.skipChases || [];
              const oAlerts = cf.openAlerts || [];
              const flips = rot.quadFlips || [];
              const turns = rot.headingTurns || [];
              const inflows = rot.topInflows || [];
              const eodNewer = (TRADE_PLAN_DB.market_date || '') >= (CONFIRM_945_DB.market_date || '');
              confBar.style.display = 'block';
              confBar.innerHTML = `
                <div class="sr-panel-hdr" style="background: linear-gradient(90deg, rgba(255,179,0,0.12), rgba(0,212,255,0.06), #131a26); padding:7px 12px;">
                  <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                    <span class="sr-panel-title sr-warn">🌅 9:45 AM TRADE CONFIRM &amp; MONEY ROTATION SHIFT</span>
                    <span class="sr-pill ${eodNewer ? 'pill-neutral' : 'pill-amber'}">${eodNewer ? 'EOD 5 PM RESEARCH FINALIZED' : 'LIVE SESSION CHECK'}</span>
                    <span class="sr-muted sr-mono" style="font-size:10px;">${ui.escAttr(CONFIRM_945_DB.generated_at)} vs EOD ${ui.escAttr(CONFIRM_945_DB.baseline_research_date || '--')}</span>
                  </div>
                  <button class="sr-btn amber" style="padding:3px 9px; font-size:10.5px;" onclick="SR.app.switchTab('f5')">View 9:45 Confirm [F5] →</button>
                </div>
                <div class="sr-panel-body" style="padding:8px 12px; display:flex; align-items:center; gap:10px; flex-wrap:wrap; font-size:11px;">
                  <span class="sr-pill pill-emerald">✅ Confirmed: ${buys.length}</span>
                  <span class="sr-pill pill-crimson">⛔ Skip Chase: ${skips.length}</span>
                  ${oAlerts.length ? `<span class="sr-pill pill-amber">🛡️ Open Alerts: ${oAlerts.length}</span>` : ''}
                  <span class="sr-mono sr-info">Cap Flow: <strong>${ui.escAttr(rot.capRegime || 'BALANCED')}</strong></span>
                  ${flips.length ? `<span class="sr-mono sr-vio">⚡ Quad Flips: ${flips.slice(0,2).map(x => `${ui.escAttr(x.short)} (${ui.escAttr(x.prevQuad)}→${ui.escAttr(x.quadrant)})`).join(', ')}</span>` : ''}
                  ${(!flips.length && turns.length) ? `<span class="sr-mono sr-pos">↗ Turning Up: ${turns.slice(0,2).map(x => `${ui.escAttr(x.short)} (${ui.escAttr(x.heading)})`).join(', ')}</span>` : ''}
                  ${inflows.length ? `<span class="sr-muted sr-mono">Inflows: ${inflows.slice(0,3).map(x => `${ui.escAttr(x.short)} ${x.dayChg >= 0 ? '+' : ''}${x.dayChg}%`).join(' | ')}</span>` : ''}
                </div>
              `;
            }
          }

          const corePool = (TRADE_PLAN_DB.confirm_core || TRADE_PLAN_DB.core_queue || []);
          const verifiedCore = corePool.filter(t => t.core && t.core.upsidePct !== null && t.core.upsidePct !== undefined);
          const avgUp = verifiedCore.length
            ? verifiedCore.reduce((a, t) => a + Number(t.core.upsidePct), 0) / verifiedCore.length
            : null;
          document.getElementById('sr-f1-fv-kpi').textContent = avgUp !== null
            ? `${avgUp >= 0 ? '+' : ''}${avgUp.toFixed(1)}% Avg (${corePool.length} Core)`
            : `Unverified (${corePool.length} Core)`;
          const fvSubEl = document.getElementById('sr-f1-fv-sub');
          if (fvSubEl) fvSubEl.textContent = corePool.length ? `Live Yahoo Q-Check ROE ≥12% (${corePool.slice(0, 3).map(x => x.ticker).join(', ')}...)` : 'Stage-2 + Yahoo Q-Check';

          document.getElementById('sr-f1-cap-grid').innerHTML = caps.map(c => {
            const peTier = c.preExplodeTier || 'NEUTRAL';
            const isP3 = peTier === 'PHASE_3';
            const isP2 = peTier === 'PHASE_2';
            const isP1 = peTier === 'PHASE_1';
            const cardCls = isP3 ? 'sr-cap-p3' : (isP2 ? 'sr-cap-p2' : (isP1 ? 'sr-cap-p1' : ''));
            const peBadge = isP3
              ? `<span class="sr-pill pill-p3" style="font-size:8.5px; padding:1px 4px;">★ P3 ${c.preExplodeScore}</span>`
              : (isP2 ? `<span class="sr-pill pill-p2" style="font-size:8.5px; padding:1px 4px;">◈ P2 ${c.preExplodeScore}</span>`
              : (isP1 ? `<span class="sr-pill pill-p1" style="font-size:8.5px; padding:1px 4px;">◎ P1 ${c.preExplodeScore}</span>` : ''));
            return `
            <div class="sr-cap-card ${cardCls}" onclick="SR.app.drillSectorFromAnywhere('${ui.escAttr(c.id)}')" title="${ui.escAttr((c.preExplodeReasons || []).join(' • '))}">
              <div style="display:flex; justify-content:space-between; align-items:center; gap:4px; margin-bottom:4px;">
                <span class="sr-mono sr-bold ${isP3 ? '' : 'sr-info'}" style="font-size:10.5px; ${isP3 ? 'color:#f5d0fe;' : ''}">◆ ${c.short} ${peBadge}</span>
                <span class="sr-pill ${quadPill(c.quadrant)}" style="font-size:9px; padding:1px 5px;">${c.quadrant}</span>
              </div>
              <div class="sr-mono sr-bold ${c.chg >= 0 ? 'sr-pos' : 'sr-neg'}" style="font-size:13.5px;">
                ${c.chg > 0 ? '+' : ''}${c.chg.toFixed(2)}%
                <span class="sr-muted" style="font-size:10px;">(α ${c.alpha > 0 ? '+' : ''}${c.alpha.toFixed(2)}%)</span>
              </div>
              <div class="sr-mono sr-muted" style="font-size:10px; margin-top:3px;">1M: ${c.m1 > 0 ? '+' : ''}${c.m1.toFixed(1)}% • &gt;50D: ${c.pctAbove50 ?? '--'}% • BBW ${c.bbwPct ?? '--'}% →</div>
            </div>
          `;
          }).join('');

          const curated = rrgEngine.macroNodes.filter(n => n.curated);
          rrgEngine.renderCanvas(document.getElementById('sr-f1-rrg-canvas'), curated, {
            trailLen: 8, isMini: true, zoom: 1, panX: 0, panY: 0, labelMode: 'all', hoveredId: null, highlightedId: null
          });

          const dualLive = (TRADE_PLAN_DB.common_dual && TRADE_PLAN_DB.common_dual.length)
            ? TRADE_PLAN_DB.common_dual
            : (TRADE_PLAN_DB.confirm_swing || TRADE_PLAN_DB.swing_queue || []);
          const gemsTitle = document.getElementById('sr-f1-gems-title');
          if (gemsTitle) {
            const isDual = (TRADE_PLAN_DB.common_dual && TRADE_PLAN_DB.common_dual.length > 0);
            gemsTitle.textContent = isDual
              ? `🔥 LIVE COMMON IN BOTH (${dualLive.length}) — 1–2M SWING & 8–12M CORE`
              : `⚡ LIVE CONFIRM 1–2M LEADERS (${dualLive.length})`;
          }
          document.getElementById('sr-f1-gems-tbody').innerHTML = dualLive.length ? dualLive.slice(0, 10).map(t => {
            const sw = t.swing || {};
            const cr = t.core || {};
            const seg = evaluateSeg3({ assigned: resolveAccount(t.sector, t.account) });
            const safeTk = ui.escAttr(t.ticker);
            return `
              <tr class="sr-row-click" onclick="SR.inspectorModal.open('${safeTk}')">
                <td><span class="sr-ticker-btn">${t.ticker}</span> <span class="sr-muted sr-mono" style="font-size:10px;">${t.sector}</span></td>
                <td class="sr-num sr-bold">₹${Number(t.price || 0).toFixed(1)}</td>
                <td class="sr-mono sr-vio">${sw.entryBand || sw.entryRef || '--'}</td>
                <td class="sr-num sr-neg">₹${sw.hardGttSl ?? '--'}</td>
                <td class="sr-num sr-pos">₹${sw.t1_2r ?? '--'}</td>
                <td class="sr-num sr-info sr-bold">${cr.baseTarget != null ? `₹${Math.round(cr.baseTarget)}` : '<span class="sr-muted">Unverified</span>'}</td>
                <td><span class="sr-pill ${seg.pill}">${seg.person.split(' ')[0]}</span></td>
              </tr>
            `;
          }).join('') : '<tr><td colspan="7" class="sr-muted">No live Common Dual / Confirm 1–2M setups active right now.</td></tr>';
        }
      };

      const rrgEngine = {
        macroNodes: [],
        stockNodes: [],
        mode: 'macro',
        drilledParent: null,
        universe: 'all_23',
        timeframe: 'daily',
        trailLen: 8,
        labelMode: 'all',
        hoveredId: null,
        highlightedId: null,
        playing: false,
        animStep: 3,
        zoom: 1.0,
        panX: 0,
        panY: 0,
        dragging: false,
        dragStart: { x: 0, y: 0 },
        didDrag: false,
        screenNodes: [],
        miniScreenNodes: [],

        pickTail: (item, isW, periods, step) => {
          if (!item._csvOverridden) {
            const raw = isW ? item.weeklyTail : item.dailyTail;
            if (Array.isArray(raw) && raw.length >= 2) return raw;
          }
          return generateSmoothTail(item, periods, step);
        },

        build: () => {
          const isW = rrgEngine.timeframe === 'weekly';
          const periods = isW ? 12 : 16;
          const step = isW ? 6.0 : 3.8;
          rrgEngine.macroNodes = UNIVERSE_DB.map(item => {
            const tail = rrgEngine.pickTail(item, isW, periods, step);
            const head = tail[tail.length - 1] || { x: 0, y: 0 };
            const ang = (Math.atan2(head.y, head.x) * 180 / Math.PI + 360) % 360;
            return { ...item, angle: ang, quadrant: deriveQuadrant(ang), tail, heading: computeHeading(tail) };
          });
          if (rrgEngine.mode === 'stock' && rrgEngine.drilledParent) {
            rrgEngine.buildStockNodes(rrgEngine.drilledParent);
          }
        },

        buildStockNodes: (parent) => {
          const isW = rrgEngine.timeframe === 'weekly';
          const periods = isW ? 12 : 16;
          const step = isW ? 6.2 : 4.0;
          const rawStocks = getConstituentsForNode(parent);
          rrgEngine.stockNodes = rawStocks.map(s => {
            const tail = rrgEngine.pickTail(s, isW, periods, step);
            const head = tail[tail.length - 1] || { x: 0, y: 0 };
            const ang = (Math.atan2(head.y, head.x) * 180 / Math.PI + 360) % 360;
            return {
              ...s,
              id: s.ticker,
              kind: 'stock',
              group: `${s.ticker} — ${s.name}`,
              short: s.ticker,
              topMover: Math.abs(s.chg || 0) >= 1.2 || (s.smScore || 0) >= 90 || !!s.signalTag,
              angle: ang,
              quadrant: deriveQuadrant(ang),
              tail,
              heading: computeHeading(tail)
            };
          });
        },

        init: () => {
          const canvas = document.getElementById('sr-main-rrg-canvas');
          const f1Canvas = document.getElementById('sr-f1-rrg-canvas');

          canvas.addEventListener('wheel', (e) => {
            e.preventDefault();
            rrgEngine.zoomBy(e.deltaY < 0 ? 1.15 : 0.87);
          }, { passive: false });

          canvas.addEventListener('mousedown', (e) => {
            rrgEngine.dragging = true;
            rrgEngine.didDrag = false;
            rrgEngine.dragStart = { x: e.clientX - rrgEngine.panX, y: e.clientY - rrgEngine.panY };
          });
          window.addEventListener('mousemove', (e) => {
            if (!rrgEngine.dragging) return;
            const nx = e.clientX - rrgEngine.dragStart.x;
            const ny = e.clientY - rrgEngine.dragStart.y;
            if (Math.hypot(nx - rrgEngine.panX, ny - rrgEngine.panY) > 3) rrgEngine.didDrag = true;
            rrgEngine.panX = nx;
            rrgEngine.panY = ny;
            rrgEngine.drawCanvasOnly();
          });
          window.addEventListener('mouseup', () => { rrgEngine.dragging = false; });

          canvas.addEventListener('mousemove', (e) => {
            if (rrgEngine.dragging) return;
            const hit = rrgEngine.hitTest(canvas, e);
            const newHover = hit ? hit.id : null;
            if (newHover !== rrgEngine.hoveredId) {
              rrgEngine.hoveredId = newHover;
              rrgEngine.drawCanvasOnly();
              rrgEngine.syncDockHighlight();
            }
            rrgEngine.updateTooltip(hit, e);
          });
          canvas.addEventListener('mouseleave', () => {
            rrgEngine.hoveredId = null;
            document.getElementById('sr-hud-tip').style.display = 'none';
            rrgEngine.drawCanvasOnly();
            rrgEngine.syncDockHighlight();
          });

          canvas.addEventListener('click', (e) => {
            if (rrgEngine.didDrag) return;
            const hit = rrgEngine.hitTest(canvas, e);
            if (!hit) return;
            if (rrgEngine.mode === 'macro') rrgEngine.drillIntoNode(hit.id);
            else inspectorModal.open(hit.id, rrgEngine.drilledParent ? rrgEngine.drilledParent.id : null);
          });

          f1Canvas.addEventListener('click', (e) => {
            const hit = rrgEngine.hitTest(f1Canvas, e);
            if (hit) app.drillSectorFromAnywhere(hit.id);
          });

          rrgEngine.renderAll();
        },

        zoomBy: (factor) => {
          rrgEngine.zoom = Math.max(0.65, Math.min(3.5, rrgEngine.zoom * factor));
          document.getElementById('sr-rrg-zoom-lbl').textContent = `${Math.round(rrgEngine.zoom * 100)}%`;
          rrgEngine.drawCanvasOnly();
        },

        resetZoom: () => {
          rrgEngine.zoom = 1.0;
          rrgEngine.panX = 0;
          rrgEngine.panY = 0;
          document.getElementById('sr-rrg-zoom-lbl').textContent = '100%';
          rrgEngine.drawCanvasOnly();
        },

        stockPhaseFilter: 'all',

        setStockPhaseFilter: (ph) => {
          rrgEngine.stockPhaseFilter = ph;
          rrgEngine.renderRightDock();
        },

        setUniverse: (u) => {
          rrgEngine.universe = u;
          rrgEngine.resetZoom();
          rrgEngine.renderAll();
        },

        setTimeframe: (tf) => {
          rrgEngine.timeframe = tf;
          document.getElementById('sr-rrg-tf-daily').classList.toggle('active', tf === 'daily');
          document.getElementById('sr-rrg-tf-weekly').classList.toggle('active', tf === 'weekly');
          const max = tf === 'weekly' ? 12 : 16;
          const slider = document.getElementById('sr-rrg-trail-slider');
          slider.max = max;
          if (rrgEngine.trailLen > max) {
            rrgEngine.trailLen = max;
            slider.value = max;
            document.getElementById('sr-rrg-trail-val').textContent = max;
          }
          rrgEngine.build();
          rrgEngine.renderAll();
        },

        setLabelMode: (m) => {
          rrgEngine.labelMode = m;
          rrgEngine.drawCanvasOnly();
        },

        setTrail: (v) => {
          rrgEngine.trailLen = parseInt(v, 10);
          document.getElementById('sr-rrg-trail-val').textContent = v;
          rrgEngine.drawCanvasOnly();
        },

        togglePlay: () => {
          rrgEngine.playing = !rrgEngine.playing;
          const btn = document.getElementById('sr-rrg-play-btn');
          btn.textContent = rrgEngine.playing ? '❚❚ Pause' : '▶ Play';
          btn.classList.toggle('active', rrgEngine.playing);
          if (rrgEngine.playing) {
            rrgEngine.animStep = 3;
            requestAnimationFrame(rrgEngine.animate);
          } else {
            rrgEngine.drawCanvasOnly();
          }
        },

        animate: () => {
          if (!rrgEngine.playing) return;
          const max = rrgEngine.timeframe === 'weekly' ? 12 : 16;
          rrgEngine.animStep += 0.12;
          if (rrgEngine.animStep > max) rrgEngine.animStep = 3;
          const step = Math.floor(rrgEngine.animStep);
          document.getElementById('sr-rrg-trail-slider').value = step;
          document.getElementById('sr-rrg-trail-val').textContent = step;
          rrgEngine.drawCanvasOnly(step);
          requestAnimationFrame(rrgEngine.animate);
        },

        drillIntoNode: (id) => {
          const parent = rrgEngine.macroNodes.find(n => n.id === id);
          if (!parent) return;
          rrgEngine.mode = 'stock';
          rrgEngine.drilledParent = parent;
          rrgEngine.hoveredId = null;
          rrgEngine.highlightedId = null;
          rrgEngine.buildStockNodes(parent);
          rrgEngine.resetZoom();
          document.getElementById('sr-hud-tip').style.display = 'none';
          rrgEngine.renderAll();
          ui.toast(`Drilled into ${parent.group}: ${rrgEngine.stockNodes.length} Constituent Stocks`);
        },

        exitDrilldown: () => {
          rrgEngine.mode = 'macro';
          rrgEngine.drilledParent = null;
          rrgEngine.hoveredId = null;
          rrgEngine.highlightedId = null;
          rrgEngine.resetZoom();
          document.getElementById('sr-hud-tip').style.display = 'none';
          rrgEngine.renderAll();
        },

        getActiveList: () => {
          if (rrgEngine.mode === 'stock') return rrgEngine.stockNodes;
          const u = rrgEngine.universe;
          if (u === 'curated_10') return rrgEngine.macroNodes.filter(n => n.curated);
          if (u === 'sm_active') return rrgEngine.macroNodes.filter(n => n.preExplodeTier === 'PHASE_3' || n.preExplodeTier === 'PHASE_2' || n.preExplodeTier === 'PHASE_1');
          if (u === 'sm_p3') return rrgEngine.macroNodes.filter(n => n.preExplodeTier === 'PHASE_3');
          if (u === 'sm_p2') return rrgEngine.macroNodes.filter(n => n.preExplodeTier === 'PHASE_2');
          if (u === 'sm_p1') return rrgEngine.macroNodes.filter(n => n.preExplodeTier === 'PHASE_1');
          if (u === 'cap_5') return rrgEngine.macroNodes.filter(n => n.kind === 'cap');
          if (u === 'sectors_18') return rrgEngine.macroNodes.filter(n => n.kind === 'sector');
          if (u === 'leading_only') return rrgEngine.macroNodes.filter(n => n.quadrant === 'Leading');
          if (u === 'improving_only') return rrgEngine.macroNodes.filter(n => n.quadrant === 'Improving');
          return rrgEngine.macroNodes;
        },

        renderAll: () => {
          rrgEngine.updateChrome();
          rrgEngine.drawCanvasOnly();
          rrgEngine.renderRightDock();
        },

        updateChrome: () => {
          const badge = document.getElementById('sr-rrg-mode-badge');
          const trail = document.getElementById('sr-rrg-crumb-trail');
          const actions = document.getElementById('sr-rrg-crumb-actions');
          const macroFlt = document.getElementById('sr-rrg-macro-filters');
          const canvasTitle = document.getElementById('sr-rrg-canvas-title');

          if (rrgEngine.mode === 'macro') {
            badge.className = 'sr-pill pill-cyan';
            badge.textContent = 'MACRO SECTOR & CAP RRG';
            const uSel = document.getElementById('sr-rrg-universe-select');
            trail.textContent = `All Sectors & Cap Indices > ${uSel.options[uSel.selectedIndex].text}`;
            actions.innerHTML = `<span class="sr-muted sr-mono" style="font-size:10.5px;">Click any sector or market-cap node to launch Constituent Stock RRG</span>`;
            macroFlt.style.visibility = 'visible';
            canvasTitle.textContent = `JdK SECTOR & CAP RRG (VS ${BENCH_NAME}) — CLICK NODE FOR CONSTITUENT STOCKS`;
          } else {
            const p = rrgEngine.drilledParent;
            badge.className = 'sr-pill pill-violet';
            badge.textContent = 'CONSTITUENT STOCK RRG';
            trail.innerHTML = `<span class="sr-info" style="cursor:pointer; text-decoration:underline;" onclick="SR.rrgEngine.exitDrilldown()">All Sectors &amp; Indices</span> &nbsp;&gt;&nbsp; <span class="sr-pos">${p.group} (${rrgEngine.stockNodes.length} Constituent Stocks)</span>`;
            actions.innerHTML = `<button class="sr-btn cyan" onclick="SR.rrgEngine.exitDrilldown()">← Back to Macro Sector RRG</button>`;
            macroFlt.style.visibility = 'hidden';
            canvasTitle.textContent = `${p.group.toUpperCase()} — LIVE CONSTITUENT STOCK RRG (CLICK STOCK FOR AUDIT &amp; LEVELS)`;
          }
        },

        drawCanvasOnly: (overrideTrail = null) => {
          const canvas = document.getElementById('sr-main-rrg-canvas');
          const list = rrgEngine.getActiveList();
          rrgEngine.renderCanvas(canvas, list, {
            trailLen: overrideTrail || rrgEngine.trailLen,
            isMini: false,
            zoom: rrgEngine.zoom,
            panX: rrgEngine.panX,
            panY: rrgEngine.panY,
            labelMode: rrgEngine.labelMode,
            hoveredId: rrgEngine.hoveredId,
            highlightedId: rrgEngine.highlightedId
          });
        },

        renderCanvas: (canvas, list, opts) => {
          if (!canvas) return;
          const ctx = canvas.getContext('2d');
          const w = canvas.width, h = canvas.height;
          const trailLen = opts.trailLen;

          let minX = -4.5, maxX = 4.5, minY = -4.5, maxY = 4.5;
          list.forEach(node => {
            const sub = node.tail.slice(Math.max(0, node.tail.length - trailLen));
            sub.forEach(p => {
              if (p.x < minX) minX = p.x;
              if (p.x > maxX) maxX = p.x;
              if (p.y < minY) minY = p.y;
              if (p.y > maxY) maxY = p.y;
            });
          });
          const maxSpan = Math.max(Math.abs(minX), Math.abs(maxX), Math.abs(minY), Math.abs(maxY), 5.0);
          const padFactor = opts.isMini ? 0.72 : 0.76;
          const baseScale = (Math.min(w, h) * 0.5 * padFactor) / maxSpan;
          const scale = baseScale * (opts.zoom || 1);

          const cx = w / 2 + (opts.panX || 0);
          const cy = h / 2 + (opts.panY || 0);

          ctx.clearRect(0, 0, w, h);

          ctx.fillStyle = 'rgba(0, 230, 118, 0.045)'; ctx.fillRect(cx, 0, w - cx, cy);
          ctx.fillStyle = 'rgba(59, 130, 246, 0.045)'; ctx.fillRect(0, 0, cx, cy);
          ctx.fillStyle = 'rgba(255, 59, 92, 0.045)';  ctx.fillRect(0, cy, cx, h - cy);
          ctx.fillStyle = 'rgba(255, 179, 0, 0.045)';  ctx.fillRect(cx, cy, w - cx, h - cy);

          ctx.strokeStyle = 'rgba(29, 39, 56, 0.9)';
          ctx.lineWidth = 1;
          [4, 8, 12, 16].forEach(r => {
            ctx.beginPath();
            ctx.arc(cx, cy, r * scale, 0, Math.PI * 2);
            ctx.stroke();
          });

          ctx.strokeStyle = '#33435c';
          ctx.lineWidth = 1.3;
          ctx.beginPath();
          ctx.moveTo(cx, 0); ctx.lineTo(cx, h);
          ctx.moveTo(0, cy); ctx.lineTo(w, cy);
          ctx.stroke();

          ctx.font = opts.isMini ? '700 9.5px JetBrains Mono, monospace' : '700 11px JetBrains Mono, monospace';
          ctx.fillStyle = 'rgba(0, 230, 118, 0.78)'; ctx.textAlign = 'right'; ctx.fillText('LEADING', w - 12, 18);
          ctx.fillStyle = 'rgba(59, 130, 246, 0.78)'; ctx.textAlign = 'left';  ctx.fillText('IMPROVING', 12, 18);
          ctx.fillStyle = 'rgba(255, 59, 92, 0.78)';  ctx.textAlign = 'left';  ctx.fillText('LAGGING', 12, h - 10);
          ctx.fillStyle = 'rgba(255, 179, 0, 0.78)';  ctx.textAlign = 'right'; ctx.fillText('WEAKENING', w - 12, h - 10);

          if (!opts.isMini) {
            ctx.fillStyle = '#5c6a7e';
            ctx.font = '10px JetBrains Mono, monospace';
            ctx.textAlign = 'left'; ctx.fillText('↑ JdK RS-MOMENTUM (100.0)', Math.max(10, cx + 8), 16);
            ctx.textAlign = 'right'; ctx.fillText('JdK RS-RATIO (100.0) →', w - 12, Math.max(30, Math.min(h - 24, cy - 7)));
          }

          const focusId = opts.hoveredId || opts.highlightedId;
          const placedLabels = [];
          const hitList = [];

          const ordered = [...list].sort((a, b) => (a.id === focusId ? 1 : b.id === focusId ? -1 : 0));

          ordered.forEach(node => {
            const color = quadColor(node.quadrant);
            const sub = node.tail.slice(Math.max(0, node.tail.length - trailLen));
            if (!sub.length) return;

            const isFocus = node.id === focusId;
            const peTier = node.preExplodeTier || 'NEUTRAL';
            const isP3 = (peTier === 'PHASE_3');
            const isP2 = (peTier === 'PHASE_2');
            const isP1 = (peTier === 'PHASE_1');
            const isSM = (isP3 || isP2 || isP1);
            const alpha = focusId && !isFocus ? 0.13 : 1.0;

            ctx.save();
            ctx.globalAlpha = alpha;

            const pts = sub.map(p => ({ x: cx + p.x * scale, y: cy - p.y * scale }));
            ctx.strokeStyle = isFocus ? '#00d4ff' : (isP3 ? '#e879f9' : color);
            ctx.lineWidth = isFocus ? 2.8 : (isP3 ? 2.4 : (node.kind === 'cap' ? 2.1 : 1.6));
            if (node.kind === 'cap') ctx.setLineDash([4, 2]);
            else ctx.setLineDash([]);

            ctx.beginPath();
            ctx.moveTo(pts[0].x, pts[0].y);
            for (let i = 1; i < pts.length - 1; i++) {
              const xc = (pts[i].x + pts[i + 1].x) / 2;
              const yc = (pts[i].y + pts[i + 1].y) / 2;
              ctx.quadraticCurveTo(pts[i].x, pts[i].y, xc, yc);
            }
            ctx.lineTo(pts[pts.length - 1].x, pts[pts.length - 1].y);
            ctx.stroke();
            ctx.setLineDash([]);

            for (let i = 0; i < pts.length - 1; i++) {
              const r = 1.6 + (i / pts.length) * 1.6;
              ctx.fillStyle = color;
              ctx.beginPath();
              ctx.arc(pts[i].x, pts[i].y, r, 0, Math.PI * 2);
              ctx.fill();
            }

            const head = pts[pts.length - 1];
            const rawHead = sub[sub.length - 1];
            hitList.push({ id: node.id, hx: head.x, hy: head.y, node, rawHead });

            if (pts.length >= 2) {
              const prev = pts[pts.length - 2];
              const ang = Math.atan2(head.y - prev.y, head.x - prev.x);
              const aLen = opts.isMini ? 7 : 9;
              ctx.fillStyle = isFocus ? '#00d4ff' : color;
              ctx.beginPath();
              ctx.moveTo(head.x + Math.cos(ang) * 4, head.y + Math.sin(ang) * 4);
              ctx.lineTo(head.x - aLen * Math.cos(ang - 0.42), head.y - aLen * Math.sin(ang - 0.42));
              ctx.lineTo(head.x - aLen * Math.cos(ang + 0.42), head.y - aLen * Math.sin(ang + 0.42));
              ctx.closePath();
              ctx.fill();
            }

            if (isSM && !isFocus) {
              ctx.save();
              ctx.strokeStyle = isP3 ? '#e879f9' : (isP2 ? '#a855f7' : '#38bdf8');
              ctx.lineWidth = isP3 ? (opts.isMini ? 1.8 : 2.5) : (isP2 ? (opts.isMini ? 1.3 : 1.8) : (opts.isMini ? 1.0 : 1.3));
              if (isP2) ctx.setLineDash([3, 2]);
              else if (isP1) ctx.setLineDash([2, 2]);
              ctx.beginPath();
              const haloR = isP3 ? (opts.isMini ? 9.2 : 13.0) : (isP2 ? (opts.isMini ? 8.0 : 10.8) : (opts.isMini ? 7.0 : 9.4));
              ctx.arc(head.x, head.y, haloR, 0, Math.PI * 2);
              ctx.stroke();
              ctx.restore();
            }

            if (isFocus) {
              ctx.strokeStyle = '#00d4ff';
              ctx.lineWidth = 2;
              ctx.beginPath();
              ctx.arc(head.x, head.y, 12, 0, Math.PI * 2);
              ctx.stroke();
            }

            if (node.kind === 'cap') {
              const d = opts.isMini ? 6 : 8;
              ctx.fillStyle = color;
              ctx.strokeStyle = isFocus ? '#00d4ff' : (isP3 ? '#e879f9' : (isP2 ? '#a855f7' : (isP1 ? '#38bdf8' : '#ffb300')));
              ctx.lineWidth = 2;
              ctx.beginPath();
              ctx.moveTo(head.x, head.y - d);
              ctx.lineTo(head.x + d, head.y);
              ctx.lineTo(head.x, head.y + d);
              ctx.lineTo(head.x - d, head.y);
              ctx.closePath();
              ctx.fill();
              ctx.stroke();
            } else {
              ctx.fillStyle = color;
              ctx.strokeStyle = isFocus ? '#00d4ff' : (isP3 ? '#e879f9' : (isP2 ? '#a855f7' : (isP1 ? '#38bdf8' : '#070a0f')));
              ctx.lineWidth = isSM ? 2.0 : 1.6;
              ctx.beginPath();
              ctx.arc(head.x, head.y, opts.isMini ? (isP3 ? 4.8 : 4.3) : (isP3 ? 6.5 : 5.8), 0, Math.PI * 2);
              ctx.fill();
              ctx.stroke();
            }

            const showLabel =
              isFocus ||
              isP3 ||
              isP2 ||
              (isP1 && (rrgEngine.universe === 'sm_active' || rrgEngine.universe === 'sm_p1')) ||
              opts.labelMode === 'all' ||
              (opts.labelMode === 'top' && (node.topMover || node.kind === 'cap'));

            if (showLabel) {
              ctx.font = node.kind === 'cap'
                ? (opts.isMini ? '700 8.5px JetBrains Mono, monospace' : '700 10px JetBrains Mono, monospace')
                : (opts.isMini ? '600 8.5px Plus Jakarta Sans, sans-serif' : '600 10px JetBrains Mono, monospace');
              const text = (isP3 ? '★ ' : (isP2 ? '◈ ' : (isP1 ? '◎ ' : ''))) + node.short;
              const tw = ctx.measureText(text).width + 8;
              const th = 15;

              const offsets = [
                { dx: 11, dy: -7 }, { dx: 11, dy: 9 },
                { dx: -tw - 11, dy: -7 }, { dx: -tw - 11, dy: 9 },
                { dx: -tw / 2, dy: -22 }, { dx: -tw / 2, dy: 14 },
                { dx: 15, dy: -22 }, { dx: -tw - 15, dy: 22 }
              ];

              let bestBox = null;
              for (const off of offsets) {
                const bx = Math.max(6, Math.min(w - tw - 6, head.x + off.dx));
                const by = Math.max(22, Math.min(h - th - 18, head.y + off.dy));
                const box = { x: bx, y: by, w: tw, h: th };
                const overlaps = placedLabels.some(p =>
                  box.x < p.x + p.w + 3 && box.x + box.w + 3 > p.x &&
                  box.y < p.y + p.h + 2 && box.y + box.h + 2 > p.y
                );
                if (!overlaps) { bestBox = box; break; }
              }
              if (!bestBox) {
                const bx = Math.max(6, Math.min(w - tw - 6, head.x + 11));
                let by = Math.max(22, Math.min(h - th - 18, head.y - 7));
                while (placedLabels.some(p => Math.abs(p.x - bx) < tw && Math.abs(p.y - by) < th + 2) && by < h - 22) {
                  by += th + 2;
                }
                bestBox = { x: bx, y: by, w: tw, h: th };
              }
              placedLabels.push(bestBox);

              const anchorX = bestBox.x > head.x ? bestBox.x : bestBox.x + bestBox.w;
              const anchorY = bestBox.y + bestBox.h / 2;
              if (Math.hypot(anchorX - head.x, anchorY - head.y) > 13) {
                ctx.strokeStyle = isFocus ? 'rgba(0,212,255,0.75)' : 'rgba(140,153,173,0.45)';
                ctx.lineWidth = 0.9;
                ctx.beginPath();
                ctx.moveTo(head.x, head.y);
                ctx.lineTo(anchorX, anchorY);
                ctx.stroke();
              }

              ctx.fillStyle = isFocus
                ? 'rgba(0, 212, 255, 0.22)'
                : (isP3 ? 'rgba(232, 121, 249, 0.22)' : (isP2 ? 'rgba(168, 85, 247, 0.18)' : (isP1 ? 'rgba(56, 189, 248, 0.14)' : 'rgba(9, 13, 20, 0.86)')));
              ctx.strokeStyle = isFocus
                ? '#00d4ff'
                : (isP3 ? '#e879f9' : (isP2 ? '#a855f7' : (isP1 ? '#38bdf8' : 'rgba(30, 41, 59, 0.95)')));
              ctx.lineWidth = isP3 ? 1.6 : (isP2 ? 1.3 : (isP1 ? 1.15 : 1));
              ctx.beginPath();
              if (typeof ctx.roundRect === 'function') ctx.roundRect(bestBox.x, bestBox.y, bestBox.w, bestBox.h, 3);
              else ctx.rect(bestBox.x, bestBox.y, bestBox.w, bestBox.h);
              ctx.fill();
              ctx.stroke();

              ctx.fillStyle = node.kind === 'cap' ? '#00d4ff' : (isP3 ? '#fdf4ff' : (isP2 ? '#f3e8ff' : (isP1 ? '#bae6fd' : '#f1f5f9')));
              ctx.textAlign = 'left';
              ctx.fillText(text, bestBox.x + 4, bestBox.y + 11);
            }

            ctx.restore();
          });

          if (!opts.isMini) rrgEngine.screenNodes = hitList;
          else rrgEngine.miniScreenNodes = hitList;
        },

        hitTest: (canvas, e) => {
          const rect = canvas.getBoundingClientRect();
          const mx = (e.clientX - rect.left) * (canvas.width / rect.width);
          const my = (e.clientY - rect.top) * (canvas.height / rect.height);
          const pool = canvas.id === 'sr-f1-rrg-canvas' ? (rrgEngine.miniScreenNodes || []) : (rrgEngine.screenNodes || []);
          for (let i = pool.length - 1; i >= 0; i--) {
            const item = pool[i];
            if (Math.hypot(mx - item.hx, my - item.hy) < 14) return item;
          }
          return null;
        },

        updateTooltip: (hit, e) => {
          const tip = document.getElementById('sr-hud-tip');
          if (!hit) { tip.style.display = 'none'; return; }
          const { node, rawHead } = hit;
          tip.style.display = 'block';
          tip.style.left = Math.min(window.innerWidth - 280, e.clientX + 14) + 'px';
          tip.style.top = Math.min(window.innerHeight - 210, e.clientY + 14) + 'px';

          if (rrgEngine.mode === 'macro') {
            const peTier = node.preExplodeTier || 'NEUTRAL';
            const peCol = peTier === 'PHASE_3' ? '#e879f9' : (peTier === 'PHASE_2' ? '#a855f7' : (peTier === 'PHASE_1' ? '#38bdf8' : (peTier === 'EXTENDED' ? '#ffb300' : '#8c99ad')));
            const peBadge = peTier === 'PHASE_3'
              ? `★ P3: Markup Ready (${node.preExplodeScore}/100)`
              : (peTier === 'PHASE_2' ? `◈ P2: Supply Absorption (${node.preExplodeScore}/100)`
              : (peTier === 'PHASE_1' ? `◎ P1: Early Base (${node.preExplodeScore}/100)`
              : (peTier === 'EXTENDED' ? `Late Markup / Extended (${node.preExplodeScore || 0}/100)` : `Low Sponsorship (${node.preExplodeScore || 0}/100)`)));
            const reasonsStr = (node.preExplodeReasons || []).join(' • ');
            tip.innerHTML = `
              <div style="color:${node.kind === 'cap' ? '#ffb300' : '#00d4ff'}; font-weight:700; border-bottom:1px solid #1d2738; padding-bottom:4px; margin-bottom:5px;">
                ${node.kind === 'cap' ? '◆ CAP BENCHMARK: ' : '● NSE SECTOR: '}${node.group}
              </div>
              <div style="display:flex; justify-content:space-between;"><span class="sr-muted">JdK RS-RATIO / MOM:</span><span>${(100 + rawHead.x).toFixed(2)} / ${(100 + rawHead.y).toFixed(2)}</span></div>
              <div style="display:flex; justify-content:space-between;"><span class="sr-muted">QUADRANT / HEADING:</span><span style="color:${quadColor(node.quadrant)}; font-weight:700;">${node.quadrant} (${node.heading})</span></div>
              <div style="display:flex; justify-content:space-between; gap:8px;"><span class="sr-muted">SMART MONEY PHASE:</span><span style="color:${peCol}; font-weight:700;">${peBadge}</span></div>
              ${reasonsStr ? `<div class="sr-muted" style="font-size:9.5px; margin-top:2px;">BBW ${node.bbwPct ?? '--'}% • ATR ${node.atrDecay ?? '--'}x • ${reasonsStr}</div>` : ''}
              <div style="display:flex; justify-content:space-between;"><span class="sr-muted">1D / 1M RETURN:</span><span class="${node.chg >= 0 ? 'sr-pos' : 'sr-neg'}">${node.chg > 0 ? '+' : ''}${node.chg.toFixed(2)}% / ${node.m1 > 0 ? '+' : ''}${node.m1.toFixed(1)}%</span></div>
              <div style="display:flex; justify-content:space-between; margin-top:4px; padding-top:4px; border-top:1px solid #1d2738;"><span class="sr-muted">&gt;50DMA / &gt;200DMA:</span><span>${node.pctAbove50 ?? '--'}% / ${node.pctAbove200 ?? '--'}%</span></div>
              <div style="display:flex; justify-content:space-between;"><span class="sr-muted">SCANNER SIGNALS:</span><span>Track A: ${node.trackACount || 0} | Track B: ${node.trackBCount || 0}</span></div>
              <div style="margin-top:5px; color:#00d4ff; font-size:10px;">▶ Click node to drill into Constituent Stock RRG</div>
            `;
          } else {
            const stTier = node.preExplodeTier || 'NEUTRAL';
            const stCol = stTier === 'PHASE_3' ? '#e879f9' : (stTier === 'PHASE_2' ? '#a855f7' : (stTier === 'PHASE_1' ? '#38bdf8' : (stTier === 'EXTENDED' ? '#ffb300' : '#8c99ad')));
            const stBadge = stTier === 'PHASE_3' ? `★ P3: Markup Ready (${node.preExplodeScore})`
              : (stTier === 'PHASE_2' ? `◈ P2: Absorption (${node.preExplodeScore})`
              : (stTier === 'PHASE_1' ? `◎ P1: Early Base (${node.preExplodeScore})`
              : (stTier === 'EXTENDED' ? `EXTENDED (${node.preExplodeScore || 0})` : `Neutral (${node.preExplodeScore || 0})`)));
            const fvLine = node.fairValue
              ? `<div style="display:flex; justify-content:space-between;"><span class="sr-muted">CMP → FAIR VALUE:</span><span>₹${node.price.toFixed(1)} → <strong class="sr-pos">₹${node.fairValue}</strong></span></div>`
              : `<div style="display:flex; justify-content:space-between;"><span class="sr-muted">1M / 3M RETURN:</span><span class="${(node.m3 || 0) >= 0 ? 'sr-pos' : 'sr-neg'}">${(node.m1 || 0) > 0 ? '+' : ''}${(node.m1 || 0).toFixed(1)}% / ${(node.m3 || 0) > 0 ? '+' : ''}${(node.m3 || 0).toFixed(1)}%</span></div>`;
            tip.innerHTML = `
              <div style="color:#00d4ff; font-weight:700; border-bottom:1px solid #1d2738; padding-bottom:4px; margin-bottom:5px;">
                ${node.ticker} — ${node.name} ${node.signalTag ? `[${node.signalTag}]` : ''}
              </div>
              <div style="display:flex; justify-content:space-between;"><span class="sr-muted">JdK RS-RATIO / MOM:</span><span>${(100 + rawHead.x).toFixed(2)} / ${(100 + rawHead.y).toFixed(2)}</span></div>
              <div style="display:flex; justify-content:space-between;"><span class="sr-muted">RRG QUADRANT:</span><span style="color:${quadColor(node.quadrant)}; font-weight:700;">${node.quadrant} (${node.heading})</span></div>
              <div style="display:flex; justify-content:space-between; gap:8px;"><span class="sr-muted">STOCK SM PHASE:</span><span style="color:${stCol}; font-weight:700;">${stBadge}</span></div>
              ${node.volDryRatio !== undefined ? `<div class="sr-muted" style="font-size:9.5px; margin-top:2px;">BBW ${node.bbwPct ?? '--'}% • VolDry ${node.volDryRatio}x • Accum ${node.upDownVol ?? '--'}x • αSec1W ${(node.alphaSec1W || 0) > 0 ? '+' : ''}${node.alphaSec1W || 0}%</div>` : ''}
              ${fvLine}
              <div style="display:flex; justify-content:space-between;"><span class="sr-muted">20-DMA / ATR(14):</span><span>₹${node.dma20 || '--'} / ₹${node.atr14 || '--'}</span></div>
              <div style="margin-top:5px; color:#00d4ff; font-size:10px;">▶ Click stock for Swing/Core Audit &amp; Trade Plan</div>
            `;
          }
        },

        highlightFromDock: (id) => {
          rrgEngine.highlightedId = id;
          rrgEngine.drawCanvasOnly();
        },

        syncDockHighlight: () => {
          const active = rrgEngine.hoveredId || rrgEngine.highlightedId;
          document.querySelectorAll('#view-sector .sr-dock-card').forEach(el => {
            el.classList.toggle('highlighted', el.dataset.id === active);
          });
        },

        renderRightDock: () => {
          const title = document.getElementById('sr-dock-title');
          const sub = document.getElementById('sr-dock-subtitle');
          const ctxBar = document.getElementById('sr-dock-context-bar');
          const listEl = document.getElementById('sr-rrg-right-list');

          if (rrgEngine.mode === 'macro') {
            title.textContent = 'SECTOR & CAP ROTATION DIRECTORY';
            sub.textContent = 'Hover to isolate • Click to drill';
            ctxBar.style.display = 'none';

            const vis = rrgEngine.getActiveList();
            const caps = vis.filter(n => n.kind === 'cap');
            const secs = vis.filter(n => n.kind === 'sector');

            let html = '';
            if (caps.length) {
              html += `<div class="sr-dock-hdr"><span>◆ Market Cap Indices (${caps.length})</span><span>1D / Breadth</span></div>`;
              html += caps.map(n => rrgEngine.macroDockCard(n)).join('');
            }
            if (secs.length) {
              html += `<div class="sr-dock-hdr"><span>● NSE Sectors (${secs.length})</span><span>1D / Breadth</span></div>`;
              html += secs.map(n => rrgEngine.macroDockCard(n)).join('');
            }
            listEl.innerHTML = html;
          } else {
            const p = rrgEngine.drilledParent;
            const fltStock = rrgEngine.stockPhaseFilter || 'all';
            title.textContent = `CONSTITUENTS & 3-PHASE SMART MONEY — ${p.short}`;
            sub.textContent = 'Filter or click stock for Trade Plan & Audit';
            ctxBar.style.display = 'block';
            ctxBar.innerHTML = `
              <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px;">
                <span>&gt;50D: <strong>${p.pctAbove50 ?? '--'}%</strong> | A:<strong class="sr-pos">${p.trackACount || 0}</strong> B:<strong class="sr-vio">${p.trackBCount || 0}</strong></span>
                <div style="display:flex; gap:4px; flex-wrap:wrap;">
                  <button class="sr-btn ${fltStock === 'all' ? 'active' : ''}" style="padding:2px 6px; font-size:9.5px;" onclick="SR.rrgEngine.setStockPhaseFilter('all')">All (${rrgEngine.stockNodes.length})</button>
                  <button class="sr-btn ${fltStock === 'PHASE_3' ? 'active' : ''}" style="padding:2px 6px; font-size:9.5px; color:#f5d0fe;" onclick="SR.rrgEngine.setStockPhaseFilter('PHASE_3')">★ P3</button>
                  <button class="sr-btn ${fltStock === 'PHASE_2' ? 'active' : ''}" style="padding:2px 6px; font-size:9.5px; color:#e9d5ff;" onclick="SR.rrgEngine.setStockPhaseFilter('PHASE_2')">◈ P2</button>
                  <button class="sr-btn ${fltStock === 'PHASE_1' ? 'active' : ''}" style="padding:2px 6px; font-size:9.5px; color:#bae6fd;" onclick="SR.rrgEngine.setStockPhaseFilter('PHASE_1')">◎ P1</button>
                </div>
              </div>
            `;

            const filtered = fltStock === 'all'
              ? rrgEngine.stockNodes
              : rrgEngine.stockNodes.filter(s => (s.preExplodeTier || 'NEUTRAL') === fltStock);
            const tierOrder = { PHASE_3: 3, PHASE_2: 2, PHASE_1: 1, NEUTRAL: 0, EXTENDED: -1 };
            const sorted = [...filtered].sort((a, b) =>
              ((tierOrder[b.preExplodeTier] || 0) - (tierOrder[a.preExplodeTier] || 0)) ||
              ((b.preExplodeScore || 0) - (a.preExplodeScore || 0)) ||
              ((b.m3 || 0) - (a.m3 || 0))
            );
            const maxMetric = Math.max(...sorted.map(s => Math.abs(s.m3 || s.chg || 1)), 1);

            listEl.innerHTML = sorted.length ? sorted.map(s => {
              const m3 = s.m3 ?? 0;
              const barW = Math.min(100, Math.round((Math.abs(m3) / maxMetric) * 100));
              const safeTk = ui.escAttr(s.ticker);
              const peTier = s.preExplodeTier || 'NEUTRAL';
              const dockCls = peTier === 'PHASE_3' ? 'sr-dock-p3' : (peTier === 'PHASE_2' ? 'sr-dock-p2' : (peTier === 'PHASE_1' ? 'sr-dock-p1' : ''));
              const pePill = peTier === 'PHASE_3'
                ? `<span class="sr-pill pill-p3" style="font-size:8.5px;">★ P3 · ${s.preExplodeScore}</span>`
                : (peTier === 'PHASE_2' ? `<span class="sr-pill pill-p2" style="font-size:8.5px;">◈ P2 · ${s.preExplodeScore}</span>`
                : (peTier === 'PHASE_1' ? `<span class="sr-pill pill-p1" style="font-size:8.5px;">◎ P1 · ${s.preExplodeScore}</span>`
                : (peTier === 'EXTENDED' ? `<span class="sr-pill pill-amber" style="font-size:8.5px;">EXT</span>` : '')));
              const confBadge = s.confluence === 'DUAL_CONFLUENCE'
                ? `<span class="sr-pill pill-emerald" style="font-size:8.5px;">🔥 CONFLUENCE</span>`
                : '';
              const sigBadge = s.signalTag ? `<span class="sr-pill ${s.signalTag === 'TRACK A' ? 'pill-emerald' : 'pill-violet'}" style="font-size:8.5px;">${s.signalTag}</span>` : '';
              const extraLine = s.fairValue
                ? `<span>FV: <strong class="sr-pos">₹${s.fairValue}</strong> | VolDry ${s.volDryRatio ?? '--'}x | αSec <strong class="${(s.alphaSec1M || 0) >= 0 ? 'sr-pos' : 'sr-neg'}">${(s.alphaSec1M || 0) > 0 ? '+' : ''}${s.alphaSec1M || 0}%</strong></span>`
                : `<span>BBW ${s.bbwPct ?? '--'}% | VolDry ${s.volDryRatio ?? '--'}x | Accum ${s.upDownVol ?? '--'}x</span>`;
              return `
                <div class="sr-dock-card ${dockCls}" data-id="${safeTk}"
                     onmouseenter="SR.rrgEngine.highlightFromDock('${safeTk}')"
                     onmouseleave="SR.rrgEngine.highlightFromDock(null)"
                     onclick="SR.inspectorModal.open('${safeTk}', '${ui.escAttr(p.id)}')">
                  <div style="display:flex; justify-content:space-between; align-items:center; gap:4px; flex-wrap:wrap;">
                    <div style="display:flex; align-items:center; gap:4px; flex-wrap:wrap;">
                      <span class="sr-mono sr-bold sr-info" style="font-size:12px;">${s.ticker}</span>
                      <span class="sr-muted" style="font-size:10.5px;">₹${Number(s.price || 0).toFixed(1)}</span>
                      ${pePill} ${confBadge} ${sigBadge}
                    </div>
                    <span class="sr-pill ${quadPill(s.quadrant)}" style="font-size:9.5px;">${s.quadrant} (${s.heading})</span>
                  </div>
                  <div class="sr-flow-track">
                    <div class="${m3 >= 0 ? 'sr-flow-pos' : 'sr-flow-neg'}" style="width:${barW}%"></div>
                  </div>
                  <div class="sr-mono sr-muted" style="display:flex; justify-content:space-between; font-size:10px; margin-top:5px;">
                    <span>1D <strong class="${s.chg >= 0 ? 'sr-pos' : 'sr-neg'}">${s.chg > 0 ? '+' : ''}${Number(s.chg || 0).toFixed(2)}%</strong> | 1M <strong class="${(s.m1 || 0) >= 0 ? 'sr-pos' : 'sr-neg'}">${(s.m1 || 0) > 0 ? '+' : ''}${Number(s.m1 || 0).toFixed(1)}%</strong> | 3M <strong class="${m3 >= 0 ? 'sr-pos' : 'sr-neg'}">${m3 > 0 ? '+' : ''}${Number(m3).toFixed(1)}%</strong></span>
                  </div>
                  <div class="sr-mono" style="display:flex; justify-content:space-between; font-size:10px; margin-top:4px; padding-top:4px; border-top:1px solid #182130;">
                    ${extraLine}
                    <span class="sr-info">Plan →</span>
                  </div>
                </div>
              `;
            }).join('') : '<div class="sr-muted sr-mono" style="padding:14px; font-size:11px;">No constituent stocks match this phase filter inside this sector.</div>';
          }
        },

        macroDockCard: (n) => {
          const safeId = ui.escAttr(n.id);
          const peTier = n.preExplodeTier || 'NEUTRAL';
          const isP3 = peTier === 'PHASE_3';
          const isP2 = peTier === 'PHASE_2';
          const isP1 = peTier === 'PHASE_1';
          const dockCls = isP3 ? 'sr-dock-p3' : (isP2 ? 'sr-dock-p2' : (isP1 ? 'sr-dock-p1' : ''));
          const pePill = isP3
            ? `<span class="sr-pill pill-p3" style="font-size:9px;">★ P3 · ${n.preExplodeScore}</span>`
            : (isP2 ? `<span class="sr-pill pill-p2" style="font-size:9px;">◈ P2 · ${n.preExplodeScore}</span>`
            : (isP1 ? `<span class="sr-pill pill-p1" style="font-size:9px;">◎ P1 · ${n.preExplodeScore}</span>` : ''));
          const sigTxt = (n.trackACount || n.trackBCount)
            ? ` • <span class="sr-pos">A:${n.trackACount || 0}</span>/<span class="sr-vio">B:${n.trackBCount || 0}</span>`
            : '';
          const bbwTxt = (n.bbwPct !== undefined) ? ` • BBW ${Math.round(n.bbwPct)}%` : '';
          return `
            <div class="sr-dock-card ${dockCls}" data-id="${safeId}"
                 onmouseenter="SR.rrgEngine.highlightFromDock('${safeId}')"
                 onmouseleave="SR.rrgEngine.highlightFromDock(null)"
                 onclick="SR.rrgEngine.drillIntoNode('${safeId}')">
              <div style="display:flex; justify-content:space-between; align-items:center; gap:5px;">
                <span class="sr-bold" style="font-size:11.5px; color:${n.kind === 'cap' ? '#00d4ff' : (isP3 ? '#f5d0fe' : '#e8eef5')};">
                  ${n.kind === 'cap' ? '◆' : '●'} ${n.group} ${pePill}
                </span>
                <span class="sr-pill ${quadPill(n.quadrant)}" style="font-size:9.5px;">${n.quadrant} (${n.heading})</span>
              </div>
              <div class="sr-mono sr-muted" style="display:flex; justify-content:space-between; font-size:10px; margin-top:4px;">
                <span>1D <strong class="${n.chg >= 0 ? 'sr-pos' : 'sr-neg'}">${n.chg > 0 ? '+' : ''}${n.chg.toFixed(2)}%</strong> | 1M <strong class="${n.m1 >= 0 ? 'sr-pos' : 'sr-neg'}">${n.m1 > 0 ? '+' : ''}${n.m1.toFixed(1)}%</strong></span>
                <span>&gt;50D <strong>${n.pctAbove50 ?? '--'}%</strong>${bbwTxt}${sigTxt}</span>
              </div>
            </div>
          `;
        }
      };

      const heatmapEngine = {
        metric: 'abs',
        sortCol: 'chg',
        sortDir: -1,

        setMetric: (m) => {
          heatmapEngine.metric = m;
          document.getElementById('sr-hm-btn-abs').classList.toggle('active', m === 'abs');
          document.getElementById('sr-hm-btn-alpha').classList.toggle('active', m === 'alpha');
          heatmapEngine.render();
        },

        sortBy: (col) => {
          if (heatmapEngine.sortCol === col) heatmapEngine.sortDir *= -1;
          else { heatmapEngine.sortCol = col; heatmapEngine.sortDir = col === 'group' ? 1 : -1; }
          heatmapEngine.render();
        },

        tint: (v) => {
          if (v > 0) return `background:rgba(0,230,118,${Math.min(0.28, 0.04 + Math.abs(v) * 0.012).toFixed(2)});`;
          if (v < 0) return `background:rgba(255,59,92,${Math.min(0.28, 0.04 + Math.abs(v) * 0.012).toFixed(2)});`;
          return '';
        },

        render: () => {
          const flt = document.getElementById('sr-hm-filter-type').value;
          const isAlp = heatmapEngine.metric === 'alpha';
          const nifty50 = rrgEngine.macroNodes.find(n => n.id === 'NIFTY_50');
          const b = nifty50
            ? { d1: nifty50.chg, w1: nifty50.w1, m1: nifty50.m1, m3: nifty50.m3, y1: nifty50.y1 }
            : { d1: 0, w1: 0, m1: 0, m3: 0, y1: 0 };

          const alphaBtn = document.getElementById('sr-hm-btn-alpha');
          if (alphaBtn) alphaBtn.textContent = `Alpha vs NIFTY 50 (${b.d1 > 0 ? '+' : ''}${b.d1.toFixed(2)}%)`;

          let rows = rrgEngine.macroNodes.filter(n => {
            if (flt === 'all') return true;
            if (flt === 'sm_active') return n.preExplodeTier === 'PHASE_3' || n.preExplodeTier === 'PHASE_2' || n.preExplodeTier === 'PHASE_1';
            if (flt === 'sm_p3') return n.preExplodeTier === 'PHASE_3';
            return n.kind === flt;
          }).map(n => ({
            ...n,
            v1d: isAlp ? +(n.chg - b.d1).toFixed(2) : n.chg,
            v1w: isAlp ? +(n.w1 - b.w1).toFixed(2) : n.w1,
            v1m: isAlp ? +(n.m1 - b.m1).toFixed(2) : n.m1,
            v3m: isAlp ? +(n.m3 - b.m3).toFixed(2) : n.m3,
            v1y: isAlp ? +(n.y1 - b.y1).toFixed(2) : n.y1
          }));

          rows.sort((a, b2) => {
            const c = heatmapEngine.sortCol;
            if (c === 'group') return a.group.localeCompare(b2.group) * heatmapEngine.sortDir;
            return ((a[c] || 0) - (b2[c] || 0)) * heatmapEngine.sortDir;
          });

          const renderSMPhaseCell = (r) => {
            const tier = r.preExplodeTier || 'NEUTRAL';
            const sc = r.preExplodeScore || 0;
            const reasons = ui.escAttr((r.preExplodeReasons || []).join(' • ') || `BBW ${r.bbwPct ?? '--'}%`);
            if (tier === 'PHASE_3') return `<span class="sr-pill pill-p3" title="${reasons}">★ P3 · MARKUP (${sc})</span>`;
            if (tier === 'PHASE_2') return `<span class="sr-pill pill-p2" title="${reasons}">◈ P2 · ABSORP (${sc})</span>`;
            if (tier === 'PHASE_1') return `<span class="sr-pill pill-p1" title="${reasons}">◎ P1 · EARLY BASE (${sc})</span>`;
            if (tier === 'EXTENDED') return `<span class="sr-pill pill-amber" title="${reasons}">EXTENDED (${sc})</span>`;
            return `<span class="sr-muted sr-mono" style="font-size:10px;" title="${reasons}">${sc}</span>`;
          };

          document.getElementById('sr-heatmap-table-wrap').innerHTML = `
            <table class="sr-table">
              <thead>
                <tr>
                  <th onclick="SR.heatmapEngine.sortBy('group')">Sector / Market Cap Index ⇅</th>
                  <th>Category</th>
                  <th>RRG Quadrant</th>
                  <th class="sr-num" onclick="SR.heatmapEngine.sortBy('preExplodeScore')">SM Phase ⇅</th>
                  <th>Astro Ruler</th>
                  <th class="sr-num" onclick="SR.heatmapEngine.sortBy('v1d')">1D ⇅</th>
                  <th class="sr-num" onclick="SR.heatmapEngine.sortBy('v1w')">1W ⇅</th>
                  <th class="sr-num" onclick="SR.heatmapEngine.sortBy('v1m')">1M ⇅</th>
                  <th class="sr-num" onclick="SR.heatmapEngine.sortBy('v3m')">3M ⇅</th>
                  <th class="sr-num" onclick="SR.heatmapEngine.sortBy('v1y')">1Y ⇅</th>
                  <th class="sr-num" onclick="SR.heatmapEngine.sortBy('pctAbove50')">&gt;50DMA ⇅</th>
                  <th class="sr-num" onclick="SR.heatmapEngine.sortBy('pctAbove200')">&gt;200DMA ⇅</th>
                  <th class="sr-num">Track A / B</th>
                </tr>
              </thead>
              <tbody>
                ${rows.map(r => {
                  const rowCls = r.preExplodeTier === 'PHASE_3' ? 'sr-row-p3' : (r.preExplodeTier === 'PHASE_2' ? 'sr-row-p2' : (r.preExplodeTier === 'PHASE_1' ? 'sr-row-p1' : ''));
                  return `
                  <tr class="sr-row-click ${rowCls}" onclick="SR.app.drillSectorFromAnywhere('${ui.escAttr(r.id)}')">
                    <td>
                      <span class="sr-bold" style="color:${r.kind === 'cap' ? '#00d4ff' : (r.preExplodeTier === 'PHASE_3' ? '#f5d0fe' : '#e8eef5')};">${r.kind === 'cap' ? '◆ ' : '● '}${r.group}</span>
                      <div class="sr-muted" style="font-size:10px;">${r.desc} • ${r.source || ''}</div>
                    </td>
                    <td><span class="sr-pill ${r.kind === 'cap' ? 'pill-amber' : 'pill-neutral'}">${r.kind === 'cap' ? 'CAP INDEX' : 'SECTOR'}</span></td>
                    <td><span class="sr-pill ${quadPill(r.quadrant)}">${r.quadrant} (${r.heading})</span></td>
                    <td class="sr-num">${renderSMPhaseCell(r)}</td>
                    <td class="sr-mono sr-vio" style="font-size:10.5px;">${r.ruler}</td>
                    ${[r.v1d, r.v1w, r.v1m, r.v3m, r.v1y].map(v =>
                      `<td class="sr-num ${v >= 0 ? 'sr-pos' : 'sr-neg'}" style="${heatmapEngine.tint(v)}">${v > 0 ? '+' : ''}${v.toFixed(2)}%</td>`
                    ).join('')}
                    <td class="sr-num sr-mono">${r.pctAbove50 ?? '--'}%</td>
                    <td class="sr-num sr-mono">${r.pctAbove200 ?? '--'}%</td>
                    <td class="sr-num sr-mono"><span class="sr-pos">${r.trackACount || 0}A</span> / <span class="sr-vio">${r.trackBCount || 0}B</span></td>
                  </tr>
                `;
                }).join('')}
              </tbody>
            </table>
          `;
        }
      };

      const screenerEngine = {
        init: () => {
          const pool = getLiveScreenPool();
          const secs = [...new Set(pool.map(s => s.sector))].filter(Boolean).sort();
          document.getElementById('sr-f4-sec-flt').innerHTML = `<option value="ALL">All Sectors (${secs.length})</option>` +
            secs.map(s => `<option value="${ui.escAttr(s)}">${s}</option>`).join('');
          screenerEngine.render();
        },

        render: () => {
          const sec = document.getElementById('sr-f4-sec-flt').value;
          const verd = document.getElementById('sr-f4-verdict-flt').value;
          const sort = document.getElementById('sr-f4-sort').value;
          const q = document.getElementById('sr-f4-search').value.trim().toUpperCase();

          const basePool = getLiveScreenPool();
          let list = [...basePool];
          const getVerdict = (s) => (s.core && s.core.verdict) || 'UNVERIFIED';
          const getModel = (s) => (s.core && s.core.valModel) || s.fundReason || 'Pending Yahoo Q-Check';
          const getBase = (s) => (s.core && s.core.baseTarget != null) ? Number(s.core.baseTarget) : null;
          const getUp = (s) => (s.core && s.core.upsidePct != null) ? Number(s.core.upsidePct) : null;
          const getRoe = (s) => { const r = (s.core && s.core.roe !== '--') ? parseFloat(s.core.roe) : (s.roePct ?? -999); return isNaN(r) ? -999 : r; };
          const getPe = (s) => { const p = (s.core && s.core.pe !== '--') ? parseFloat(s.core.pe) : (s.peRatio ?? 999); return isNaN(p) ? 999 : p; };

          if (sec !== 'ALL') list = list.filter(s => s.sector === sec);
          if (verd !== 'ALL') list = list.filter(s => getVerdict(s) === verd);
          if (q) list = list.filter(s => s.ticker.includes(q) || (s.sector || '').toUpperCase().includes(q) || getModel(s).toUpperCase().includes(q));

          list.sort((a, b) => {
            if (sort === 'mos') return (getUp(b) ?? -999) - (getUp(a) ?? -999);
            if (sort === 'sm') return (b.stockScore || b.preExplodeScore || 0) - (a.stockScore || a.preExplodeScore || 0);
            if (sort === 'roe') return getRoe(b) - getRoe(a);
            if (sort === 'pe') return getPe(a) - getPe(b);
            return a.ticker.localeCompare(b.ticker);
          });

          document.getElementById('sr-f4-count').textContent = `${list.length} of ${basePool.length} Live Stocks`;
          document.getElementById('sr-f4-tbody').innerHTML = list.length ? list.map(s => {
            const cr = s.core || {};
            const baseVal = getBase(s);
            const up = getUp(s);
            const gann = gannSq9Ref(s.price || 1);
            const safeTk = ui.escAttr(s.ticker);
            const smScore = s.stockScore ?? s.preExplodeScore ?? 0;
            const smTier = s.stockTier || s.preExplodeTier || 'NEUTRAL';
            const verdict = getVerdict(s);
            const roeTxt = (cr.roe !== undefined && cr.roe !== '--') ? `${cr.roe}%` : (s.roePct != null ? `${s.roePct}%` : '--');
            const peTxt = (cr.pe !== undefined && cr.pe !== '--') ? `${cr.pe}x` : ((cr.isBfsi && cr.pb !== undefined && cr.pb !== '--') ? `P/B ${cr.pb}x` : '--');
            const pegSub = (cr.peg !== undefined && cr.peg !== '--') ? `<div class="sr-muted" style="font-size:9px;">PEG ${cr.peg}x</div>` : '';
            const deTxt = cr.isBfsi ? 'N/A (BFSI)' : ((cr.de !== undefined && cr.de !== '--') ? `${cr.de}` : '--');
            const delivSub = (s.deliv && s.deliv.pct != null) ? `<div class="sr-muted" style="font-size:9px;">Deliv ${s.deliv.pct}%${(s.inst && s.inst.mfPct != null) ? ` · MF ${s.inst.mfPct}%` : ''}</div>` : '';
            const baseTxt = baseVal !== null ? `₹${Math.round(baseVal).toLocaleString('en-IN')}` : '<span class="sr-muted">Unverified</span>';
            const upTxt = up !== null ? `${up > 0 ? '+' : ''}${up.toFixed(1)}%` : '<span class="sr-muted">--</span>';
            return `
              <tr class="sr-row-click" onclick="SR.inspectorModal.open('${safeTk}')">
                <td>
                  <span class="sr-ticker-btn">${s.ticker}</span>
                  <div class="sr-muted" style="font-size:10px;">${s.sector} • ${smTier}</div>
                </td>
                <td><span class="sr-pill pill-neutral">${getModel(s)}</span></td>
                <td class="sr-num sr-bold">₹${Number(s.price || 0).toFixed(2)}</td>
                <td class="sr-num sr-bold sr-info">${peTxt}${pegSub}</td>
                <td class="sr-num sr-muted">${deTxt}</td>
                <td class="sr-num sr-bold">${smScore}</td>
                <td class="sr-num sr-neg">₹${cr.structSl || Math.round((s.dma150 || s.price * 0.9))}</td>
                <td class="sr-num sr-mono">${roeTxt}</td>
                <td class="sr-num sr-pos sr-bold">${baseTxt}</td>
                <td class="sr-num sr-bold ${up === null ? 'sr-muted' : (up >= 0 ? 'sr-pos' : 'sr-neg')}">${upTxt}</td>
                <td><span class="sr-pill ${verdictPill(verdict)}">${verdict}</span></td>
                <td><span class="sr-pill ${s.qualifiesCore ? 'pill-emerald' : 'pill-neutral'}" style="font-size:9.5px;">${s.qualifiesCore ? 'ROE ≥12% PASS' : (verdict === 'UNVERIFIED' ? 'UNVERIFIED' : 'WATCH')}</span>${delivSub}</td>
                <td><span class="sr-gann-pill">90°: ₹${Math.round(gann.r90)} | 180°: ₹${Math.round(gann.r180)}</span></td>
              </tr>
            `;
          }).join('') : '<tr><td colspan="13" class="sr-muted">No matching live stocks in screener.</td></tr>';
        }
      };

      const execEngine = {
        bucket: 'confirm_swing',
        capital: TRADE_PLAN_DB.capital || 1000000,
        riskPct: TRADE_PLAN_DB.risk_pct || 0.75,
        gttPct: (TRADE_PLAN_DB.regime && TRADE_PLAN_DB.regime.gtt_cash_reserve_pct ? TRADE_PLAN_DB.regime.gtt_cash_reserve_pct : 25) / 100,
        showFormulas: true,
        customTicker: null,
        ledgerFilter: 'open',
        excludeSplitAnomaly: false,

        setLedgerFilter: (f) => {
          execEngine.ledgerFilter = f;
          execEngine.render();
        },

        toggleSplitAnomaly: () => {
          execEngine.excludeSplitAnomaly = !execEngine.excludeSplitAnomaly;
          execEngine.render();
        },

        toggleFormulaDrawer: () => {
          execEngine.showFormulas = !execEngine.showFormulas;
          document.getElementById('sr-f5-formula-drawer').style.display = execEngine.showFormulas ? 'block' : 'none';
          document.getElementById('sr-btn-toggle-formulas').textContent = execEngine.showFormulas ? 'Hide Formula Cards' : 'Show Formula Cards';
        },

        setBucket: (b) => {
          execEngine.bucket = b;
          execEngine.customTicker = null;
          ['confirm_swing', 'confirm_core', 'common_dual', 'watchlist', 'open_ledger'].forEach(k => {
            const btn = document.getElementById(`sr-bkt-${k}`);
            if (btn) btn.classList.toggle('active', k === b);
          });
          execEngine.render();
        },

        updateCap: (v) => {
          execEngine.capital = Math.max(50000, parseFloat(v) || 1000000);
          execEngine.render();
        },

        updateRisk: (v) => {
          execEngine.riskPct = Math.max(0.25, Math.min(2.5, parseFloat(v) || 0.75));
          execEngine.render();
        },

        updateGtt: (pct) => {
          execEngine.gttPct = parseInt(pct, 10) / 100;
          document.getElementById('sr-exec-gtt-lbl').textContent = `${pct}%`;
          execEngine.updateSummary(execEngine.getStocks());
        },

        lookupTicker: () => {
          const inp = document.getElementById('sr-exec-stock-lookup');
          const raw = (inp ? inp.value : '').trim().toUpperCase().replace('.NS', '');
          if (!raw) return;
          const tkt = UNIVERSE_LOOKUP[raw] || Object.values(UNIVERSE_LOOKUP).find(x => x.ticker.includes(raw));
          if (tkt) {
            execEngine.customTicker = tkt.ticker;
            inspectorModal.open(tkt.ticker);
            return;
          }
          app.quickJump(raw);
        },

        phaseBadgeHtml: (tier, sc) => {
          if (tier === 'PHASE_3') return `<span class="sr-pill pill-p3">★ P3 (${sc || 0})</span>`;
          if (tier === 'PHASE_2') return `<span class="sr-pill pill-p2">◈ P2 (${sc || 0})</span>`;
          if (tier === 'PHASE_1') return `<span class="sr-pill pill-p1">◎ P1 (${sc || 0})</span>`;
          if (tier === 'EXTENDED') return `<span class="sr-pill pill-amber">EXTENDED</span>`;
          return `<span class="sr-pill pill-neutral">${sc || 0}</span>`;
        },

        sizeLiveSwing: (t) => {
          const sw = t.swing || {};
          const reg = TRADE_PLAN_DB.regime || {};
          const swingCap = execEngine.capital * ((reg.swing_budget_pct || 45) / 100);
          const slotCap = Math.max(50000, swingCap / 6);
          const mult = t.sizeMult || 1.0;
          const riskBudget = execEngine.capital * (execEngine.riskPct / 100) * mult;
          const rShare = Math.max(0.05, sw.riskPerShare || 1);
          const ePx = Math.max(1, sw.entryRef || t.price || 1);
          const sh = Math.max(0, Math.min(Math.floor(riskBudget / rShare), Math.floor((slotCap * mult) / ePx)));
          // 40% Pilot / 45% +1R EMA-Retest / 15% Sector RS > 100
          const t1 = Math.round(sh * 0.40);
          const t2 = Math.round(sh * 0.45);
          const t3 = Math.max(0, sh - t1 - t2);
          return {
            shares: sh,
            t1Sh: t1,
            t2Sh: t2,
            t3Sh: t3,
            allocInr: Math.round(sh * ePx),
            maxRiskInr: Math.round(sh * rShare)
          };
        },

        sizeLiveCore: (t) => {
          const reg = TRADE_PLAN_DB.regime || {};
          const coreCap = execEngine.capital * ((reg.core_budget_pct || 55) / 100);
          const slotCap = Math.max(50000, coreCap / 8);
          const px = Math.max(1, t.price || 1);
          const sh = Math.max(0, Math.floor(slotCap / px));
          const sh1 = Math.round(sh * 0.40);
          const sh2 = Math.round(sh * 0.35);
          return {
            shares: sh,
            sh1, sh2, sh3: Math.max(0, sh - sh1 - sh2),
            allocInr: Math.round(sh * px)
          };
        },

        renderRegimeStrip: () => {
          const strip = document.getElementById('sr-exec-regime-strip');
          if (!strip) return;
          if (!execEngine._gttSynced) {
            execEngine._gttSynced = true;
            const gVal = Math.round(execEngine.gttPct * 100);
            const sl = document.getElementById('sr-exec-gtt-slider');
            const lbl = document.getElementById('sr-exec-gtt-lbl');
            if (sl) sl.value = gVal;
            if (lbl) lbl.textContent = `${gVal}%`;
          }
          const reg = TRADE_PLAN_DB.regime || {};
          const aud = TRADE_PLAN_DB.portfolio_audit || {};
          const heat = aud.open_heat_pct ?? 0;
          const maxH = reg.max_heat_pct ?? 4.5;
          const swCnt = (TRADE_PLAN_DB.confirm_swing || TRADE_PLAN_DB.swing_queue || []).length;
          const crCnt = (TRADE_PLAN_DB.confirm_core || TRADE_PLAN_DB.core_queue || []).length;
          const cmCnt = (TRADE_PLAN_DB.common_dual || []).length;
          const wtCnt = (TRADE_PLAN_DB.watchlist || []).length;
          const diffObj = TRADE_PLAN_DB.diff_summary || {};
          const chgCnt = diffObj.total_changes ?? 0;

          // Update dynamic button labels with counts
          const btnMap = {
            confirm_swing: `⚡ Confirm 1–2M (${swCnt})`,
            confirm_core: `🏛 Confirm 8–12M (${crCnt})`,
            common_dual: `🔥 Common in Both (${cmCnt})`,
            watchlist: `📋 Watchlist (${wtCnt})`,
            open_ledger: `🛡️ Open Ledger & Runners (${(aud.open_actions || []).length})`,
          };
          Object.keys(btnMap).forEach(k => {
            const b = document.getElementById(`sr-bkt-${k}`);
            if (b) b.textContent = btnMap[k];
          });

          const fRollReg = TRADE_PLAN_DB.fii_dii_rolling || LIVE_TAPE.fii_dii_rolling || null;
          const fRollSub = (fRollReg && fRollReg.net5dCr != null) ? ` • ${fRollReg.n5d}D Inst ${ui.fmtCr(fRollReg.net5dCr)}` : '';

          strip.innerHTML = `
            <div class="sr-kpi-card">
              <span class="sr-kpi-lbl">Market Regime</span>
              <span class="sr-kpi-val ${reg.regime === 'RISK_ON_EXPANSION' ? 'sr-pos' : (reg.regime === 'DEFENSIVE_PRESERVATION' ? 'sr-neg' : 'sr-warn')}">${reg.label || 'SELECTIVE ROTATION'}</span>
              <span class="sr-kpi-sub">${reg.breadth_pct ?? '--'}% Adv • VIX ${reg.vix ?? '--'} • ${chgCnt} Shifts${fRollSub}</span>
            </div>
            <div class="sr-kpi-card">
              <span class="sr-kpi-lbl">Horizon &amp; Overlap Funnel</span>
              <span class="sr-kpi-val sr-info">${cmCnt} Common Dual • ${swCnt} 1–2M • ${crCnt} 8–12M</span>
              <span class="sr-kpi-sub">Budget: ${reg.swing_budget_pct ?? 30}% Swing / ${reg.core_budget_pct ?? 70}% Core</span>
            </div>
            <div class="sr-kpi-card">
              <span class="sr-kpi-lbl">Portfolio Heat (Free-Roll = 0%)</span>
              <span class="sr-kpi-val ${heat >= maxH ? 'sr-neg' : 'sr-pos'}">${heat}% / ${maxH}% Cap</span>
              <span class="sr-kpi-sub">Active Swings: ${aud.active_swing_count ?? 0}/${aud.max_active_swings ?? 10} Slots</span>
            </div>
            <div class="sr-kpi-card">
              <span class="sr-kpi-lbl">Pyramid &amp; Runner Architecture</span>
              <span class="sr-kpi-val" style="color:#f5d0fe;">40 / 45 / 15</span>
              <span class="sr-kpi-sub">Exits: 40% T1 • 35% T2 • 25% 20-EMA Runner</span>
            </div>
          `;
        },

        getStocks: () => {
          if (execEngine.bucket === 'confirm_swing') return TRADE_PLAN_DB.confirm_swing || TRADE_PLAN_DB.swing_queue || [];
          if (execEngine.bucket === 'confirm_core') return TRADE_PLAN_DB.confirm_core || TRADE_PLAN_DB.core_queue || [];
          if (execEngine.bucket === 'common_dual') return TRADE_PLAN_DB.common_dual || [];
          if (execEngine.bucket === 'watchlist') return TRADE_PLAN_DB.watchlist || [];
          if (execEngine.bucket === 'open_ledger') return (TRADE_PLAN_DB.portfolio_audit || {}).open_actions || [];
          return TRADE_PLAN_DB.confirm_swing || [];
        },

        renderOpenLedgerAudit: () => {
          const host = document.getElementById('sr-exec-ledger-audit');
          if (!host) return;
          host.style.display = 'block';
          const aud = TRADE_PLAN_DB.portfolio_audit || {};
          const openList = aud.open_actions || [];
          const closedList = aud.closed_actions || [];
          const ls = aud.ledger_stats || {};
          const anomalyCnt = ls.anomaly_count || 0;
          const anomalySyms = (ls.anomaly_symbols || []).join(', ');
          const rawBlk = ls.raw || {};
          const cleanBlk = ls.clean || rawBlk;
          const blk = (execEngine.excludeSplitAnomaly && anomalyCnt > 0) ? cleanBlk : rawBlk;

          const oneR = execEngine.capital * (execEngine.riskPct / 100);
          const gGainR = Number(blk.gross_gains_r || 0);
          const gLossR = Number(blk.gross_losses_r || 0);
          const realNetR = Number(blk.realized_net_r || 0);
          const openMtmR = Number(blk.open_mtm_r ?? openList.filter(a => a.status === 'ACTIVE').reduce((s, a) => s + Number(a.pnlR || 0), 0));
          const combNetR = Number((realNetR + openMtmR).toFixed(2));

          const realGainInr = gGainR * oneR;
          const realLossInr = gLossR * oneR;
          const realInr = realNetR * oneR;
          const openInr = openMtmR * oneR;
          const combInr = combNetR * oneR;
          const realRetPct = (realInr / Math.max(1, execEngine.capital)) * 100;
          const combRetPct = (combInr / Math.max(1, execEngine.capital)) * 100;

          const cleanCombInr = (Number(cleanBlk.realized_net_r || 0) + Number(cleanBlk.open_mtm_r || 0)) * oneR;
          const cleanWr = Number(cleanBlk.win_rate_pct || 0);
          const cleanPf = Number(cleanBlk.profit_factor || 0);
          const cleanEdgePct = Number(cleanBlk.edge_ratio_pct || 1.0);

          const lc = blk.lifecycle || {};
          const activeCnt = lc.active ?? openList.filter(a => a.status === 'ACTIVE').length;
          const t1Cnt = lc.t1_hit ?? openList.filter(a => a.status === 'T1_HIT').length;
          const runCnt = lc.runner_active ?? openList.filter(a => a.status === 'RUNNER_ACTIVE').length;
          const pendCnt = lc.pending_trigger ?? openList.filter(a => a.status === 'PENDING_TRIGGER').length;
          const sprCnt = lc.spring_reclaim ?? openList.filter(a => a.status === 'SPRING_RECLAIM').length;
          const winExitCnt = (lc.t2_hit || 0) + (lc.runner_exited || 0) + (lc.stopped_be || 0);
          const timeExitCnt = lc.time_stop_exited || 0;
          const slExitCnt = lc.stopped_out || 0;
          const expCnt = lc.expired || 0;
          const totalTracked = Number(blk.total_signals || (openList.length + closedList.length));
          const resolvedCnt = Number(blk.resolved_count || 0);

          const barTot = Math.max(1, activeCnt + t1Cnt + runCnt + pendCnt + winExitCnt + timeExitCnt + slExitCnt + expCnt);
          const segPct = (n) => ((n / barTot) * 100).toFixed(1);

          const resolvedList = closedList.filter(x => !['EXPIRED'].includes(x.status));
          const winsList = resolvedList.filter(x => Number(x.pnlR || 0) > 0);
          const lossExpList = closedList.filter(x => Number(x.pnlR || 0) <= 0 || x.status === 'EXPIRED');
          const allCount = openList.length + closedList.length;

          const f = execEngine.ledgerFilter || 'open';
          const anomalyBanner = anomalyCnt > 0 ? `
            <button class="sr-btn ${execEngine.excludeSplitAnomaly ? 'active' : 'amber'}" style="font-size:10px; padding:3px 9px;" onclick="SR.execEngine.toggleSplitAnomaly()">
              ${execEngine.excludeSplitAnomaly ? '✓ Ex-Split Clean Active' : `⚠ Exclude Split Data Mismatch (${anomalySyms})`}
            </button>
          ` : '';

          host.innerHTML = `
            <div class="sr-panel" style="border-color: rgba(0, 230, 118, 0.35); margin-bottom:0;">
              <div class="sr-panel-hdr" style="background: linear-gradient(90deg, rgba(0,230,118,0.09), rgba(0,212,255,0.08), #131a26);">
                <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                  <span class="sr-panel-title sr-pos">🛡️ OPEN LEDGER, RUNNER MONITOR &amp; STRATEGY AUDIT</span>
                  <span class="sr-pill pill-cyan">1R = ${ui.fmtSignedInr(oneR, true).replace('+','')} (${execEngine.riskPct}% of ${ui.fmtInr(execEngine.capital)})</span>
                </div>
                <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap;">
                  ${anomalyBanner}
                </div>
              </div>
              <div class="sr-panel-body" style="display:flex; flex-direction:column; gap:10px;">
                <div class="sr-kpi-strip" style="margin-bottom:0; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));">
                  <div class="sr-kpi-card" style="border-left: 3px solid #00e676;">
                    <span class="sr-kpi-lbl">Strategy Win Rate</span>
                    <span class="sr-kpi-val sr-pos">${blk.win_rate_pct ?? 0}%</span>
                    <span class="sr-kpi-sub">${blk.win_count ?? 0} Wins · ${blk.loss_count ?? 0} Losses (${resolvedCnt} Resolved)</span>
                    <span class="sr-kpi-sub">Open MTM: ${blk.open_green_count ?? 0}/${blk.open_active_count ?? 0} green${(!execEngine.excludeSplitAnomaly && anomalyCnt > 0) ? ` · Ex-Split: ${cleanWr}%` : ''}</span>
                  </div>
                  <div class="sr-kpi-card" style="border-left: 3px solid #38bdf8;">
                    <span class="sr-kpi-lbl">Net Strategy Return</span>
                    <span class="sr-kpi-val ${combNetR >= 0 ? 'sr-pos' : 'sr-neg'}">${combNetR >= 0 ? '+' : ''}${combNetR}R (${combRetPct >= 0 ? '+' : ''}${combRetPct.toFixed(2)}%)</span>
                    <span class="sr-kpi-sub">Realized: ${realNetR >= 0 ? '+' : ''}${realNetR}R (${realRetPct >= 0 ? '+' : ''}${realRetPct.toFixed(2)}%)</span>
                    <span class="sr-kpi-sub">Open MTM: ${openMtmR >= 0 ? '+' : ''}${openMtmR}R on Capital ${ui.fmtInr(execEngine.capital)}</span>
                  </div>
                  <div class="sr-kpi-card" style="border-left: 3px solid #c084fc;">
                    <span class="sr-kpi-lbl">Profit Factor</span>
                    <span class="sr-kpi-val" style="color:#d8b4fe;">${blk.profit_factor ?? 0}x</span>
                    <span class="sr-kpi-sub">Gross Won: +${gGainR}R (${ui.fmtSignedInr(realGainInr, true)})</span>
                    <span class="sr-kpi-sub">Gross Lost: -${gLossR}R (-${ui.fmtInr(realLossInr)})${(!execEngine.excludeSplitAnomaly && anomalyCnt > 0) ? ` · Clean: ${cleanPf}x` : ''}</span>
                  </div>
                  <div class="sr-kpi-card" style="border-left: 3px solid #ffb300;">
                    <span class="sr-kpi-lbl">Asymmetric Payoff Edge</span>
                    <span class="sr-kpi-val sr-warn">+${blk.avg_win_pct ?? 0}% / -${blk.avg_loss_pct ?? 0}% (${blk.edge_ratio_pct ?? 1}x)</span>
                    <span class="sr-kpi-sub">R-Payoff: +${blk.avg_win_r ?? 0}R / -${blk.avg_loss_r ?? 0}R (${blk.edge_ratio_r ?? 1}x) · Exp: ${(blk.expectancy_r ?? 0) >= 0 ? '+' : ''}${blk.expectancy_r ?? 0}R/trade</span>
                    <span class="sr-kpi-sub">${(!execEngine.excludeSplitAnomaly && anomalyCnt > 0) ? `Clean Ex-Split Edge: ${cleanEdgePct}x (+${cleanBlk.avg_win_pct}% / -${cleanBlk.avg_loss_pct}%)` : '40% T1 · 35% T2 · 25% Uncapped 20-EMA Runner'}</span>
                  </div>
                  <div class="sr-kpi-card" style="border-left: 3px solid ${combInr >= 0 ? '#00e676' : '#ff3b5c'}; background: ${combInr >= 0 ? 'rgba(0,230,118,0.05)' : 'rgba(255,59,92,0.05)'};">
                    <span class="sr-kpi-lbl">Total Profit / Loss (Amount ₹)</span>
                    <span class="sr-kpi-val ${combInr >= 0 ? 'sr-pos' : 'sr-neg'}">${ui.fmtSignedInr(combInr, true)}</span>
                    <span class="sr-kpi-sub">Realized: <strong>${ui.fmtSignedInr(realInr, true)}</strong> · Open MTM: <strong>${ui.fmtSignedInr(openInr, true)}</strong></span>
                    <span class="sr-kpi-sub">${(!execEngine.excludeSplitAnomaly && anomalyCnt > 0) ? `Ex-Split Clean Total: <strong>${ui.fmtSignedInr(cleanCombInr, true)}</strong>` : `Live Rupee Scaling @ ${ui.fmtSignedInr(oneR, true).replace('+','')}/1R`}</span>
                  </div>
                  <div class="sr-kpi-card" style="border-left: 3px solid #00d4ff;">
                    <span class="sr-kpi-lbl">Lifecycle Distribution (${totalTracked} Signals)</span>
                    <div style="display:flex; height:7px; border-radius:4px; overflow:hidden; background:#121822; margin:3px 0 4px 0;">
                      <div style="width:${segPct(activeCnt + t1Cnt + runCnt)}%; background:#38bdf8;" title="Active / Runners"></div>
                      <div style="width:${segPct(pendCnt)}%; background:#ffb300;" title="Pending GTT"></div>
                      <div style="width:${segPct(winExitCnt)}%; background:#00e676;" title="Closed Wins (T2/BE)"></div>
                      <div style="width:${segPct(timeExitCnt)}%; background:#a855f7;" title="18D Time-Stop"></div>
                      <div style="width:${segPct(slExitCnt)}%; background:#ff3b5c;" title="Stopped Out"></div>
                      <div style="width:${segPct(expCnt)}%; background:#64748b;" title="Expired"></div>
                    </div>
                    <div style="display:flex; gap:4px; flex-wrap:wrap; font-size:9.5px;" class="sr-mono">
                      <span class="sr-pill pill-cyan">Act ${activeCnt + t1Cnt + runCnt}</span>
                      <span class="sr-pill pill-amber">Pend ${pendCnt}</span>
                      <span class="sr-pill pill-p3">Spr ${sprCnt}</span>
                      <span class="sr-pill pill-emerald">Win ${winExitCnt}</span>
                      <span class="sr-pill pill-violet">18D ${timeExitCnt}</span>
                      <span class="sr-pill pill-crimson">SL ${slExitCnt}</span>
                      <span class="sr-pill pill-neutral">Exp ${expCnt}</span>
                    </div>
                  </div>
                </div>
                <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; padding-top:6px; border-top:1px solid #182130;">
                  <div style="display:flex; gap:6px; flex-wrap:wrap; align-items:center;">
                    <span class="sr-kpi-lbl" style="margin-right:4px;">Ledger View:</span>
                    <button class="sr-btn ${f === 'open' ? 'active' : ''}" onclick="SR.execEngine.setLedgerFilter('open')">🛡️ Open, Pending &amp; Spring (${openList.length})</button>
                    <button class="sr-btn ${f === 'all' ? 'active' : ''}" onclick="SR.execEngine.setLedgerFilter('all')">📊 All History (${allCount})</button>
                    <button class="sr-btn ${f === 'wins' ? 'active' : ''}" onclick="SR.execEngine.setLedgerFilter('wins')">🟢 Closed Wins (${winsList.length})</button>
                    <button class="sr-btn ${f === 'closed_losses' ? 'active' : ''}" onclick="SR.execEngine.setLedgerFilter('closed_losses')">🔴 Closed Losses &amp; Exits (${lossExpList.length})</button>
                  </div>
                  <div class="sr-muted" style="font-size:10px;">
                    Click any row for 3-Card Equity &amp; Stop Audit • Total Rupee P&amp;L updates live with Capital &amp; 1R Risk above.
                  </div>
                </div>
              </div>
            </div>
          `;
        },

        showConfirmArchive: false,

        toggleConfirmArchive: () => {
          execEngine.showConfirmArchive = !execEngine.showConfirmArchive;
          execEngine.renderConfirm945();
        },

        renderConfirm945: () => {
          const host = document.getElementById('sr-exec-confirm945-panel');
          if (!host) return;
          if (!CONFIRM_945_DB || !CONFIRM_945_DB.generated_at) {
            host.style.display = 'none';
            return;
          }
          host.style.display = 'block';
          const rot = CONFIRM_945_DB.rotation || {};
          const cf = CONFIRM_945_DB.confirmations || {};
          const n50 = rot.nifty50 || {};
          const n500 = rot.nifty500 || {};
          const vix = rot.vix || {};
          const eodNewer = (TRADE_PLAN_DB.market_date || '') >= (CONFIRM_945_DB.market_date || '');
          const isCollapsed = eodNewer && !execEngine.showConfirmArchive;

          const buys = cf.confirmedBuys || [];
          const skips = cf.skipChases || [];
          const below = cf.belowGtt || [];
          const waits = cf.waitPivots || [];
          const oAlerts = cf.openAlerts || [];
          const surges = cf.coilSurges || [];
          const flips = rot.quadFlips || [];
          const turns = rot.headingTurns || [];
          const inflows = rot.topInflows || [];
          const outflows = rot.bottomOutflows || [];
          const caps = rot.capShifts || [];

          const mkStockPill = (x, cls, extra) => `<button class="sr-pill ${cls}" style="cursor:pointer;" onclick="SR.inspectorModal.open('${ui.escAttr(x.ticker || x.symbol)}')">${ui.escAttr(x.ticker || x.symbol)} ₹${x.liveCmp} (${x.dayChgPct >= 0 ? '+' : ''}${x.dayChgPct}%${extra})</button>`;

          host.innerHTML = `
            <div class="sr-panel" style="border-color: ${eodNewer ? 'rgba(148,163,184,0.3)' : 'rgba(255,179,0,0.52)'}; margin-bottom:0;">
              <div class="sr-panel-hdr" style="background: linear-gradient(90deg, rgba(255,179,0,0.12), rgba(0,230,118,0.06), #131a26);">
                <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                  <span class="sr-panel-title sr-warn">🌅 9:45 AM TRADE CONFIRM &amp; MONEY ROTATION CHECK</span>
                  <span class="sr-pill ${eodNewer ? 'pill-neutral' : 'pill-amber'}">${eodNewer ? '5 PM EOD COMPLETED · MORNING ARCHIVE' : 'LIVE MARKET CONFIRM'}</span>
                  <span class="sr-muted sr-mono" style="font-size:10px;">${ui.escAttr(CONFIRM_945_DB.generated_at)} • vs EOD ${ui.escAttr(CONFIRM_945_DB.baseline_research_date || '--')}</span>
                </div>
                <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap;">
                  <span class="sr-pill pill-emerald">✅ ${buys.length} Confirmed</span>
                  <span class="sr-pill pill-crimson">⛔ ${skips.length} Skip Chase</span>
                  <span class="sr-pill pill-neutral">⏳ ${waits.length} Wait</span>
                  ${eodNewer ? `<button class="sr-btn" style="padding:3px 9px; font-size:10px;" onclick="SR.execEngine.toggleConfirmArchive()">${isCollapsed ? 'Show 9:45 Archive ▾' : 'Hide Archive ▴'}</button>` : ''}
                </div>
              </div>
              ${isCollapsed ? '' : `
              <div class="sr-panel-body" style="display:flex; flex-direction:column; gap:10px;">
                <div style="display:flex; gap:10px; align-items:center; flex-wrap:wrap; font-size:11px; border-bottom:1px solid #182130; padding-bottom:8px;">
                  <span class="sr-mono">Nifty <strong>${n50.last ?? '--'}</strong> (<span class="${(n50.d1||0)>=0?'sr-pos':'sr-neg'}">${(n50.d1||0)>=0?'+':''}${n50.d1 ?? 0}%</span>)</span>
                  <span class="sr-mono">N500 <span class="${(n500.d1||0)>=0?'sr-pos':'sr-neg'}">${(n500.d1||0)>=0?'+':''}${n500.d1 ?? 0}%</span></span>
                  <span class="sr-mono">VIX <strong>${vix.last ?? '--'}</strong> (${(vix.d1||0)>=0?'+':''}${vix.d1 ?? 0}%)</span>
                  <span class="sr-pill pill-cyan">Cap Flow: ${ui.escAttr(rot.capRegime || 'BALANCED')}</span>
                  ${caps.slice(0, 4).map(c => `<span class="sr-muted sr-mono" style="font-size:10px;">${ui.escAttr(c.short)}: <strong class="${c.dayChg>=0?'sr-pos':'sr-neg'}">${c.dayChg>=0?'+':''}${c.dayChg}%</strong> (${ui.escAttr(c.quadrant)} ${ui.escAttr(c.heading)})</span>`).join('')}
                </div>
                <div class="sr-grid-equal">
                  <div class="sr-meth-card" style="padding:10px;">
                    <h4 style="color:#00d4ff; margin-bottom:6px;">🔄 Money Rotation Shifts (9:45 vs 5 PM Close)</h4>
                    <div style="margin-bottom:5px; font-size:11px;">
                      <strong>Quadrant Flips:</strong> ${flips.length ? flips.map(fl => `<span class="sr-pill pill-p3">${ui.escAttr(fl.short)}: ${ui.escAttr(fl.prevQuad)}→${ui.escAttr(fl.quadrant)} (${fl.dayChg>=0?'+':''}${fl.dayChg}%)</span>`).join(' ') : '<span class="sr-muted">Zero quadrant flips — leadership intact</span>'}
                    </div>
                    ${turns.length ? `<div style="margin-bottom:5px; font-size:11px;"><strong>Heading Turning Up:</strong> ${turns.slice(0,4).map(t => `<span class="sr-pill pill-cyan">${ui.escAttr(t.short)} ${ui.escAttr(t.prevHeading)}→${ui.escAttr(t.heading)} (${t.dayChg>=0?'+':''}${t.dayChg}%)</span>`).join(' ')}</div>` : ''}
                    <div style="margin-bottom:4px; font-size:11px;"><strong>Top Inflows:</strong> ${inflows.map(s => `<span class="sr-pill pill-emerald">${ui.escAttr(s.short)} ${s.dayChg>=0?'+':''}${s.dayChg}%</span>`).join(' ') || '--'}</div>
                    <div style="font-size:11px;"><strong>Outflows:</strong> ${outflows.map(s => `<span class="sr-pill pill-crimson">${ui.escAttr(s.short)} ${s.dayChg>=0?'+':''}${s.dayChg}%</span>`).join(' ') || '--'}</div>
                  </div>
                  <div class="sr-meth-card" style="padding:10px;">
                    <h4 style="color:#00e676; margin-bottom:6px;">✅ Morning Execution Confirmation</h4>
                    <div style="margin-bottom:6px; font-size:11px;"><strong>Confirmed Buys (${buys.length}):</strong> ${buys.length ? buys.slice(0,6).map(b => mkStockPill(b, 'pill-emerald', b.volPace ? ` · ${b.volPace}x` : '')).join(' ') : '<span class="sr-muted">No opening confirmation triggers yet</span>'}</div>
                    ${oAlerts.length ? `<div style="margin-bottom:6px; font-size:11px;"><strong>Open Alerts (${oAlerts.length}):</strong> ${oAlerts.slice(0,5).map(a => mkStockPill(a, a.alertCode === 'GTT_RISK_ALERT' ? 'pill-crimson' : 'pill-amber', ` · ${ui.escAttr(a.alertCode)}`)).join(' ')}</div>` : ''}
                    ${(skips.length || below.length) ? `<div style="margin-bottom:5px; font-size:11px;"><strong>Guards (${skips.length + below.length}):</strong> ${skips.slice(0,4).map(s => mkStockPill(s, 'pill-crimson', s.gapPct > 2.5 ? ` · Gap +${s.gapPct}%` : (s.entryExtPct > 2.5 ? ` · +${s.entryExtPct}% >Ref` : ` · ${s.atrExt}×ATR`))).join(' ')} ${below.slice(0,3).map(b => mkStockPill(b, 'pill-crimson', ' · &lt;GTT')).join(' ')}</div>` : ''}
                    ${surges.length ? `<div style="font-size:11px;"><strong>Coil Surges:</strong> ${surges.slice(0,4).map(s => mkStockPill(s, 'pill-violet', s.volPace ? ` · ${s.volPace}x` : '')).join(' ')}</div>` : ''}
                  </div>
                </div>
              </div>`}
            </div>
          `;
        },

        render: () => {
          execEngine.renderRegimeStrip();
          execEngine.renderConfirm945();
          const bkt = execEngine.bucket;
          const auditHost = document.getElementById('sr-exec-ledger-audit');
          if (auditHost && bkt !== 'open_ledger') auditHost.style.display = 'none';
          const thead = document.getElementById('sr-exec-thead');
          const tbody = document.getElementById('sr-exec-tbody');

          if (bkt === 'confirm_swing') {
            const list = execEngine.getStocks();
            thead.innerHTML = `<tr>
              <th>Ticker / Sector</th><th class="sr-num">CMP (₹)</th><th>Sector &rarr; Stock SM</th><th>Verdict &amp; Remark</th>
              <th>Entry Zone</th><th class="sr-num">EOD 1R SL (3:15 PM)</th><th class="sr-num">Hard GTT Breaker</th>
              <th class="sr-num">T1 (40%) / T2 (35%) / 25% Run</th><th class="sr-num">Pyramid (40/45/15)</th><th class="sr-num">Alloc ₹ (Risk)</th><th>Plan</th>
            </tr>`;
            tbody.innerHTML = list.length ? list.map(t => {
              const sw = t.swing || {};
              const sz = execEngine.sizeLiveSwing(t);
              const safeTk = ui.escAttr(t.ticker);
              const isWatch = !!t.isP1Watch;
              const multBadge = `<span class="sr-pill ${t.sizeMult >= 1.25 ? 'pill-p3' : (isWatch ? 'pill-amber' : 'pill-emerald')}">${t.sizeMult || 1.0}R ${t.guard || ''}</span>`;
              const extraTag = t.isCommonDual
                ? `<span class="sr-pill pill-p3" style="font-size:9px;">🔥 COMMON DUAL</span>`
                : (t.signalTag ? `<span class="sr-pill pill-violet" style="font-size:9px;">${t.signalTag}</span>` : '');
              const remarkHtml = t.watchRemark
                ? `<div class="${isWatch ? 'sr-warn' : 'sr-muted'}" style="font-size:9.5px; margin-top:2px; white-space:normal; max-width:210px;">${ui.escAttr(t.watchRemark)}</div>`
                : '';
              return `<tr class="sr-row-click" onclick="SR.inspectorModal.open('${safeTk}')">
                <td><span class="sr-ticker-btn">${t.ticker}</span> ${extraTag}<div class="sr-muted" style="font-size:10px;">${t.sector} • ${resolveAccount(t.sector, t.account)}</div></td>
                <td class="sr-num sr-bold">₹${Number(t.price || 0).toFixed(2)}</td>
                <td>${execEngine.phaseBadgeHtml(t.sectorTier, t.sectorScore)} &rarr; ${execEngine.phaseBadgeHtml(t.stockTier, t.stockScore)}</td>
                <td>${multBadge}${remarkHtml}</td>
                <td class="sr-mono sr-vio">₹${sw.entryRef || t.price}<div class="sr-muted" style="font-size:9.5px;">Band: ${sw.entryBand || '--'}</div></td>
                <td class="sr-num sr-warn sr-bold">₹${sw.softEodSl}<div class="sr-muted" style="font-size:9.5px;">-${sw.riskPct}% 1R · FR ≥₹${sw.beTrailSl}</div></td>
                <td class="sr-num sr-neg">₹${sw.hardGttSl}<div class="sr-muted" style="font-size:9.5px;">−0.5×ATR GTT guard</div></td>
                <td class="sr-num sr-pos">₹${sw.t1_2r} / ₹${sw.t2_35r}<div class="sr-muted" style="font-size:9px;">+25% 20-EMA Runner</div></td>
                <td class="sr-num sr-bold sr-info">${sz.shares} sh<div class="sr-muted" style="font-size:9.5px;">${sz.t1Sh} / ${sz.t2Sh} / ${sz.t3Sh}</div></td>
                <td class="sr-num">${ui.fmtInr(sz.allocInr)}<div class="sr-muted" style="font-size:9.5px;">Risk: ${ui.fmtInr(sz.maxRiskInr)}</div></td>
                <td><button class="sr-btn" style="padding:2px 7px; font-size:10px;" onclick="event.stopPropagation(); SR.inspectorModal.open('${safeTk}')">Ticket &rarr;</button></td>
              </tr>`;
            }).join('') : '<tr><td colspan="11" class="sr-muted">No Stock P3 or Track A/B P2 setups in Sector P2/P3 right now. Check Watchlist.</td></tr>';
            execEngine.updateSummary(list);
            return;
          }

          if (bkt === 'confirm_core') {
            const list = execEngine.getStocks();
            thead.innerHTML = `<tr>
              <th>Ticker / Sector</th><th class="sr-num">CMP (₹)</th><th>Sector &rarr; Stock SM</th><th>Yahoo Fundamentals (ROE/D:E/PE)</th>
              <th>Scaling Action</th><th>Accum Band</th><th class="sr-num">150-DMA SL</th><th class="sr-num">12M Base / Bull</th>
              <th>3-Tranche (40/35/25%)</th><th class="sr-num">Core Alloc ₹</th><th>Plan</th>
            </tr>`;
            tbody.innerHTML = list.length ? list.map(t => {
              const cr = t.core || {};
              const sz = execEngine.sizeLiveCore(t);
              const safeTk = ui.escAttr(t.ticker);
              const qPill = t.qualifiesCore ? '<span class="sr-pill pill-emerald" style="font-size:9px;">YAHOO VERIFIED</span>' : '<span class="sr-pill pill-neutral" style="font-size:9px;">STAGE-2 CORE</span>';
              return `<tr class="sr-row-click" onclick="SR.inspectorModal.open('${safeTk}')">
                <td><span class="sr-ticker-btn">${t.ticker}</span> ${qPill}<div class="sr-muted" style="font-size:10px;">${t.sector} • ${resolveAccount(t.sector, t.account)}</div></td>
                <td class="sr-num sr-bold">₹${Number(t.price || 0).toFixed(2)}</td>
                <td>${execEngine.phaseBadgeHtml(t.sectorTier, t.sectorScore)} &rarr; ${execEngine.phaseBadgeHtml(t.stockTier, t.stockScore)}</td>
                <td class="sr-mono" style="font-size:10.5px;">ROE <strong class="sr-pos">${cr.roe ?? '--'}%</strong> | D/E ${cr.de ?? '--'} | P/E ${cr.pe ?? '--'}<div class="sr-muted" style="font-size:9.5px;">${cr.valModel || ''}</div></td>
                <td><span class="sr-pill pill-blue">${t.coreAction || 'PILOT_ACCUM'}</span></td>
                <td class="sr-mono sr-vio">₹${cr.accumBand || '--'}</td>
                <td class="sr-num sr-neg">₹${cr.structSl || '--'}</td>
                <td class="sr-num sr-pos sr-bold">${cr.baseTarget != null ? `₹${Math.round(cr.baseTarget)} (${(cr.upsidePct || 0) >= 0 ? '+' : ''}${cr.upsidePct || 0}%)` : '<span class="sr-muted">Unverified</span>'}<div class="sr-muted" style="font-size:9.5px;">${cr.bullTarget != null ? `Bull ₹${Math.round(cr.bullTarget)}` : (cr.verdict || '')}</div></td>
                <td class="sr-mono sr-info">${sz.shares} sh (${sz.sh1} / ${sz.sh2} / ${sz.sh3})</td>
                <td class="sr-num">${ui.fmtInr(sz.allocInr)}</td>
                <td><button class="sr-btn" style="padding:2px 7px; font-size:10px;" onclick="event.stopPropagation(); SR.inspectorModal.open('${safeTk}')">Ticket &rarr;</button></td>
              </tr>`;
            }).join('') : '<tr><td colspan="11" class="sr-muted">No Yahoo-verified Stage-2 Core candidates right now.</td></tr>';
            execEngine.updateSummary(list);
            return;
          }

          if (bkt === 'common_dual') {
            const list = execEngine.getStocks();
            thead.innerHTML = `<tr>
              <th>Dual Overlap Stock</th><th class="sr-num">CMP (₹)</th><th>SM Alignment</th><th>1–2M Edge &amp; Guard</th>
              <th class="sr-num">Hard GTT / EOD SL</th><th class="sr-num">Swing Size (40/45/15)</th>
              <th>Core Fundamentals (ROE/PE)</th><th class="sr-num">150-DMA SL / 12M Base</th><th>Core Action</th><th>Plan</th>
            </tr>`;
            tbody.innerHTML = list.length ? list.map(t => {
              const sw = t.swing || {};
              const cr = t.core || {};
              const sz = execEngine.sizeLiveSwing(t);
              const safeTk = ui.escAttr(t.ticker);
              return `<tr class="sr-row-click sr-row-p3" onclick="SR.inspectorModal.open('${safeTk}')">
                <td><span class="sr-ticker-btn">${t.ticker}</span> ${t.signalTag ? `<span class="sr-pill pill-violet" style="font-size:9px;">${t.signalTag}</span>` : ''}<div class="sr-muted" style="font-size:10px;">${t.sector} • ${resolveAccount(t.sector, t.account)}</div></td>
                <td class="sr-num sr-bold">₹${Number(t.price || 0).toFixed(2)}</td>
                <td>${execEngine.phaseBadgeHtml(t.sectorTier, t.sectorScore)} &rarr; ${execEngine.phaseBadgeHtml(t.stockTier, t.stockScore)}</td>
                <td><span class="sr-pill ${t.sizeMult >= 1.25 ? 'pill-p3' : 'pill-emerald'}">${t.sizeMult || 1.0}R ${t.guard || ''}</span><div class="sr-muted" style="font-size:9.5px;">T1 ₹${sw.t1_2r} / T2 ₹${sw.t2_35r} + 25% Run</div></td>
                <td class="sr-num"><span class="sr-neg sr-bold">₹${sw.hardGttSl}</span> / <span class="sr-warn">₹${sw.softEodSl}</span><div class="sr-muted" style="font-size:9.5px;">-${sw.riskPct}% wide</div></td>
                <td class="sr-num sr-bold sr-info">${sz.shares} sh<div class="sr-muted" style="font-size:9.5px;">${sz.t1Sh}/${sz.t2Sh}/${sz.t3Sh} (${ui.fmtInr(sz.allocInr)})</div></td>
                <td class="sr-mono" style="font-size:10.5px;">ROE <strong class="sr-pos">${cr.roe ?? '--'}%</strong> | P/E ${cr.pe ?? '--'}<div class="sr-muted" style="font-size:9.5px;">${t.qualifiesCore ? 'Yahoo Q-Verified' : 'Stage-2 Core'}</div></td>
                <td class="sr-num"><span class="sr-neg">₹${cr.structSl}</span> / ${cr.baseTarget != null ? `<span class="sr-pos sr-bold">₹${Math.round(cr.baseTarget)}</span>` : '<span class="sr-muted">Unverified</span>'}</td>
                <td><span class="sr-pill pill-blue">${t.coreAction || 'CONFIRM_ADD'}</span></td>
                <td><button class="sr-btn" style="padding:2px 7px; font-size:10px;" onclick="event.stopPropagation(); SR.inspectorModal.open('${safeTk}')">Ticket &rarr;</button></td>
              </tr>`;
            }).join('') : '<tr><td colspan="10" class="sr-muted">No stocks currently overlap both Confirm 1–2M and Confirm 8–12M.</td></tr>';
            execEngine.updateSummary(list);
            return;
          }

          if (bkt === 'watchlist') {
            const list = execEngine.getStocks();
            thead.innerHTML = `<tr>
              <th>Ticker / Bucket</th><th class="sr-num">Live CMP (₹)</th><th>Sector &rarr; Stock SM</th><th>Coiling Footprint (BBW / VolDry / UpDn)</th>
              <th class="sr-num">Live 2-Tier GTT / EOD SL</th><th class="sr-num">T1 / T2 Refs</th><th class="sr-num">Core 150DMA SL / Base</th><th>Account &amp; Audit</th>
            </tr>`;
            tbody.innerHTML = list.length ? list.map(t => {
              const sw = t.swing || {};
              const cr = t.core || {};
              const safeTk = ui.escAttr(t.ticker);
              const tagPill = t.signalTag
                ? `<span class="sr-pill pill-violet" style="font-size:9px;">${t.signalTag}</span>`
                : '<span class="sr-pill pill-p2" style="font-size:9px;">COILING RADAR</span>';
              return `<tr class="sr-row-click" onclick="SR.inspectorModal.open('${safeTk}')">
                <td><span class="sr-ticker-btn">${t.ticker}</span> ${tagPill}<div class="sr-muted" style="font-size:10px;">${t.sector} • ${t.bucket || 'NSE'}</div></td>
                <td class="sr-num sr-bold">₹${Number(t.price || 0).toFixed(2)}</td>
                <td>${execEngine.phaseBadgeHtml(t.sectorTier, t.sectorScore)} &rarr; ${execEngine.phaseBadgeHtml(t.stockTier, t.stockScore)}</td>
                <td class="sr-mono" style="font-size:10.5px;">BBW ${t.bbwPct ?? '--'}% | Dry ${t.volDryRatio ?? '--'}x | UpDn ${t.upDownVol ?? '--'}x</td>
                <td class="sr-num"><span class="sr-neg">₹${sw.hardGttSl}</span> / <span class="sr-warn">₹${sw.softEodSl}</span></td>
                <td class="sr-num sr-pos">₹${sw.t1_2r} / ₹${sw.t2_35r}</td>
                <td class="sr-num"><span class="sr-neg">₹${cr.structSl}</span> / ${cr.baseTarget != null ? `<span class="sr-info">₹${Math.round(cr.baseTarget)}</span>` : '<span class="sr-muted">Unverified</span>'}</td>
                <td><span class="sr-muted" style="font-size:10px;">${resolveAccount(t.sector, t.account)}</span> <button class="sr-btn" style="padding:2px 7px; font-size:10px;" onclick="event.stopPropagation(); SR.inspectorModal.open('${safeTk}')">Math &rarr;</button></td>
              </tr>`;
            }).join('') : '<tr><td colspan="8" class="sr-muted">No Watchlist stocks loaded.</td></tr>';
            execEngine.updateSummary(list);
            return;
          }

          if (bkt === 'open_ledger') {
            execEngine.renderOpenLedgerAudit();
            const aud = TRADE_PLAN_DB.portfolio_audit || {};
            const openList = aud.open_actions || [];
            const closedList = aud.closed_actions || [];
            const f = execEngine.ledgerFilter || 'open';
            const oneR = execEngine.capital * (execEngine.riskPct / 100);

            if (f === 'open') {
              thead.innerHTML = `<tr>
                <th>Symbol / Track</th><th class="sr-num">CMP (₹)</th><th>Status &amp; Heat</th><th>Daily Execution Rule (18D Time-Stop / Runner)</th>
                <th>Sector &rarr; Stock SM</th><th class="sr-num">Days Held</th><th class="sr-num">Entry / SL</th><th class="sr-num">T1 / T2</th><th class="sr-num">PnL (₹ / R / %)</th>
              </tr>`;
              tbody.innerHTML = openList.length ? openList.map(a => {
                const safeTk = ui.escAttr(a.symbol);
                const actCls = a.timeStop ? 'pill-amber' : (a.freeRoll ? 'pill-emerald' : (a.action === 'REENTRY_WATCH' ? 'pill-p3' : 'pill-cyan'));
                const heatBadge = a.freeRoll ? '<span class="sr-pill pill-emerald" style="font-size:9px;">FREE-ROLL 0% HEAT</span>' : (a.timeStop ? '<span class="sr-pill pill-amber" style="font-size:9px;">18D TIME-STOP</span>' : '');
                const rowR = Number(a.pnlR || 0);
                const rowPct = Number(a.pnlPct || 0);
                const rowInr = (a.status === 'PENDING_TRIGGER' || a.status === 'SPRING_RECLAIM') ? 0 : rowR * oneR;
                return `<tr class="sr-row-click" onclick="SR.inspectorModal.open('${safeTk}')">
                  <td><span class="sr-ticker-btn">${a.symbol}</span><div class="sr-muted" style="font-size:10px;">${a.track} • ${a.sector}</div></td>
                  <td class="sr-num sr-bold">₹${Number(a.cmp || 0).toFixed(2)}</td>
                  <td><span class="sr-pill ${a.status === 'SPRING_RECLAIM' ? 'pill-p3' : 'pill-neutral'}">${a.status}</span> ${heatBadge}</td>
                  <td><span class="sr-pill ${actCls}">${a.action}</span><div class="sr-muted" style="font-size:10px; margin-top:2px; white-space:normal; max-width:240px;">${ui.escAttr(a.note || '')}</div></td>
                  <td>${execEngine.phaseBadgeHtml(a.sectorTier, '')} &rarr; ${execEngine.phaseBadgeHtml(a.stockTier, '')}</td>
                  <td class="sr-num sr-mono">${a.daysHeld || 0}d</td>
                  <td class="sr-num">₹${a.entry} / <span class="sr-neg sr-bold">₹${a.sl}</span></td>
                  <td class="sr-num sr-pos">₹${a.t1} / ₹${a.t2}</td>
                  <td class="sr-num ${rowR > 0 ? 'sr-pos' : (rowR < 0 ? 'sr-neg' : 'sr-muted')} sr-bold">${ui.fmtSignedInr(rowInr, true)}<div class="sr-muted" style="font-size:9.5px;">${rowR > 0 ? '+' : ''}${rowR}R (${rowPct > 0 ? '+' : ''}${rowPct}%)</div></td>
                </tr>`;
              }).join('') : '<tr><td colspan="9" class="sr-muted">No open positions, runners, or Spring re-entry watches in ledger.</td></tr>';
              execEngine.updateSummary(openList);
              return;
            }

            let rows = [];
            if (f === 'all') {
              rows = [
                ...openList.map(x => ({ ...x, _kind: 'OPEN' })),
                ...closedList.map(x => ({ ...x, _kind: 'CLOSED' })),
              ];
            } else if (f === 'wins') {
              rows = closedList.filter(x => x.status !== 'EXPIRED' && Number(x.pnlR || 0) > 0).map(x => ({ ...x, _kind: 'CLOSED' }));
            } else {
              rows = closedList.filter(x => x.status === 'EXPIRED' || Number(x.pnlR || 0) <= 0).map(x => ({ ...x, _kind: 'CLOSED' }));
            }
            if (execEngine.excludeSplitAnomaly) {
              rows = rows.filter(x => !x.isSplitAnomaly);
            }

            thead.innerHTML = `<tr>
              <th>Symbol / Track</th><th>Lifecycle Status</th><th>Rule / Exit Context</th><th class="sr-num">Entry Date / Exit Date</th>
              <th class="sr-num">Days Held</th><th class="sr-num">Entry / SL</th><th class="sr-num">CMP or Exit (₹)</th><th class="sr-num">P&amp;L (R / %)</th><th class="sr-num">P&amp;L Amount (₹)</th>
            </tr>`;
            const statusPillCls = (st) => {
              if (st === 'T2_HIT' || st === 'RUNNER_EXITED') return 'pill-emerald';
              if (st === 'STOPPED_OUT_BE' || st === 'T1_HIT' || st === 'RUNNER_ACTIVE') return 'pill-cyan';
              if (st === 'TIME_STOP_EXITED') return 'pill-violet';
              if (st === 'STOPPED_OUT') return 'pill-crimson';
              if (st === 'SPRING_RECLAIM') return 'pill-p3';
              if (st === 'PENDING_TRIGGER') return 'pill-amber';
              if (st === 'ACTIVE') return 'pill-blue';
              return 'pill-neutral';
            };
            tbody.innerHTML = rows.length ? rows.map(r => {
              const safeTk = ui.escAttr(r.symbol);
              const rowR = Number(r.pnlR || 0);
              const rowPct = Number(r.pnlPct || 0);
              const noFill = (r.status === 'PENDING_TRIGGER' || r.status === 'SPRING_RECLAIM' || r.status === 'EXPIRED');
              const rowInr = noFill ? 0 : rowR * oneR;
              const pxOut = r._kind === 'CLOSED' ? (r.exitPrice || r.cmp || r.entry) : (r.cmp || r.entry);
              const splitTag = r.isSplitAnomaly ? ' <span class="sr-pill pill-amber" style="font-size:8.5px;">SPLIT MISMATCH</span>' : '';
              const ctxText = r._kind === 'CLOSED' ? (r.notes || 'Resolved Ledger Exit') : (`${r.action || ''} — ${r.note || ''}`);
              const dtStr = r._kind === 'CLOSED' ? `${r.detectedDate || '--'} &rarr; ${r.exitDate || '--'}` : `Open (${r.daysHeld || 0}d)`;
              return `<tr class="sr-row-click" onclick="SR.inspectorModal.open('${safeTk}')">
                <td><span class="sr-ticker-btn">${r.symbol}</span>${splitTag}<div class="sr-muted" style="font-size:10px;">${r.track} • ${r.sector}</div></td>
                <td><span class="sr-pill ${statusPillCls(r.status)}">${r.status}</span></td>
                <td style="font-size:10px; white-space:normal; max-width:280px;" class="sr-muted">${ui.escAttr(ctxText)}</td>
                <td class="sr-num sr-mono" style="font-size:10px;">${dtStr}</td>
                <td class="sr-num sr-mono">${r.daysHeld || 0}d</td>
                <td class="sr-num">₹${r.entry} / <span class="sr-neg">₹${r.sl}</span></td>
                <td class="sr-num sr-bold">₹${Number(pxOut || 0).toFixed(2)}</td>
                <td class="sr-num ${rowR > 0 ? 'sr-pos' : (rowR < 0 ? 'sr-neg' : 'sr-muted')} sr-bold">${rowR > 0 ? '+' : ''}${rowR}R (${rowPct > 0 ? '+' : ''}${rowPct}%)</td>
                <td class="sr-num ${rowInr > 0 ? 'sr-pos' : (rowInr < 0 ? 'sr-neg' : 'sr-muted')} sr-bold">${ui.fmtSignedInr(rowInr, true)}</td>
              </tr>`;
            }).join('') : '<tr><td colspan="9" class="sr-muted">No matching trades in this ledger view.</td></tr>';
            execEngine.updateSummary(rows);
            return;
          }
        },

        updateSummary: (list) => {
          const gttAmt = execEngine.capital * execEngine.gttPct;
          const p1Amt = execEngine.capital - gttAmt;
          document.getElementById('sr-exec-p1-val').textContent = ui.fmtInr(p1Amt);
          document.getElementById('sr-exec-p2-val').textContent = ui.fmtInr(gttAmt);
          const riskInr = execEngine.capital * (execEngine.riskPct / 100);
          document.getElementById('sr-exec-sum-val').textContent = `${ui.fmtInr(riskInr)} (${execEngine.riskPct}% · ${list.length} items)`;
        }
      };

      const astroEngine = {
        render: () => {
          const eph = (ASTRO_DB && ASTRO_DB.ephemeris) || {};
          const seg3 = (ASTRO_DB && ASTRO_DB.seg3) || {};
          const bodies = (eph.bodies && eph.bodies.length) ? eph.bodies : EPHEMERIS_FALLBACK;

          const seg1Title = document.getElementById('sr-f6-seg1-title');
          if (seg1Title && eph.dateLabel) {
            seg1Title.textContent = `🪐 SEGMENT 1: SIDEREAL LAHIRI EPHEMERIS (${eph.dateLabel})`;
          }
          const seg1Note = document.getElementById('sr-f6-seg1-note');
          if (seg1Note && eph.regimeNote) {
            seg1Note.innerHTML = `<strong class="sr-vio">Seg-1 Regime Gate:</strong> ${ui.escAttr(eph.regimeNote)}`;
          }

          document.getElementById('sr-f6-eph-strip').innerHTML = bodies.map(e => `
            <div class="sr-eph-box">
              <div style="display:flex; justify-content:space-between; margin-bottom:2px;">
                <strong class="sr-info">${ui.escAttr(e.body)}</strong>
                <span class="${String(e.motion).includes('Retro') || String(e.motion).includes('Rx') ? 'sr-neg' : 'sr-pos'}" style="font-size:9.5px;">${ui.escAttr(e.motion)}</span>
              </div>
              <div class="sr-bold">${ui.escAttr(e.pos)}</div>
              <div class="sr-muted" style="font-size:10px;">${ui.escAttr(e.nak)}</div>
            </div>
          `).join('');

          const seg3Badge = document.getElementById('sr-f6-seg3-badge');
          if (seg3Badge && seg3.summaryBadge) {
            seg3Badge.textContent = seg3.summaryBadge;
            seg3Badge.className = `sr-pill ${(seg3.vetoAccounts && seg3.vetoAccounts.length) ? 'pill-crimson' : ((seg3.guardAccounts && seg3.guardAccounts.length) ? 'pill-amber' : 'pill-emerald')}`;
          }
          const synGrid = document.getElementById('sr-f6-syn-grid');
          if (synGrid) {
            const members = (seg3.members && seg3.members.length) ? seg3.members : [
              { name: 'Kritika Patel', chart: 'Lagna: Kumbha | Moon: Mithuna (Ardra)', status: 'pass', badge: 'SEG-3 PASS', pill: 'pill-emerald', note: 'Active: Mercury & Venus → Capital Markets, IT, Telecom, Auto.' },
              { name: 'Vina Patel', chart: 'Lagna: Mesha | Moon: Vrishabha (Rohini)', status: 'pass', badge: 'SEG-3 PASS', pill: 'pill-emerald', note: 'Active: Jupiter (5H) & Saturn (11H) → Financials, Banks, CapGoods, Pharma.' },
              { name: 'Jigar Patel', chart: 'Lagna: Meena | Moon: Meena (Revati)', status: 'guard', badge: '0.5x PILOT WATCH', pill: 'pill-amber', note: 'Rahu shifted to 11H Gains post-Dec 5; Saturn Direct Dec 11 unlocks full PASS.' },
              { name: 'Dipak Patel', chart: 'Lagna: Dhanu | Moon: Karka (Pushya)', status: 'pass', badge: 'SEG-3 PASS', pill: 'pill-emerald', note: 'Ashtama Rahu cleared post-Dec 5 → Metals, Energy & Power, Infra, Chemicals.' },
            ];
            synGrid.innerHTML = members.map(m => {
              const bdr = m.status === 'fail' ? 'rgba(255,59,92,0.45)' : (m.status === 'guard' ? 'rgba(255,179,0,0.45)' : 'rgba(0,230,118,0.4)');
              const nCls = m.status === 'fail' ? 'sr-neg' : (m.status === 'guard' ? 'sr-warn' : 'sr-info');
              return `
                <div class="sr-syn-card" style="border-color:${bdr};">
                  <div style="display:flex; justify-content:space-between; margin-bottom:3px;"><strong>${ui.escAttr(m.name)}</strong><span class="sr-pill ${ui.escAttr(m.pill)}">${ui.escAttr(m.badge)}</span></div>
                  <div class="sr-mono sr-muted" style="font-size:10px;">${ui.escAttr(m.chart)}</div>
                  <div class="${nCls}" style="margin-top:4px;">${ui.escAttr(m.note)}</div>
                </div>
              `;
            }).join('');
          }

          const methDesc = document.getElementById('sr-meth-astro-desc');
          if (methDesc && seg3.summaryBadge) {
            methDesc.textContent = `Evaluates Seg-1 (live ${eph.dateLabel || ''} Sidereal Lahiri transits over BSE 1875 & NIFTY 1995), Seg-2 (Sector planet & Stock structure), and Seg-3 (${seg3.summaryBadge}). Never modifies price levels.`;
          }

          const matrixList = getLiveSeg2Matrix();
          const seg2TitleEl = document.getElementById('sr-f6-seg2-title');
          if (seg2TitleEl) seg2TitleEl.textContent = `🏛 SEGMENT 2: LIVE PORTFOLIO, DUAL-CONFIRM & SECTOR PLANET GATE MATRIX (${matrixList.length})`;
          document.getElementById('sr-f6-seg2-tbody').innerHTML = matrixList.length ? matrixList.map(r => {
            const seg = evaluateSeg3(r);
            const safeTk = ui.escAttr(r.ticker);
            const alignText = `${r.ruler} • ${r.sector} ${r.secTier} → ${r.stkTier} (${r.stkScore}/100)${r.isS2 ? ' • Stage-2 Pass' : ''}${r.signalTag ? ` • ${r.signalTag}` : ''}`;
            return `
              <tr class="sr-row-click" onclick="SR.inspectorModal.open('${safeTk}')">
                <td><span class="sr-ticker-btn">${r.ticker}</span> <span class="sr-pill ${r.badgeCls}" style="font-size:8.5px;">${r.tag}</span><div class="sr-muted" style="font-size:9.5px;">₹${Number(r.price || 0).toFixed(1)} • ${r.sector}</div></td>
                <td class="sr-mono sr-vio" style="font-size:10.5px;">${r.ruler}</td>
                <td style="font-size:11px; white-space:normal; max-width:290px;">${alignText}</td>
                <td><span class="sr-pill ${seg.pill}">${seg.person} (${seg.badge})</span></td>
              </tr>
            `;
          }).join('') : '<tr><td colspan="4" class="sr-muted">No live Segment-2 stocks loaded.</td></tr>';
        }
      };

      const tgModule = {
        tpl: 'rrg',
        setTpl: (t) => {
          tgModule.tpl = t;
          ['rrg', 'heatmap', 'valuation', 'plan'].forEach(k => document.getElementById(`sr-tg-tpl-${k}`).classList.toggle('active', k === t));
          tgModule.render();
        },

        render: () => {
          const pub = document.getElementById('sr-tg-public-mode').checked;
          const dt = document.getElementById('sr-hdr-date').textContent;
          const n50 = LIVE_TAPE.nifty50 || { last: 0, chg: 0 };

          let txt = '';
          if (tgModule.tpl === 'rrg') {
            const caps = rrgEngine.macroNodes.filter(n => n.kind === 'cap');
            const leads = rrgEngine.macroNodes.filter(n => n.kind === 'sector' && n.quadrant === 'Leading').slice(0, 5);
            const imps = rrgEngine.macroNodes.filter(n => n.kind === 'sector' && n.quadrant === 'Improving').slice(0, 4);
            txt = `📊 *NSE SECTOR & CAP-TIER JdK RRG ROTATION | ${dt}*\\n`;
            txt += `NIFTY 50: ${n50.last} (${n50.chg > 0 ? '+' : ''}${n50.chg.toFixed(2)}%) | Breadth: ${LIVE_TAPE.adv || 0} Adv / ${LIVE_TAPE.dec || 0} Dec\\n\\n`;
            txt += `*◆ Market-Cap Rotation:*\\n`;
            caps.forEach(c => { txt += `• ${c.short}: ${c.quadrant} (${c.heading}) | 1D ${c.chg > 0 ? '+' : ''}${c.chg.toFixed(2)}% | 1M ${c.m1 > 0 ? '+' : ''}${c.m1.toFixed(1)}%\\n`; });
            txt += `\\n*● Leading Sectors:*\\n`;
            leads.forEach(l => { txt += `• ${l.group} (${l.heading}) — 1M ${l.m1 > 0 ? '+' : ''}${l.m1.toFixed(1)}% | >50DMA ${l.pctAbove50 ?? '--'}%\\n`; });
            txt += `\\n*● Improving Rotation:*\\n`;
            imps.forEach(i => { txt += `• ${i.group} (${i.heading}) — 1M ${i.m1 > 0 ? '+' : ''}${i.m1.toFixed(1)}% | >50DMA ${i.pctAbove50 ?? '--'}%\\n`; });
          } else if (tgModule.tpl === 'heatmap') {
            const sorted = [...rrgEngine.macroNodes].sort((a, b) => b.chg - a.chg);
            txt = `🔥 *NSE ALPHA & BREADTH HEATMAP | ${dt}*\\nNIFTY 50: ${n50.last} (${n50.chg > 0 ? '+' : ''}${n50.chg.toFixed(2)}%)\\n\\n`;
            txt += `*Top 5 Outperformers:*\\n`;
            sorted.slice(0, 5).forEach(r => { txt += `• ${r.group}: ${r.chg > 0 ? '+' : ''}${r.chg.toFixed(2)}% (α ${r.alpha > 0 ? '+' : ''}${r.alpha.toFixed(2)}%) | >50DMA ${r.pctAbove50 ?? '--'}%\\n`; });
            txt += `\\n*Bottom 3 Laggards:*\\n`;
            sorted.slice(-3).reverse().forEach(r => { txt += `• ${r.group}: ${r.chg.toFixed(2)}% (α ${r.alpha.toFixed(2)}%)\\n`; });
          } else if (tgModule.tpl === 'valuation') {
            const picks = (TRADE_PLAN_DB.confirm_core || TRADE_PLAN_DB.core_queue || getLiveScreenPool()).slice(0, 5);
            txt = `⚖ *LIVE STAGE-2 FUNDAMENTAL & FAIR VALUE PICKS | ${dt}*\\n\\n`;
            picks.forEach(s => {
              const cr = s.core || {};
              const baseTxt = cr.baseTarget != null ? `₹${Math.round(cr.baseTarget)}` : 'Unverified';
              const upTxt = cr.upsidePct != null ? ` (${cr.upsidePct > 0 ? '+' : ''}${Number(cr.upsidePct).toFixed(1)}%)` : '';
              txt += `\\`${s.ticker}\\` (${cr.valModel || 'Yahoo Q-Check'})\\nCMP: ₹${s.price} → Base FV: ${baseTxt}${upTxt} | ROE ${cr.roe ?? '--'}% | P/E ${cr.pe ?? '--'}\\n\\n`;
            });
          } else {
            const reg = TRADE_PLAN_DB.regime || {};
            const swQ = TRADE_PLAN_DB.confirm_swing || TRADE_PLAN_DB.swing_queue || [];
            const crQ = TRADE_PLAN_DB.confirm_core || TRADE_PLAN_DB.core_queue || [];
            const cmQ = TRADE_PLAN_DB.common_dual || [];
            const diff = TRADE_PLAN_DB.diff_summary || {};
            if (swQ.length || crQ.length || cmQ.length) {
              txt = `📋 *DAILY TRADE PLAN BRIEF | ${dt}*\\nRegime: ${reg.label || 'SELECTIVE'} (${reg.swing_budget_pct || 30}% Swing / ${reg.core_budget_pct || 70}% Core) | Daily Shifts: ${diff.total_changes ?? 0}\\n\\n*🔥 Common in Both (${cmQ.length}):*\\n`;
              cmQ.slice(0, 5).forEach(t => {
                txt += `• \\`${t.ticker}\\` [${t.sizeMult || 1}R | ROE ${t.roePct ?? '--'}%] Buy ₹${t.swing.entryRef} (${t.swing.shares}sh) | GTT SL ₹${t.swing.hardGttSl} | EOD SL ₹${t.swing.softEodSl}\\n`;
              });
              txt += `\\n*⚡ Confirm 1-2M (${swQ.length}):*\\n`;
              swQ.slice(0, 6).forEach(t => {
                const wk = t.isP1Watch ? ' [0.5R WATCH]' : '';
                txt += `• \\`${t.ticker}\\` [${t.stockTier} ${t.stockScore}]${wk} Buy ₹${t.swing.entryRef} | Hard SL ₹${t.swing.hardGttSl} | T1 ₹${t.swing.t1_2r} (40/45/15)\\n`;
              });
              txt += `\\n*🏛 Confirm 8-12M (${crQ.length}):*\\n`;
              crQ.slice(0, 5).forEach(t => {
                const bt = t.core.baseTarget != null ? `₹${Math.round(t.core.baseTarget)}` : 'Unverified';
                txt += `• \\`${t.ticker}\\` (ROE ${t.core.roe ?? '--'}%): Band ₹${t.core.accumBand} | 150D SL ₹${t.core.structSl} | Base ${bt}\\n`;
              });
            } else {
              const liveFallback = getLiveScreenPool().slice(0, 6);
              txt = `📋 *LIVE TOP SMART MONEY WATCH | ${dt}*\\n\\n`;
              liveFallback.forEach(s => {
                const seg = evaluateSeg3({ assigned: resolveAccount(s.sector, s.account) });
                const acctTag = pub ? ' [Seg-3 Verified]' : ` [${seg.person}]`;
                const sw = s.swing || {};
                const cr = s.core || {};
                const bt = cr.baseTarget != null ? `₹${Math.round(cr.baseTarget)}` : 'Unverified';
                txt += `\\`${s.ticker}\\`${acctTag} | CMP: ₹${s.price} | Entry: ₹${sw.entryRef ?? s.price} | SL: ₹${sw.hardGttSl ?? '--'} | T1: ₹${sw.t1_2r ?? '--'} | 12M Base: ${bt}\\n`;
              });
            }
          }

          if (pub) {
            txt = txt.replace(/Kritika Patel|Vina Patel|Jigar Patel|Dipak Patel/g, 'Verified Account');
            txt += `\\n---\\n*DISCLAIMER: Educational & institutional research only. Not SEBI RIA investment advice. Gann levels are reference-only geometry.*`;
          }
          document.getElementById('sr-tg-preview-box').textContent = txt;
        },

        copyText: () => {
          const txt = document.getElementById('sr-tg-preview-box').textContent;
          if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(txt).then(() => ui.toast('Formatted Telegram post copied!')).catch(() => { ui.copyFallback(txt); ui.toast('Formatted Telegram post copied!'); });
          } else {
            ui.copyFallback(txt);
            ui.toast('Formatted Telegram post copied!');
          }
        },

        copyHtml: () => {
          const html = `<pre>${document.getElementById('sr-tg-preview-box').textContent}</pre>`;
          ui.copyFallback(html);
          ui.toast('HTML snippet copied to clipboard!');
        },

        autoPublish: () => {
          const token = document.getElementById('sr-tg-bot-token').value.trim();
          const chatId = document.getElementById('sr-tg-channel-id').value.trim();
          const text = document.getElementById('sr-tg-preview-box').textContent;
          if (!token || !chatId) { ui.toast('Enter Bot Token and Channel ID first'); return; }
          fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ chat_id: chatId, text, parse_mode: 'Markdown' })
          }).then(r => r.json()).then(d => {
            ui.toast(d.ok ? 'Published to Telegram!' : `Telegram Error: ${d.description}`);
          }).catch(() => ui.toast('Network error sending to Telegram API'));
        }
      };

      const inspectorModal = {
        open: (ticker, sectorId = null) => {
          const liveTkt = UNIVERSE_LOOKUP[ticker];
          let c = null;
          if (sectorId && SECTOR_CONSTITUENTS[sectorId]) {
            c = SECTOR_CONSTITUENTS[sectorId].find(x => x.ticker === ticker);
          }
          if (!c) {
            for (const sid of Object.keys(SECTOR_CONSTITUENTS)) {
              const found = (SECTOR_CONSTITUENTS[sid] || []).find(x => x.ticker === ticker);
              if (found) { c = found; break; }
            }
          }
          const tkt = liveTkt;
          if (!c && !tkt) return;
          if (!c && tkt) {
            c = {
              ticker: tkt.ticker, name: tkt.name, sector: tkt.sector, price: tkt.price,
              chg: tkt.chg, w1: tkt.w1, m1: tkt.m1, m3: tkt.m3, y1: tkt.y1, alpha3m: 0,
              atr14: tkt.atr14, dma20: tkt.dma20, dma150: tkt.dma150, swingLow: tkt.swingLow,
              angle: 45, radius: 100, signalTag: tkt.signalTag,
              preExplodeTier: tkt.stockTier, preExplodeScore: tkt.stockScore,
              sectorTier: tkt.sectorTier, sectorScore: tkt.sectorScore,
              bbwPct: tkt.bbwPct, atrDecay: tkt.atrDecay, volDryRatio: tkt.volDryRatio,
              upDownVol: tkt.upDownVol, alphaSec1W: tkt.alphaSec1W, alphaSec1M: tkt.alphaSec1M,
              confluence: tkt.confluence, preExplodeReasons: tkt.reasons, stage2Pass: tkt.stage2Pass
            };
          }

          const atr = c.atr14 || +(c.price * 0.025).toFixed(1);
          const dma20 = c.dma20 || c.price;
          const swLow = c.swingLow || +(c.price * 0.94).toFixed(1);
          const shelf5d = c.shelfLow5d || Math.max(swLow, dma20 - 0.5 * atr);
          const swLive = tkt && tkt.swing;
          const crLive = tkt && tkt.core;
          const rawStruct = Math.min(shelf5d - 0.75 * atr, c.price - 1.5 * atr);
          const softCloseSl = swLive ? swLive.softEodSl : Math.round(Math.max(c.price * 0.92, Math.min(c.price * 0.96, rawStruct)) * 10) / 10;
          const sl = swLive ? swLive.hardGttSl : Math.round(Math.max(c.price * 0.90, softCloseSl - 0.5 * atr) * 10) / 10;
          const entryLow = Math.round(dma20);
          const entryHigh = Math.round(c.price + 0.5 * atr);
          const risk = Math.max(0.05, swLive ? swLive.riskPerShare : (c.price - softCloseSl));
          const t1 = swLive ? swLive.t1_2r : Math.round(c.price + 2.0 * risk);
          const t2 = swLive ? swLive.t2_35r : Math.round(c.price + 3.5 * risk);
          const gann = gannSq9Ref(c.price);
          const quad = deriveQuadrant(c.angle || 45);
          const sz = tkt ? execEngine.sizeLiveSwing(tkt) : { shares: Math.floor((execEngine.capital * (execEngine.riskPct / 100)) / risk), t1Sh: 0, t2Sh: 0, t3Sh: 0, allocInr: 0 };
          if (!tkt) { sz.t1Sh = Math.round(sz.shares * 0.40); sz.t2Sh = Math.round(sz.shares * 0.45); sz.t3Sh = Math.max(0, sz.shares - sz.t1Sh - sz.t2Sh); sz.allocInr = Math.round(sz.shares * c.price); }

          const softRiskPct = c.price > 0 ? +(((c.price - softCloseSl) / c.price) * 100).toFixed(1) : 0;
          const hardRiskPct = c.price > 0 ? +(((c.price - sl) / c.price) * 100).toFixed(1) : 0;
          const softRiskInr = Math.round(Math.max(0, c.price - softCloseSl) * (sz.shares || 0));
          const hardRiskInr = Math.round(Math.max(0, c.price - sl) * (sz.shares || 0));

          const secNode = UNIVERSE_DB.find(n => n.group === c.sector || n.short === c.sector);
          const secTier = (tkt && tkt.sectorTier) || (secNode && secNode.preExplodeTier) || c.sectorTier || 'NEUTRAL';
          const secScore = (tkt && tkt.sectorScore) || (secNode && secNode.preExplodeScore) || c.sectorScore || 0;
          const peTier = c.preExplodeTier || 'NEUTRAL';
          const peCol = peTier === 'PHASE_3' ? '#e879f9' : (peTier === 'PHASE_2' ? '#a855f7' : (peTier === 'PHASE_1' ? '#38bdf8' : (peTier === 'EXTENDED' ? '#ffb300' : '#8c99ad')));

          // Institutional Delivery + Quarterly FII/DII/MF Ownership (never fabricated when missing)
          const deliv = (tkt && tkt.deliv) || { status: 'Unverified' };
          const inst = (tkt && tkt.inst) || { status: 'Unverified' };
          const fmtQoq = (v) => v === null || v === undefined ? '--' : `${v > 0 ? '+' : ''}${v}%`;
          const delivHtml = deliv.pct !== null && deliv.pct !== undefined
            ? `<strong>${deliv.pct}%</strong> (₹${deliv.cr ?? '--'} Cr) | 5D ${deliv.avg5dPct ?? '--'}% vs 20D ${deliv.avg20dPct ?? '--'}%${deliv.surgePct !== null && deliv.surgePct !== undefined ? ` (<span class="${deliv.surgePct >= 0 ? 'sr-pos' : 'sr-neg'}">${deliv.surgePct > 0 ? '+' : ''}${deliv.surgePct}%</span>)` : ''} <span class="sr-muted">[${ui.escAttr(deliv.status || 'Partial')} · ${ui.escAttr(deliv.asOf || '')}]</span>`
            : `<span class="sr-muted">Unverified (Exchange delivery CSV not cached)</span>`;
          const dealsHtml = (deliv.bulkDeals && deliv.bulkDeals.length)
            ? `<div style="margin-top:3px;">${deliv.bulkDeals.slice(0, 2).map(d => `<span class="sr-pill ${d.side === 'BUY' ? 'pill-emerald' : 'pill-crimson'}" style="font-size:9px;">${ui.escAttr(d.type)} ${ui.escAttr(d.side)}: ${ui.escAttr(d.client)}</span>`).join(' ')}</div>`
            : '';
          const instHtml = inst.status === 'Verified'
            ? `FII <strong>${inst.fiiPct ?? '--'}%</strong> (<span class="${(inst.fiiQoq || 0) >= 0 ? 'sr-pos' : 'sr-neg'}">${fmtQoq(inst.fiiQoq)}</span>) | DII <strong>${inst.diiPct ?? '--'}%</strong> (<span class="${(inst.diiQoq || 0) >= 0 ? 'sr-pos' : 'sr-neg'}">${fmtQoq(inst.diiQoq)}</span>) | MF <strong>${inst.mfPct ?? '--'}%</strong> (<span class="${(inst.mfQoq || 0) >= 0 ? 'sr-pos' : 'sr-neg'}">${fmtQoq(inst.mfQoq)}</span>) <span class="sr-muted">(${ui.escAttr(inst.quarterDate || '')})</span>`
            : `<span class="sr-muted">Unverified (Quarterly NSE XBRL not yet cached)</span>`;

          // Card 3 Valuation Fields (explicit Unverified when missing Yahoo Check)
          const coreVerdict = (crLive && crLive.verdict) || 'UNVERIFIED';
          const coreModel = (crLive && crLive.valModel) || 'Unverified (Pending Yahoo Q-Check)';
          const roeDisp = (crLive && crLive.roe !== undefined && crLive.roe !== '--') ? `${crLive.roe}%` : (tkt && tkt.roePct != null ? `${tkt.roePct}%` : '--');
          const deDisp = (crLive && crLive.de !== undefined) ? crLive.de : (tkt && tkt.isBfsi ? 'N/A (BFSI)' : '--');
          const peDisp = (crLive && crLive.pe !== undefined && crLive.pe !== '--') ? `${crLive.pe}x` : '--';
          const pbDisp = (crLive && crLive.pb !== undefined && crLive.pb !== '--') ? ` | P/B <strong>${crLive.pb}x</strong>` : '';
          const pegDisp = (crLive && crLive.peg !== undefined && crLive.peg !== '--') ? `${crLive.peg}x` : '--';
          const hasCoreTarget = (crLive && crLive.baseTarget !== null && crLive.baseTarget !== undefined);
          const coreSlDisp = (crLive && crLive.structSl) || Math.round((c.dma150 || c.price * 0.9) - atr);
          const coreTargetHtml = hasCoreTarget
            ? `<span class="sr-pos sr-bold">₹${Math.round(crLive.baseTarget)}</span> (<span class="${(crLive.upsidePct || 0) >= 0 ? 'sr-pos' : 'sr-neg'}">${(crLive.upsidePct || 0) > 0 ? '+' : ''}${crLive.upsidePct ?? 0}%</span>) | Bull <strong>₹${crLive.bullTarget != null ? Math.round(crLive.bullTarget) : '--'}</strong>`
            : `<span class="sr-warn">Unverified (Pending Yahoo Fundamentals Check)</span>`;

          // Card 4 Execution Gatekeeper: 1) Live 9:45 Confirm (incl openAlerts), 2) Deterministic EOD Rules
          const confAll = (CONFIRM_945_DB && CONFIRM_945_DB.confirmations) || {};
          let live945 = null;
          for (const bucketList of [confAll.confirmedBuys, confAll.skipChases, confAll.belowGtt, confAll.waitPivots, confAll.coilSurges]) {
            const hit = (bucketList || []).find(x => x.ticker === c.ticker);
            if (hit) { live945 = hit; break; }
          }
          const openAlert945 = (confAll.openAlerts || []).find(x => x.symbol === c.ticker);
          const atrExt = (tkt && tkt.atrExt !== undefined) ? tkt.atrExt : +((c.price - dma20) / Math.max(0.5, atr)).toFixed(2);
          let gateLabel = 'WAIT PIVOT';
          let gatePill = 'pill-amber';
          let gateNote = 'Awaiting pivot / sector confirmation';
          if (live945 && live945.verdict) {
            gateLabel = `9:45 ${live945.verdict.replace(/_/g, ' ')}`;
            gatePill = live945.verdict === 'CONFIRMED_BUY' ? 'pill-emerald' : (live945.verdict === 'WAIT_PIVOT' ? 'pill-amber' : 'pill-crimson');
            gateNote = `${live945.reason || ''} (Gap ${live945.gapPct > 0 ? '+' : ''}${live945.gapPct ?? 0}%${live945.volPace ? ` · Vol ${live945.volPace}x` : ''})`;
          } else if (openAlert945 && openAlert945.alertCode) {
            gateLabel = `9:45 ${openAlert945.alertCode.replace(/_/g, ' ')}`;
            gatePill = openAlert945.alertCode === 'GTT_RISK_ALERT' ? 'pill-crimson' : (openAlert945.alertCode === 'SPRING_TRIGGERED' || openAlert945.alertCode === 'T1_BOOK_40' ? 'pill-emerald' : 'pill-cyan');
            gateNote = `${openAlert945.note || ''} (1D ${openAlert945.dayChgPct > 0 ? '+' : ''}${openAlert945.dayChgPct ?? 0}%${openAlert945.volPace ? ` · Vol ${openAlert945.volPace}x` : ''})`;
          } else if (c.price <= sl) {
            gateLabel = 'BELOW GTT';
            gatePill = 'pill-crimson';
            gateNote = `CMP ₹${c.price.toFixed(1)} at/below Hard GTT SL ₹${sl}`;
          } else if (peTier === 'EXTENDED' || atrExt > 2.5 || c.price > entryHigh) {
            gateLabel = 'SKIP-CHASE (EXT)';
            gatePill = 'pill-crimson';
            gateNote = `Extended ${atrExt}x ATR vs 20-DMA or above Entry High ₹${entryHigh}`;
          } else if (c.price >= entryLow && c.price <= entryHigh && c.stage2Pass && ['PHASE_3', 'PHASE_2'].includes(secTier) && softRiskPct <= 8.0 && hardRiskPct <= 9.5) {
            gateLabel = 'BUY ZONE';
            gatePill = 'pill-emerald';
            gateNote = `Inside Buy Band ₹${entryLow}–₹${entryHigh} · Stage-2 PASS · Sector ${secTier} · Soft Risk -${softRiskPct}%`;
          } else if (c.price < entryLow) {
            gateLabel = 'WAIT PIVOT';
            gatePill = 'pill-amber';
            gateNote = `Below 20-DMA ₹${entryLow} — Wait reclaim with volume`;
          } else if (hardRiskPct > 9.5 || softRiskPct > 8.0) {
            gateLabel = 'WAIT PIVOT (WIDE SL)';
            gatePill = 'pill-amber';
            gateNote = `Hard SL risk -${hardRiskPct}% too wide — Wait pullback toward 20-DMA ₹${entryLow}`;
          } else if (!['PHASE_3', 'PHASE_2'].includes(secTier) || !c.stage2Pass) {
            gateLabel = 'WAIT PIVOT';
            gatePill = 'pill-amber';
            gateNote = `${!c.stage2Pass ? 'Stage-2 not aligned' : `Sector ${c.sector} in ${secTier}`} — Wait P2+ tailwind`;
          }

          const openRow = ((TRADE_PLAN_DB.portfolio_audit && TRADE_PLAN_DB.portfolio_audit.open_actions) || []).find(a => a.symbol === c.ticker);
          const openHtml = openRow
            ? `<span class="sr-pill pill-cyan">${ui.escAttr(openRow.status)}</span> ${ui.escAttr(openRow.action)} (${openRow.pnlR > 0 ? '+' : ''}${openRow.pnlR ?? 0}R · Day ${openRow.daysHeld ?? 0}/18)`
            : `<span class="sr-muted">Flat — No Open Position in Trade Ledger</span>`;

          const fiiRoll = TRADE_PLAN_DB.fii_dii_rolling || LIVE_TAPE.fii_dii_rolling || null;
          const macroHtml = (fiiRoll && fiiRoll.daysCount > 0)
            ? `FII 5D <strong>${ui.fmtCr(fiiRoll.fii5dCr)}</strong> | DII 5D <strong>${ui.fmtCr(fiiRoll.dii5dCr)}</strong> <span class="sr-muted">(${ui.escAttr(fiiRoll.regimeLabel || '')})</span>`
            : `<span class="sr-muted">Unverified (FII/DII history not cached)</span>`;

          const acct = resolveAccount(c.sector, tkt && tkt.account);
          const seg = evaluateSeg3({ assigned: acct });

          document.getElementById('sr-insp-hdr-title').textContent = `${c.ticker} — ${c.name} (${c.sector}) | 4-CARD TRADE PLAN & AUDIT`;
          document.getElementById('sr-insp-modal-body').innerHTML = `
            <div class="sr-insp-grid">
              <div class="sr-meth-card">
                <h4>⚡ 1. 1–2M Swing Execution &amp; Risk (${sz.shares} sh)</h4>
                <div class="sr-formula-box">CMP: ₹${c.price.toFixed(2)} | 20-DMA: ₹${dma20} | 150-DMA: ₹${c.dma150 || '--'} | ATR(14): ₹${atr}</div>
                <div><strong>Pyramid 40/45/15 (${sz.t1Sh}/${sz.t2Sh}/${sz.t3Sh}):</strong> <span class="sr-vio sr-bold">₹${entryLow} – ₹${entryHigh}</span> <span class="sr-muted">(Alloc ${ui.fmtInr(sz.allocInr)})</span></div>
                <div><strong>Soft EOD Close SL:</strong> <span class="sr-warn sr-bold">₹${softCloseSl}</span> <span class="sr-muted">(-${softRiskPct}% | Risk ${ui.fmtInr(softRiskInr)})</span></div>
                <div><strong>Hard Wide GTT SL:</strong> <span class="sr-neg sr-bold">₹${sl}</span> <span class="sr-muted">(-${hardRiskPct}% | Max Loss ${ui.fmtInr(hardRiskInr)})</span></div>
                <div><strong>Targets:</strong> <span class="sr-pos sr-bold">40% T1 ₹${t1}</span> / <span class="sr-pos sr-bold">35% T2 ₹${t2}</span> + <strong>25% 20-EMA Runner</strong></div>
                ${(tkt && tkt.watchRemark) ? `<div class="sr-warn" style="font-size:10px; margin-top:3px;">${ui.escAttr(tkt.watchRemark)}</div>` : ''}
              </div>

              <div class="sr-meth-card" style="border-color:${peCol}66;">
                <h4 style="color:${peCol};">🏦 2. Smart Money, Delivery &amp; Sector Rotation</h4>
                <div class="sr-formula-box">Sector: ${secTier} (${secScore}) &rarr; Stock: ${peTier} (${c.preExplodeScore ?? 0}/100) | ${c.confluence || 'STANDARD'}</div>
                <div><strong>Volatility Coil &amp; RRG:</strong> BBW <strong>${c.bbwPct ?? '--'}%</strong> | ATR Decay <strong>${c.atrDecay ?? '--'}x</strong> | <strong>${quad}</strong> (${c.angle}°)</div>
                <div><strong>Volume &amp; α/Sector:</strong> Up/Dn <strong>${c.upDownVol ?? '--'}x</strong> | Dry <strong>${c.volDryRatio ?? '--'}x</strong> | 1W/1M <span class="${(c.alphaSec1W || 0) >= 0 ? 'sr-pos' : 'sr-neg'}">${(c.alphaSec1W || 0) > 0 ? '+' : ''}${c.alphaSec1W ?? 0}%</span> / <span class="${(c.alphaSec1M || 0) >= 0 ? 'sr-pos' : 'sr-neg'}">${(c.alphaSec1M || 0) > 0 ? '+' : ''}${c.alphaSec1M ?? 0}%</span></div>
                <div><strong>NSE Delivery:</strong> ${delivHtml}</div>
                ${dealsHtml}
                <div><strong>Quarterly FII/DII/MF:</strong> ${instHtml}</div>
              </div>

              <div class="sr-meth-card">
                <h4>◎ 3. Business Quality &amp; 8–12M Core Valuation</h4>
                <div class="sr-formula-box" style="display:flex; justify-content:space-between; align-items:center; gap:6px;">
                  <span>${ui.escAttr(coreModel)}</span>
                  <span class="sr-pill ${verdictPill(coreVerdict)}" style="font-size:9.5px;">${ui.escAttr(coreVerdict)}</span>
                </div>
                <div><strong>Fundamentals:</strong> ROE <strong>${roeDisp}</strong> | D/E <strong>${ui.escAttr(String(deDisp))}</strong> | P/E <strong>${peDisp}</strong>${pbDisp} | PEG <strong>${pegDisp}</strong></div>
                <div><strong>1D / 3M / Stage-2:</strong> <span class="${c.chg >= 0 ? 'sr-pos' : 'sr-neg'}">${c.chg}%</span> / ${c.m3}% / <strong class="${c.stage2Pass ? 'sr-pos' : 'sr-warn'}">${c.stage2Pass ? 'PASS' : 'WATCH'}</strong></div>
                <div><strong>8–12M 150-DMA SL:</strong> <span class="sr-neg sr-bold">₹${coreSlDisp}</span></div>
                <div><strong>Intrinsic Base Target:</strong> ${coreTargetHtml}</div>
              </div>

              <div class="sr-meth-card" style="border-color: rgba(0, 212, 255, 0.35);">
                <h4>🛡️ 4. Execution Gatekeeper &amp; Action Notes</h4>
                <div class="sr-formula-box" style="display:flex; justify-content:space-between; align-items:center; gap:6px;">
                  <span class="sr-pill ${gatePill}" style="font-size:10px;">${ui.escAttr(gateLabel)}</span>
                  <span class="sr-muted" style="font-size:10px;">ATR Ext: ${atrExt}x</span>
                </div>
                <div style="margin-bottom:4px;"><strong>Gate Reason:</strong> ${ui.escAttr(gateNote)}</div>
                <div style="margin-bottom:4px;"><strong>Open Ledger:</strong> ${openHtml}</div>
                <div style="margin-bottom:6px;"><strong>Macro FII/DII Flow:</strong> ${macroHtml}</div>
                <div style="display:flex; gap:6px; flex-wrap:wrap; align-items:center; padding-top:4px; border-top:1px solid #182130;">
                  <span class="sr-pill ${seg.pill}" style="font-size:9.5px;">Account: ${ui.escAttr(seg.person)} (${ui.escAttr(seg.badge)})</span>
                  ${c.signalTag ? `<span class="sr-pill ${c.signalTag === 'TRACK A' ? 'pill-emerald' : 'pill-violet'}" style="font-size:9.5px;">${c.signalTag} ACTIVE</span>` : ''}
                  <span class="sr-gann-pill">Gann 90° ₹${Math.round(gann.r90)} | 180° ₹${Math.round(gann.r180)}</span>
                  <a href="https://in.tradingview.com/chart/?symbol=NSE:${encodeURIComponent(c.ticker)}" target="_blank" class="sr-btn cyan" style="text-decoration:none; padding:2px 8px; font-size:10px;">TradingView ↗</a>
                </div>
              </div>
            </div>
          `;
          document.getElementById('sr-inspector-modal').style.display = 'flex';
        },
        close: () => { document.getElementById('sr-inspector-modal').style.display = 'none'; }
      };

      const methodologyModal = {
        open: () => { document.getElementById('sr-methodology-modal').style.display = 'flex'; },
        close: () => { document.getElementById('sr-methodology-modal').style.display = 'none'; }
      };

      const csvModal = {
        open: () => { document.getElementById('sr-csv-modal').style.display = 'flex'; },
        close: () => { document.getElementById('sr-csv-modal').style.display = 'none'; },
        process: () => {
          const raw = document.getElementById('sr-csv-textarea').value.trim();
          const nl = String.fromCharCode(10);
          if (raw) {
            raw.split(nl).forEach(line => {
              const c = line.split(',').map(x => x.trim());
              if (c.length < 3) return;
              const key = c[0];
              const ang = parseFloat(c[1]);
              const rad = parseFloat(c[2]);
              const chg = parseFloat(c[3]);
              const alp = parseFloat(c[4]);
              const prc = parseFloat(c[5]);
              const flw = parseFloat(c[6]);

              const node = UNIVERSE_DB.find(n => n.id.toLowerCase() === key.toLowerCase() || n.group.toLowerCase() === key.toLowerCase());
              if (node) {
                node._csvOverridden = true;
                if (!isNaN(ang)) node.angle = ang;
                if (!isNaN(rad)) node.radius = rad;
                if (!isNaN(chg)) node.chg = chg;
                if (!isNaN(alp)) node.alpha = alp;
                if (!isNaN(flw)) node.fii = flw;
              }
              const st = UNIVERSE_LOOKUP[key.toUpperCase()];
              if (st) {
                st._csvOverridden = true;
                if (!isNaN(ang)) st.angle = ang;
                if (!isNaN(rad)) st.radius = rad;
                if (!isNaN(chg)) st.chg = chg;
                if (!isNaN(prc) && prc > 0) st.price = prc;
              }
            });
          }
          document.getElementById('sr-hdr-date').textContent = document.getElementById('sr-csv-date').value;
          document.getElementById('sr-hdr-fii').textContent = document.getElementById('sr-csv-fii').value;
          document.getElementById('sr-hdr-dii').textContent = document.getElementById('sr-csv-dii').value;

          rrgEngine.build();
          overviewEngine.render();
          rrgEngine.renderAll();
          heatmapEngine.render();
          screenerEngine.render();
          execEngine.render();
          astroEngine.render();
          tgModule.render();
          csvModal.close();
          ui.toast('EOD override applied & Sector Rotation views updated');
        }
      };

      return { app, overviewEngine, rrgEngine, heatmapEngine, screenerEngine, execEngine, astroEngine, tgModule, inspectorModal, methodologyModal, csvModal };
    })();
    """

    sr_js = sr_js.replace("__SECTOR_ROTATION_JSON__", payload_json).replace("__TRADE_PLAN_JSON__", trade_plan_json).replace("__CONFIRM_945_JSON__", confirm_945_json)
    return sr_css, sr_html, sr_js
