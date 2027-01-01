// RightBerry Appearance 0.1.0 - original implementation.
// Display customization for SpringBoard: status bar, lock screen, Dock,
// badges, folders, icon labels, home bar, Dynamic Island, traffic meter.
// No external requests. Every category can be turned off and restores
// what it changed; missing classes disable only that item (logged once).

const DEFAULTS = {"sb_on": true, "sb_clock_color": "", "sb_clock_target": "時計のみ", "sb_clock_alpha": 100, "sb_carrier_hide": false, "sb_wifi_alpha": 100, "sb_wifi_hide": false, "sb_cell_alpha": 100, "sb_cell_hide": false, "sb_signal_color": "", "sb_batt_body_color": "", "sb_batt_fill_color": "", "sb_batt_pin_color": "", "sb_batt_inactive_color": "", "sb_batt_low_color": "FF3B30", "sb_batt_low_threshold": 20, "sb_batt_charge_color": "34C759", "sb_batt_percent": "標準", "sb_batt_rounded": "標準", "tr_on": false, "tr_format": "今日の合計", "tr_pos": "島の下", "tr_x": 0, "tr_y": 0, "tr_size": 11, "tr_color": "FFFFFF", "tr_bg_color": "000000", "tr_bg_alpha": 35, "tr_corner": 8, "tr_state": "", "ls_on": true, "ls_clock_alpha": 100, "ls_date_alpha": 100, "ls_quick_alpha": 100, "ls_quick_hide": false, "ls_lock_hide": false, "ls_lock_color": "", "ls_lock_scale": 100, "ls_lock_x": 0, "ls_lock_y": 0, "ls_sb_alpha": 100, "dock_on": true, "dock_bg_alpha": 100, "dock_glass": "標準", "dock_bg_color": "", "dock_corner_on": false, "dock_corner": 30, "dock_border_w": 0, "dock_border_color": "FFFFFF", "dock_shadow_on": false, "dock_shadow_op": 35, "dock_shadow_radius": 12, "dock_search_hide": false, "badge_on": true, "badge_color": "", "badge_text_color": "", "badge_alpha": 100, "badge_dot": false, "badge_scale": 100, "badge_x": 0, "badge_y": 0, "folder_on": true, "folder_closed_alpha": 100, "folder_open_alpha": 100, "folder_glass_remove": false, "folder_corner_on": false, "folder_corner": 24, "folder_mini_alpha": 100, "folder_name_hide": false, "label_on": true, "label_home_alpha": 100, "label_dock_alpha": 100, "label_home_hide": false, "label_dock_hide": false, "label_color": "", "label_dock_color": "", "label_shadow_on": false, "label_shadow_color": "000000", "label_shadow_op": 60, "label_shadow_radius": 3, "label_widget_hide": false, "bar_on": true, "bar_home_alpha": 100, "bar_lock_alpha": 100, "bar_home_hide": false, "bar_lock_hide": false, "bar_color": "", "bar_thick": 100, "di_on": true, "di_alpha": 100, "di_glass": "標準", "di_glow_on": false, "di_glow_color": "64D2FF", "di_glow_strength": 60, "di_glow_radius": 16, "di_border_w": 0, "di_border_color": "FFFFFF", "di_charge_color": "", "di_play_color": "", "di_priority": "充電優先"};
let enabled = true;
const loggedOnce = {};
function logOnce(key, msg) { if (!loggedOnce[key]) { loggedOnce[key] = 1; log("RightBerryAppearance:", msg); } }
function safe(label, fn) { try { return fn(); } catch (e) { logOnce(label, label + " failed: " + e); return null; } }
function P(k) { const v = pref(k); return (v === undefined || v === null) ? DEFAULTS[k] : v; }
function num(k) { const v = Number(P(k)); return isNaN(v) ? Number(DEFAULTS[k] || 0) : v; }
function on(k) { return enabled && !!P(k); }

const UIColor = cls("UIColor");
function colorOf(hex, alpha) {
  if (!UIColor || !hex) return null;
  const s = String(hex).replace(/^#/, "").trim();
  if (!/^[0-9a-fA-F]{6}([0-9a-fA-F]{2})?$/.test(s)) return null;
  const r = parseInt(s.slice(0, 2), 16) / 255, g = parseInt(s.slice(2, 4), 16) / 255,
        b = parseInt(s.slice(4, 6), 16) / 255;
  let a = (alpha === undefined || alpha === null) ? 1 : alpha;
  if (s.length === 8 && (alpha === undefined || alpha === null)) a = parseInt(s.slice(6, 8), 16) / 255;
  return UIColor.colorWithRed_green_blue_alpha_(r, g, b, a);
}
function className(o) { return safe("className", () => String(o.className())) || ""; }
function subviews(o) { return safe("subviews", () => o.subviews()) || []; }
function descendants(o, depth, out) {
  out = out || []; if (!o || depth < 0) return out;
  for (const s of subviews(o)) { out.push(s); descendants(s, depth - 1, out); }
  return out;
}
function ancestors(o) {
  const out = []; let v = o;
  for (let i = 0; i < 10 && v; i++) { v = safe("superview", () => v.superview()); if (v) out.push(v); }
  return out;
}
function inDock(v) { return ancestors(v).some(a => className(a).indexOf("Dock") >= 0); }
function kvc(o, key) { return safe("kvc:" + key, () => o.valueForKey_(key)); }
function callIf(o, sel, arg) {
  if (!o) return null;
  const m = sel.replace(/:/g, "_");
  if (o[m]) return safe(sel, () => (arg === undefined ? o[m]() : o[m](arg)));
  return null;
}

// Original-value records so OFF restores exactly what we changed.
const records = [];
function record(v) {
  for (const r of records) if (r.o === v) return r;
  const r = { o: v, alpha: safe("alpha", () => v.alpha()), hidden: safe("hidden", () => v.isHidden()),
              bg: safe("bg", () => v.backgroundColor()), tint: safe("tint", () => v.tintColor()),
              textColor: safe("tc", () => v.textColor ? v.textColor() : null), glassRemoved: false };
  const l = safe("layer", () => v.layer());
  if (l) { r.corner = safe("corner", () => l.cornerRadius()); r.borderW = safe("bw", () => l.borderWidth());
           r.borderC = safe("bc", () => l.borderColor()); r.shadowOp = safe("so", () => l.shadowOpacity());
           r.shadowR = safe("sr", () => l.shadowRadius()); r.shadowC = safe("sc", () => l.shadowColor()); }
  records.push(r); return r;
}
function restoreView(v) {
  const r = records.find(x => x.o === v); if (!r) return;
  safe("restore", () => {
    if (r.alpha !== null && r.alpha !== undefined) v.setAlpha_(r.alpha);
    if (r.hidden !== null && r.hidden !== undefined) v.setHidden_(!!r.hidden);
    if (r.bg) v.setBackgroundColor_(r.bg);
    if (r.tint) v.setTintColor_(r.tint);
    if (r.textColor && v.setTextColor_) v.setTextColor_(r.textColor);
    const l = v.layer();
    if (l) {
      if (r.corner !== null && r.corner !== undefined) l.setCornerRadius_(r.corner);
      if (r.borderW !== null && r.borderW !== undefined) l.setBorderWidth_(r.borderW);
      if (r.borderC) l.setBorderColor_(r.borderC);
      if (r.shadowOp !== null && r.shadowOp !== undefined) l.setShadowOpacity_(r.shadowOp);
      if (r.shadowR !== null && r.shadowR !== undefined) l.setShadowRadius_(r.shadowR);
      if (r.shadowC) l.setShadowColor_(r.shadowC);
      l.setValue_forKeyPath_(1, "transform.scale");
      l.setValue_forKeyPath_(0, "transform.translation.x");
      l.setValue_forKeyPath_(0, "transform.translation.y");
      l.setValue_forKeyPath_(1, "transform.scale.y");
    }
    if (r.glassRemoved) { callIf(v, "sbh_applyDockGlass"); callIf(v, "sbh_applyGlass"); r.glassRemoved = false; }
  });
}
function restoreAll() { for (const r of records.slice()) restoreView(r.o); }
function setAlphaRate(v, rate) { const r = record(v); if (r.alpha !== null && r.alpha !== undefined) v.setAlpha_(r.alpha * rate); }
function applyGlass(v, mode) {
  if (!v || mode === "標準") return;
  const r = record(v);
  const has = callIf(v, "sbh_hasGlass");
  if (mode === "除去") { if (has) { callIf(v, "sbh_removeGlass"); r.glassRemoved = true; } }
  else if (mode === "クリア") { callIf(v, "sbh_applyClearGlass"); r.glassRemoved = false; }
  else if (mode === "通常") { callIf(v, "sbh_applyGlass"); r.glassRemoved = false; }
}
function layerStyle(v, cornerOn, corner, borderW, borderColor, shadowOn, shadowOp, shadowR, shadowColor) {
  const l = safe("layer", () => v.layer()); if (!l) return;
  record(v);
  if (cornerOn) { l.setCornerRadius_(corner); l.setMasksToBounds_(true); }
  if (borderW > 0) { l.setBorderWidth_(borderW); const c = colorOf(borderColor); if (c) l.setBorderColor_(c.CGColor()); }
  if (shadowOn) { l.setShadowOpacity_(shadowOp / 100); l.setShadowRadius_(shadowR);
                  l.setShadowOffset_([0, 0]); const c = colorOf(shadowColor); if (c) l.setShadowColor_(c.CGColor()); }
}
function batteryInfo() {
  return safe("battery", () => {
    const d = cls("UIDevice").currentDevice();
    d.setBatteryMonitoringEnabled_(true);
    return { level: d.batteryLevel() * 100, state: d.batteryState() }; // 2=charging 3=full
  }) || { level: 100, state: 0 };
}
function isPlaying() {
  return !!safe("playing", () => cls("SBMediaController").sharedInstance().isPlaying());
}

// ---------- status bar ----------
function applyStatusBar() {
  if (!on("sb_on")) return;
  safe("sb-clock", () => {
    const col = colorOf(P("sb_clock_color"));
    const rate = num("sb_clock_alpha") / 100;
    for (const cn of ["STUIStatusBarStringView", "_UIStatusBarStringView"]) {
      if (!cls(cn)) continue;
      for (const v of views(cn)) {
        const t = safe("text", () => v.text ? String(v.text()) : "") || "";
        const isClock = /\d{1,2}:\d{2}/.test(t);
        if (P("sb_clock_target") === "時計のみ" && !isClock) continue;
        record(v); setAlphaRate(v, rate);
        if (col && v.setTextColor_) v.setTextColor_(col);
      }
    }
  });
  safe("sb-carrier", () => {
    if (!P("sb_carrier_hide") || !cls("STUIStatusBar")) return;
    for (const bar of views("STUIStatusBar")) {
      const d = safe("data", () => bar.currentData() || bar.currentAggregatedData());
      const ce = d && safe("ce", () => d.cellularEntry());
      const carrier = ce && safe("carrier", () => String(ce.string()));
      if (!carrier) continue;
      for (const v of views("STUIStatusBarStringView")) {
        if (safe("t", () => String(v.text())) === carrier) { record(v); v.setHidden_(true); }
      }
    }
  });
  safe("sb-signal", () => {
    const col = colorOf(P("sb_signal_color"));
    const groups = [
      { names: ["STUIStatusBarWifiSignalView", "_UIStatusBarWifiSignalView"], rate: num("sb_wifi_alpha") / 100, hide: !!P("sb_wifi_hide") },
      { names: ["STUIStatusBarCellularSignalView", "STUIStatusBarCellularSmallSignalView",
                "STUIStatusBarCellularFlatSignalView", "_UIStatusBarCellularSignalView"],
        rate: num("sb_cell_alpha") / 100, hide: !!P("sb_cell_hide") },
    ];
    for (const g of groups) for (const cn of g.names) {
      if (!cls(cn)) continue;
      for (const v of views(cn)) { record(v); v.setHidden_(g.hide); setAlphaRate(v, g.rate); if (col) v.setTintColor_(col); }
    }
  });
  safe("sb-battery", () => {
    const info = batteryInfo();
    let fill = colorOf(P("sb_batt_fill_color"));
    if (info.state === 2 || info.state === 3) fill = colorOf(P("sb_batt_charge_color")) || fill;
    else if (info.level <= num("sb_batt_low_threshold")) fill = colorOf(P("sb_batt_low_color")) || fill;
    for (const cn of ["_UIBatteryView", "STUIStatusBarBatteryView", "STUIStatusBarStaticBatteryView"]) {
      if (!cls(cn)) continue;
      for (const v of views(cn)) {
        record(v);
        const body = colorOf(P("sb_batt_body_color")); if (body) callIf(v, "setBodyColor:", body);
        const pin = colorOf(P("sb_batt_pin_color")); if (pin) callIf(v, "setPinColor:", pin);
        const inactive = colorOf(P("sb_batt_inactive_color")); if (inactive) callIf(v, "setInactiveColor:", inactive);
        if (fill) callIf(v, "setFillColor:", fill);
        if (P("sb_batt_percent") !== "標準") callIf(v, "setShowsPercentage:", P("sb_batt_percent") === "表示" ? 1 : 0);
        if (P("sb_batt_rounded") !== "標準") callIf(v, "setRounded:", P("sb_batt_rounded") === "丸く" ? 1 : 0);
      }
    }
  });
}

// ---------- lock screen ----------
function applyLockScreen() {
  if (!on("ls_on")) return;
  safe("ls-date", () => {
    if (!cls("SBFLockScreenDateView")) return;
    for (const v of views("SBFLockScreenDateView"))
      safe("ls-date2", () => v.call("setTimeAlpha:subtitleAlpha:", num("ls_clock_alpha") / 100, num("ls_date_alpha") / 100));
  });
  safe("ls-quick", () => {
    if (!cls("CSQuickActionsView")) return;
    for (const v of views("CSQuickActionsView")) {
      record(v); v.setHidden_(!!P("ls_quick_hide")); setAlphaRate(v, num("ls_quick_alpha") / 100);
    }
  });
  safe("ls-lock", () => {
    for (const cn of ["SBUIProudLockIconView", "BKUIPearlPillContainerView"]) {
      if (!cls(cn)) continue;
      for (const v of views(cn)) {
        record(v); v.setHidden_(!!P("ls_lock_hide"));
        const l = safe("layer", () => v.layer());
        if (l) { l.setValue_forKeyPath_(num("ls_lock_x"), "transform.translation.x");
                 l.setValue_forKeyPath_(num("ls_lock_y"), "transform.translation.y");
                 l.setValue_forKeyPath_(num("ls_lock_scale") / 100, "transform.scale"); }
        const col = colorOf(P("ls_lock_color"));
        if (col) { if (!callIf(v, "setContentColor:", col)) v.setTintColor_(col); }
      }
    }
  });
}

// ---------- Dock ----------
function dockPlates() {
  const plates = [];
  const roots = [];
  for (const cn of ["SBDockView", "SBFloatingDockPlatterView", "SBFloatingDockView"])
    if (cls(cn)) for (const v of views(cn)) roots.push(v);
  for (const root of roots) {
    let found = descendants(root, 4).filter(v => {
      const n = className(v);
      return /(Background|Material|VisualEffect|Platter|Backdrop)/.test(n) && n.indexOf("Icon") < 0;
    });
    if (!found.length) { const bg = safe("dockbg", () => root.backgroundView && root.backgroundView()); if (bg) found = [bg]; }
    for (const f of found) plates.push(f);
    plates.push(root); // glass operations target the root/background
  }
  return plates;
}
function applyDock() {
  if (!on("dock_on")) return;
  safe("dock", () => {
    const plates = dockPlates();
    if (!plates.length) { logOnce("dock-none", "Dock view not found"); return; }
    for (const v of plates) {
      record(v);
      applyGlass(v, P("dock_glass"));
      const isRoot = /SBDockView|SBFloatingDock/.test(className(v));
      if (!isRoot) { // never fade the root: icons live inside it
        setAlphaRate(v, num("dock_bg_alpha") / 100);
        const col = colorOf(P("dock_bg_color")); if (col) v.setBackgroundColor_(col);
        layerStyle(v, !!P("dock_corner_on"), num("dock_corner"), num("dock_border_w"), P("dock_border_color"),
                   !!P("dock_shadow_on"), num("dock_shadow_op"), num("dock_shadow_radius"), "000000");
      }
    }
    if (P("dock_search_hide") && cls("SBHSearchPillView"))
      for (const v of views("SBHSearchPillView")) {
        const c = safe("pill", () => v.contentContainerView && v.contentContainerView());
        if (c) { record(c); c.setHidden_(true); }
      }
  });
}

// ---------- badges ----------
function applyBadges() {
  if (!on("badge_on") || !cls("SBIconBadgeView")) return;
  safe("badge", () => {
    const col = colorOf(P("badge_color"));
    const tcol = colorOf(P("badge_text_color"));
    for (const v of views("SBIconBadgeView")) {
      record(v);
      setAlphaRate(v, num("badge_alpha") / 100);
      if (col) callIf(v, "setOverrideBadgeBackgroundColor:", col);
      const tv = kvc(v, "textView");
      if (tv) { record(tv); tv.setHidden_(!!P("badge_dot")); if (tcol && tv.setTextColor_) tv.setTextColor_(tcol); }
      const l = safe("layer", () => v.layer());
      if (l) { l.setValue_forKeyPath_(num("badge_scale") / 100, "transform.scale");
               l.setValue_forKeyPath_(num("badge_x"), "transform.translation.x");
               l.setValue_forKeyPath_(num("badge_y"), "transform.translation.y"); }
    }
  });
}

// ---------- folders ----------
function applyFolders() {
  if (!on("folder_on")) return;
  safe("folder", () => {
    for (const cn of ["SBFolderIconBackgroundView", "SBHFolderIconBackgroundView"])
      if (cls(cn)) for (const v of views(cn)) {
        record(v); setAlphaRate(v, num("folder_closed_alpha") / 100);
        layerStyle(v, !!P("folder_corner_on"), num("folder_corner"), 0, null, false, 0, 0, null);
      }
    for (const cn of ["SBFolderBackgroundView", "SBHFolderBackgroundView"])
      if (cls(cn)) for (const v of views(cn)) {
        record(v); setAlphaRate(v, num("folder_open_alpha") / 100);
        layerStyle(v, !!P("folder_corner_on"), num("folder_corner"), 0, null, false, 0, 0, null);
      }
    if (cls("SBFolderIconImageView"))
      for (const v of views("SBFolderIconImageView")) {
        record(v);
        if (P("folder_glass_remove")) applyGlass(v, "除去");
        const ev = safe("effect", () => v.effectView && v.effectView());
        if (ev) { record(ev); setAlphaRate(ev, num("folder_mini_alpha") / 100); }
      }
  });
}

// ---------- icon labels ----------
function labelViewOf(iconView) {
  return safe("label", () => iconView.labelView && iconView.labelView()) || kvc(iconView, "_labelView");
}
function applyLabels() {
  if (!on("label_on") || !cls("SBIconView")) return;
  safe("label", () => {
    for (const v of views("SBIconView")) {
      const lv = labelViewOf(v); if (!lv) continue;
      const iconCls = safe("iconcls", () => className(v.icon && v.icon())) || "";
      record(lv);
      if (P("label_widget_hide") && iconCls.indexOf("Widget") >= 0) { lv.setHidden_(true); continue; }
      if (P("folder_name_hide") && iconCls.indexOf("Folder") >= 0) { lv.setHidden_(true); continue; }
      const dock = inDock(v);
      lv.setHidden_(dock ? !!P("label_dock_hide") : !!P("label_home_hide"));
      const col = colorOf(dock ? P("label_dock_color") : P("label_color"));
      if (col && lv.setTextColor_) lv.setTextColor_(col);
      if (P("label_shadow_on")) {
        const l = safe("layer", () => lv.layer());
        if (l) { l.setShadowOpacity_(num("label_shadow_op") / 100); l.setShadowRadius_(num("label_shadow_radius"));
                 l.setShadowOffset_([0, 1]); const sc = colorOf(P("label_shadow_color")); if (sc) l.setShadowColor_(sc.CGColor()); }
      }
    }
  });
}

// ---------- home bar ----------
function applyHomeBar() {
  if (!on("bar_on")) return;
  safe("bar", () => {
    const col = colorOf(P("bar_color"));
    const groups = [
      { cn: "SBHomeGrabberView", hide: !!P("bar_home_hide") },
      { cn: "CSHomeAffordanceView", hide: !!P("bar_lock_hide") },
    ];
    for (const g of groups) {
      if (!cls(g.cn)) continue;
      for (const v of views(g.cn)) {
        record(v); v.setHidden_(g.hide);
        if (col) { v.setTintColor_(col); for (const s of descendants(v, 3)) { record(s); s.setBackgroundColor_(col); } }
        const l = safe("layer", () => v.layer());
        if (l) l.setValue_forKeyPath_(num("bar_thick") / 100, "transform.scale.y");
      }
    }
  });
}

// ---------- Dynamic Island ----------
function islandKeyLines() {
  const out = [];
  if (!cls("SBSystemApertureContainerView")) return out;
  for (const c of views("SBSystemApertureContainerView")) {
    for (const key of ["_lightBkgKeyLineView", "_darkBkgKeyLineView"]) {
      const v = kvc(c, key); if (v) out.push(v);
    }
  }
  return out;
}
let islandApplying = false;
function applyIsland() {
  if (!on("di_on") || islandApplying) return;
  islandApplying = true;
  safe("island", () => {
    const lines = islandKeyLines();
    if (!lines.length) { logOnce("di-none", "Dynamic Island key-line views not found"); return; }
    let glowHex = P("di_glow_color"), borderHex = P("di_border_color");
    const charge = P("di_charge_color"), play = P("di_play_color");
    const info = batteryInfo(), playing = isPlaying();
    const charging = info.state === 2 || info.state === 3;
    const order = P("di_priority") === "再生優先"
      ? [[playing, play], [charging, charge]] : [[charging, charge], [playing, play]];
    for (const [cond, hex] of order) if (cond && hex) { glowHex = hex; borderHex = hex; break; }
    for (const v of lines) {
      record(v);
      applyGlass(v, P("di_glass"));
      setAlphaRate(v, num("di_alpha") / 100);
      layerStyle(v, false, 0, num("di_border_w"), borderHex,
                 !!P("di_glow_on"), num("di_glow_strength"), num("di_glow_radius"), glowHex);
    }
  });
  islandApplying = false;
}

// ---------- traffic meter ----------
let trafficLabel = null, lastTraffic = null, lastTrafficAt = 0;
function fmtBytes(n) {
  if (n < 1024) return Math.round(n) + " B";
  if (n < 1048576) return (n / 1024).toFixed(1) + " KB";
  if (n < 1073741824) return (n / 1048576).toFixed(1) + " MB";
  return (n / 1073741824).toFixed(2) + " GB";
}
function trafficState(rx, tx) {
  const today = new Date().toDateString();
  const parts = String(P("tr_state") || "").split("|");
  let baseRx = Number(parts[1]), baseTx = Number(parts[2]);
  if (parts[0] !== today || isNaN(baseRx) || isNaN(baseTx) || rx < baseRx || tx < baseTx) {
    baseRx = rx; baseTx = tx;
    safe("tr-save", () => setPref("tr_state", [today, baseRx, baseTx].join("|")));
  }
  return { rx: Math.max(0, rx - baseRx), tx: Math.max(0, tx - baseTx) };
}
function ensureTrafficLabel() {
  if (trafficLabel) return trafficLabel;
  return safe("tr-label", () => {
    const UILabel = cls("UILabel"); if (!UILabel) return null;
    let host = null;
    if (cls("SBSystemApertureContainerView")) {
      const c = views("SBSystemApertureContainerView")[0];
      if (c) host = safe("host", () => c.superview());
    }
    if (!host && cls("STUIStatusBarStringView")) {
      const s = views("STUIStatusBarStringView")[0];
      if (s) host = safe("host2", () => s.superview());
    }
    if (!host) { logOnce("tr-host", "traffic label host not found"); return null; }
    const label = UILabel.alloc().initWithFrame_([0, 0, 160, 22]);
    label.setTextAlignment_(1);
    label.setUserInteractionEnabled_(false);
    label.setClipsToBounds_(true);
    host.addSubview_(label);
    trafficLabel = label;
    return label;
  });
}
function trafficTick() {
  if (!on("tr_on")) { if (trafficLabel) safe("tr-hide", () => trafficLabel.setHidden_(true)); return; }
  safe("traffic", () => {
    const label = ensureTrafficLabel(); if (!label) return;
    const t = traffic(); if (!t) return;
    const rx = Number(t[0]), tx = Number(t[1]);
    const now = Date.now();
    let speed = 0;
    if (lastTraffic && now > lastTrafficAt)
      speed = Math.max(0, (rx + tx - lastTraffic) * 1000 / (now - lastTrafficAt));
    lastTraffic = rx + tx; lastTrafficAt = now;
    const today = trafficState(rx, tx);
    const f = P("tr_format");
    let text = "";
    if (f === "受信のみ") text = "↓ " + fmtBytes(today.rx);
    else if (f === "送信のみ") text = "↑ " + fmtBytes(today.tx);
    else if (f === "現在の速度") text = fmtBytes(speed) + "/s";
    else if (f === "合計+速度") text = fmtBytes(today.rx + today.tx) + " · " + fmtBytes(speed) + "/s";
    else text = "↓" + fmtBytes(today.rx) + " ↑" + fmtBytes(today.tx);
    const w = device.width || 390;
    const pos = P("tr_pos");
    let x = w / 2 - 80, y = 52;
    if (pos === "島の右") { x = w / 2 + 70; y = 14; }
    if (pos === "ステータスバー中央") { y = 14; }
    label.setFrame_([x + num("tr_x"), y + num("tr_y"), 160, 22]);
    label.setHidden_(false);
    label.setText_(text);
    const UIFont = cls("UIFont");
    if (UIFont) label.setFont_(UIFont.systemFontOfSize_(num("tr_size")));
    const tc = colorOf(P("tr_color")); if (tc) label.setTextColor_(tc);
    const bg = colorOf(P("tr_bg_color"), num("tr_bg_alpha") / 100);
    if (bg) label.setBackgroundColor_(bg);
    const l = label.layer(); if (l) l.setCornerRadius_(num("tr_corner"));
  });
}

// ---------- apply / restore orchestration ----------
let applying = false;
function applyAll(restoreFirst) {
  if (applying) return;
  if (!enabled) { restoreAll(); if (trafficLabel) safe("hide", () => trafficLabel.setHidden_(true)); return; }
  applying = true;
  // On settings change, restore first so turning a category off (or
  // clearing a color) returns it to stock, then re-apply enabled ones.
  // Periodic re-apply skips the restore to avoid flicker.
  if (restoreFirst) restoreAll();
  applyStatusBar(); applyLockScreen(); applyDock(); applyBadges();
  applyFolders(); applyLabels(); applyHomeBar(); applyIsland();
  applying = false;
  trafficTick();
}

// ---------- hooks (registered once, low frequency only) ----------
safe("hooks", () => {
  if (cls("SBIconView")) hook("SBIconView", "setIconLabelAlpha:", (self, orig, alpha) => {
    if (!on("label_on")) return orig(alpha);
    const dock = safe("dock?", () => inDock(self));
    const hide = dock ? P("label_dock_hide") : P("label_home_hide");
    const rate = (dock ? num("label_dock_alpha") : num("label_home_alpha")) / 100;
    return orig(hide ? 0 : alpha * rate);
  });
  if (cls("SBFLockScreenDateView")) hook("SBFLockScreenDateView", "setTimeAlpha:subtitleAlpha:", (self, orig, t, s) => {
    if (!on("ls_on")) return orig(t, s);
    return orig(t * num("ls_clock_alpha") / 100, s * num("ls_date_alpha") / 100);
  });
  if (cls("SBDashBoardStatusBarController"))
    hook("SBDashBoardStatusBarController", "setStatusBarAlpha:style:legibilitySettings:", (self, orig, a, st, leg) => {
      if (!on("ls_on")) return orig(a, st, leg);
      return orig(a * num("ls_sb_alpha") / 100, st, leg);
    });
  for (const [cn, alphaKey, hideKey] of [["SBHomeGrabberView", "bar_home_alpha", "bar_home_hide"],
                                         ["CSHomeAffordanceView", "bar_lock_alpha", "bar_lock_hide"]]) {
    if (!cls(cn)) continue;
    hook(cn, "setAlpha:", (self, orig, a) => {
      if (!on("bar_on")) return orig(a);
      return orig(P(hideKey) ? 0 : a * num(alphaKey) / 100);
    });
  }
  if (cls("SBSystemApertureContainerView")) {
    hook("SBSystemApertureContainerView", "_updateShadowStyleIfNeeded", (self, orig) => { const r = orig(); applyIsland(); return r; });
    hook("SBSystemApertureContainerView", "setKeyLineMode:", (self, orig, m) => { const r = orig(m); applyIsland(); return r; });
  }
});

if (typeof onAction === "function") onAction(key => {
  safe("action", () => {
    if (key === "reset_all") {
      for (const k in DEFAULTS) if (k !== "tr_state") setPref(k, DEFAULTS[k]);
      log("RightBerryAppearance: settings reset");
    } else if (key === "tr_reset") {
      const t = traffic();
      if (t) setPref("tr_state", [new Date().toDateString(), Number(t[0]), Number(t[1])].join("|"));
      log("RightBerryAppearance: traffic reset");
    }
    applyAll(true);
  });
});

onPrefs(() => applyAll(true));
onSwitch(state => { enabled = !!state; applyAll(true); });
every(5, () => applyAll(false));
every(1, trafficTick);
after(1, () => applyAll(false));
log("RightBerryAppearance loaded on", device.model, "iOS", device.system);
