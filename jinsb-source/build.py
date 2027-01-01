#!/usr/bin/env python3
"""RightBerry Appearance: package.json / tweak.js / public source generator.
Prefs spec is the single source of truth; JS defaults map is generated from it."""
import hashlib, json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
ID = "com.rightberry.appearance"
VERSION = "0.1.0"

def note(t): return {"kind": "note", "title": t}
def sw(k, t, d=False): return {"key": k, "title": t, "kind": "switch", "default": d}
def sl(k, t, d, mn, mx, st=1): return {"key": k, "title": t, "kind": "slider", "default": d, "min": mn, "max": mx, "step": st}
def tx(k, t, d=""): return {"key": k, "title": t, "kind": "text", "default": d}
def ch(k, t, d, opts): return {"key": k, "title": t, "kind": "choice", "default": d, "options": opts}
def act(k, t): return {"key": k, "title": t, "kind": "action"}

PREFS = [
    note("色は RRGGBB（例: FF3B30）で入力。空欄 = 標準のまま変更しません。"),
    act("reset_all", "全設定を初期値に戻す"),
    note("【ステータスバー】"),
    sw("sb_on", "ステータスバー設定を有効化", True),
    tx("sb_clock_color", "時計の色 (RRGGBB)"),
    ch("sb_clock_target", "色を変える対象", "時計のみ", ["時計のみ", "全テキスト"]),
    sl("sb_clock_alpha", "時計の不透明度 (%)", 100, 0, 100),
    sw("sb_carrier_hide", "キャリア名を隠す"),
    sl("sb_wifi_alpha", "Wi-Fiアイコンの不透明度 (%)", 100, 0, 100),
    sw("sb_wifi_hide", "Wi-Fiアイコンを隠す"),
    sl("sb_cell_alpha", "電波アイコンの不透明度 (%)", 100, 0, 100),
    sw("sb_cell_hide", "電波アイコンを隠す"),
    tx("sb_signal_color", "Wi-Fi・電波の色 (RRGGBB)"),
    tx("sb_batt_body_color", "電池の外枠の色 (RRGGBB)"),
    tx("sb_batt_fill_color", "電池の残量バーの色 (RRGGBB)"),
    tx("sb_batt_pin_color", "電池の突起の色 (RRGGBB)"),
    tx("sb_batt_inactive_color", "電池の空き部分の色 (RRGGBB)"),
    tx("sb_batt_low_color", "電池が少ないときの色 (RRGGBB)", "FF3B30"),
    sl("sb_batt_low_threshold", "少ないとみなす残量 (%)", 20, 0, 50),
    tx("sb_batt_charge_color", "充電中の電池の色 (RRGGBB)", "34C759"),
    ch("sb_batt_percent", "電池残量の数字", "標準", ["標準", "表示", "非表示"]),
    ch("sb_batt_rounded", "電池の形", "標準", ["標準", "丸く", "四角く"]),
    note("【今日の通信量表示】traffic() で積算します（Wi-Fi+モバイル合算）。"),
    sw("tr_on", "通信量表示を有効化"),
    ch("tr_format", "表示内容", "今日の合計", ["今日の合計", "受信のみ", "送信のみ", "現在の速度", "合計+速度"]),
    ch("tr_pos", "表示位置", "島の下", ["島の下", "島の右", "ステータスバー中央"]),
    sl("tr_x", "横位置の調整 (pt)", 0, -200, 200),
    sl("tr_y", "縦位置の調整 (pt)", 0, -20, 160),
    sl("tr_size", "文字サイズ (pt)", 11, 8, 20),
    tx("tr_color", "文字の色 (RRGGBB)", "FFFFFF"),
    tx("tr_bg_color", "背景の色 (RRGGBB)", "000000"),
    sl("tr_bg_alpha", "背景の不透明度 (%)", 35, 0, 100),
    sl("tr_corner", "背景の角丸 (pt)", 8, 0, 20),
    act("tr_reset", "今日の通信量をリセット"),
    tx("tr_state", "通信量の保存データ（触らないでください）"),
    note("【ロック画面】"),
    sw("ls_on", "ロック画面設定を有効化", True),
    sl("ls_clock_alpha", "時計の不透明度 (%)", 100, 0, 100),
    sl("ls_date_alpha", "日付の不透明度 (%)", 100, 0, 100),
    sl("ls_quick_alpha", "ライト・カメラボタンの不透明度 (%)", 100, 0, 100),
    sw("ls_quick_hide", "ライト・カメラボタンを隠す"),
    sw("ls_lock_hide", "Face IDの錠アイコンを隠す"),
    tx("ls_lock_color", "錠アイコンの色 (RRGGBB)"),
    sl("ls_lock_scale", "錠アイコンの大きさ (%)", 100, 40, 180, 5),
    sl("ls_lock_x", "錠アイコンの横位置 (pt)", 0, -180, 180, 2),
    sl("ls_lock_y", "錠アイコンの縦位置 (pt)", 0, -60, 600, 2),
    sl("ls_sb_alpha", "ロック画面のステータスバー不透明度 (%)", 100, 0, 100),
    note("【Dock】列数などのレイアウトはAtriaと競合するため変更しません。"),
    sw("dock_on", "Dock設定を有効化", True),
    sl("dock_bg_alpha", "Dock背景の不透明度 (%)", 100, 0, 100),
    ch("dock_glass", "Dock背景のガラス", "標準", ["標準", "除去", "クリア", "通常"]),
    tx("dock_bg_color", "Dock背景の色 (RRGGBB)"),
    sw("dock_corner_on", "Dock背景の角丸を変更する"),
    sl("dock_corner", "Dock背景の角丸 (pt)", 30, 0, 60),
    sl("dock_border_w", "Dock枠線の太さ (pt)", 0, 0, 5, 0.5),
    tx("dock_border_color", "Dock枠線の色 (RRGGBB)", "FFFFFF"),
    sw("dock_shadow_on", "Dockの影を変更する"),
    sl("dock_shadow_op", "Dockの影の濃さ (%)", 35, 0, 100),
    sl("dock_shadow_radius", "Dockの影のぼかし (pt)", 12, 0, 40),
    sw("dock_search_hide", "検索ピルを隠す"),
    note("【バッジ】"),
    sw("badge_on", "バッジ設定を有効化", True),
    tx("badge_color", "バッジ背景の色 (RRGGBB)"),
    tx("badge_text_color", "バッジ数字の色 (RRGGBB)"),
    sl("badge_alpha", "バッジの不透明度 (%)", 100, 0, 100),
    sw("badge_dot", "数字を隠してドット化する"),
    sl("badge_scale", "バッジの大きさ (%)", 100, 40, 160, 5),
    sl("badge_x", "バッジの横位置 (pt)", 0, -20, 20),
    sl("badge_y", "バッジの縦位置 (pt)", 0, -20, 20),
    note("【フォルダ】"),
    sw("folder_on", "フォルダ設定を有効化", True),
    sl("folder_closed_alpha", "閉じたフォルダ背景の不透明度 (%)", 100, 0, 100),
    sl("folder_open_alpha", "開いたフォルダ背景の不透明度 (%)", 100, 0, 100),
    sw("folder_glass_remove", "閉じたフォルダのガラスを除去"),
    sw("folder_corner_on", "フォルダ背景の角丸を変更する"),
    sl("folder_corner", "フォルダ背景の角丸 (pt)", 24, 0, 60),
    sl("folder_mini_alpha", "フォルダ内ミニアイコンの不透明度 (%)", 100, 0, 100),
    sw("folder_name_hide", "フォルダ名を隠す"),
    note("【アイコン名】"),
    sw("label_on", "アイコン名設定を有効化", True),
    sl("label_home_alpha", "ホーム画面の名前の不透明度 (%)", 100, 0, 100),
    sl("label_dock_alpha", "Dock内の名前の不透明度 (%)", 100, 0, 100),
    sw("label_home_hide", "ホーム画面の名前を隠す"),
    sw("label_dock_hide", "Dock内の名前を隠す"),
    tx("label_color", "ホーム画面の名前の色 (RRGGBB)"),
    tx("label_dock_color", "Dock内の名前の色 (RRGGBB)"),
    sw("label_shadow_on", "名前の影を変更する"),
    tx("label_shadow_color", "名前の影の色 (RRGGBB)", "000000"),
    sl("label_shadow_op", "名前の影の濃さ (%)", 60, 0, 100),
    sl("label_shadow_radius", "名前の影のぼかし (pt)", 3, 0, 10, 0.5),
    sw("label_widget_hide", "ウィジェット名を隠す"),
    note("【ホームバー】アプリ内は対象外です。"),
    sw("bar_on", "ホームバー設定を有効化", True),
    sl("bar_home_alpha", "ホーム画面バーの不透明度 (%)", 100, 0, 100),
    sl("bar_lock_alpha", "ロック画面バーの不透明度 (%)", 100, 0, 100),
    sw("bar_home_hide", "ホーム画面バーを隠す"),
    sw("bar_lock_hide", "ロック画面バーを隠す"),
    tx("bar_color", "ホームバーの色 (RRGGBB)"),
    sl("bar_thick", "ホームバーの太さ (%)", 100, 20, 300, 5),
    note("【Dynamic Island】Live Activity表示中にも再適用します。"),
    sw("di_on", "Dynamic Island設定を有効化", True),
    sl("di_alpha", "島の背景の不透明度 (%)", 100, 0, 100),
    ch("di_glass", "島のガラス", "標準", ["標準", "クリア", "通常", "除去"]),
    sw("di_glow_on", "島の枠グロー（影）を有効化"),
    tx("di_glow_color", "グローの色 (RRGGBB)", "64D2FF"),
    sl("di_glow_strength", "グローの強さ (%)", 60, 0, 100),
    sl("di_glow_radius", "グローのぼかし (pt)", 16, 0, 40),
    sl("di_border_w", "島の枠線の太さ (pt)", 0, 0, 5, 0.5),
    tx("di_border_color", "島の枠線の色 (RRGGBB)", "FFFFFF"),
    tx("di_charge_color", "充電中のグロー・枠の色 (RRGGBB)"),
    tx("di_play_color", "再生中のグロー・枠の色 (RRGGBB)"),
    ch("di_priority", "色連動の優先順位", "充電優先", ["充電優先", "再生優先"]),
]

DEFAULTS = {p["key"]: p["default"] for p in PREFS if "key" in p and "default" in p}

PACKAGE = {
    "id": ID,
    "name": "RightBerry Appearance",
    "version": VERSION,
    "author": "RightBerry",
    "description": "ステータスバー・ロック画面・Dock・バッジ・フォルダ・アイコン名・ホームバー・Dynamic Islandの見た目を細かく設定できる日本語Tweak。今日の通信量表示付き。",
    "section": "Appearance",
    "prefs": PREFS,
}

JS = r'''// RightBerry Appearance 0.1.0 - original implementation.
// Display customization for SpringBoard: status bar, lock screen, Dock,
// badges, folders, icon labels, home bar, Dynamic Island, traffic meter.
// No external requests. Every category can be turned off and restores
// what it changed; missing classes disable only that item (logged once).

const DEFAULTS = __DEFAULTS__;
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
'''

def main():
    js = JS.replace("__DEFAULTS__", json.dumps(DEFAULTS, ensure_ascii=False))
    tweak_dir = os.path.join(ROOT, "tweaks", "RightBerryAppearance")
    os.makedirs(tweak_dir, exist_ok=True)
    with open(os.path.join(tweak_dir, "package.json"), "w") as f:
        json.dump(PACKAGE, f, ensure_ascii=False, indent=1)
    with open(os.path.join(tweak_dir, "tweak.js"), "w") as f:
        f.write(js)
    # source.json (template form)
    with open(os.path.join(ROOT, "source.json"), "w") as f:
        json.dump({"name": "RightBerry", "description": "RightBerryのjinsb用Tweakソース（日本語設定）。",
                   "icon": "icon.png"}, f, ensure_ascii=False, indent=1)
    # public package (index + packages form)
    pkg = dict(PACKAGE); pkg["script"] = js
    pub_pkg_dir = os.path.join(ROOT, "public", "packages")
    os.makedirs(pub_pkg_dir, exist_ok=True)
    pkg_name = f"{ID}-{VERSION}.json"
    pkg_path = os.path.join(pub_pkg_dir, pkg_name)
    with open(pkg_path, "w") as f:
        json.dump(pkg, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(pkg_path, "rb").read()).hexdigest()
    repo = {"name": "RightBerry",
            "description": "RightBerryのjinsb用Tweakソース（日本語設定）。",
            "icon": "icon.png",
            "packages": [{"id": ID, "name": PACKAGE["name"], "version": VERSION,
                          "author": "RightBerry", "description": PACKAGE["description"],
                          "section": "Appearance", "file": f"packages/{pkg_name}",
                          "sha256": sha, "icon": f"icons/{ID}.png"}]}
    with open(os.path.join(ROOT, "public", "repo.json"), "w") as f:
        json.dump(repo, f, ensure_ascii=False, indent=1)
    print("prefs:", len(PREFS), "sha256:", sha)

if __name__ == "__main__":
    main()
