"""Builds MummyTKT_AlignedBreakouts.pine (standalone, owner 2026-12-04) from the live script's structure engine.

The engine (external + internal layers at any depth, the most recent break on any layer) is copied from
MummyTKT_BiasPointer.pine so the breaks are exactly the Bias Pointer's. Re-run this after the engine changes.
"""
SRC = 'C:/Users/u/forex-radar/pine/MummyTKT_BiasPointer.pine'
OUT = 'C:/Users/u/forex-radar/pine/MummyTKT_AlignedBreakouts.pine'

# Owner, 2026-12-04: the last break on each timeframe = the most recent candle BODY close beyond the latest
# A-shape (up) or V-shape (down). Checked against her marked Monthly breaks on AUDUSD, AUDJPY, EURJPY, CHFJPY.
# (The Bias Pointer's nested structure engine skipped some of these, so it is no longer used here.)
engine = '''// A-shape = a bullish candle then a bearish one; its level = the higher body top of the two.
// V-shape = a bearish candle then a bullish one; its level = the lower body bottom of the two.
// A break = a candle BODY closing beyond the latest unbroken A (up) or V (down). The last one wins.
f_last(int sh) =>
    var float  la   = na
    var int    la_t = na
    var float  lv   = na
    var int    lv_t = na
    var string dir  = "none"
    var float  lvl  = na
    var int    lt   = na
    var int    cnt  = 0
    if not na(la) and close > la
        dir := "bullish", lvl := la, lt := la_t, cnt := cnt + 1, la := na
    if not na(lv) and close < lv
        dir := "bearish", lvl := lv, lt := lv_t, cnt := cnt + 1, lv := na
    if close[1] > open[1] and close < open
        la := math.max(close[1], open)
        la_t := close[1] >= open ? time[1] : time
    if close[1] < open[1] and close > open
        lv := math.min(close[1], open)
        lv_t := close[1] <= open ? time[1] : time
    // sh = 1: a higher timeframe read with lookahead: its last COMPLETED candle (no repaint).
    // sh = 0: the chart's own or a lower timeframe: the latest candle, but only once it has CLOSED
    int k = sh == 1 ? 1 : barstate.isconfirmed ? 0 : 1
    [dir[k], lvl[k], lt[k], cnt[k]]'''

HEADER = '''//@version=6
// ─────────────────────────────────────────────────────────────────────────────
// MummyTKT — Aligned Breakouts (standalone, for testing) · 2026-12-04
//
// The most recent breakout on Monthly, Weekly, Daily and H4. A breakout = a candle BODY closing
// beyond the latest A-shape (up) or V-shape (down) level. The newest such close on each timeframe
// is its last break. OC breaks don't count.
//
// Alert when H4 breaks and the last break on Weekly and Daily is the same way:
//   4TF = Monthly agrees too, 3TF = Monthly's last break is the other way.
// Sells: until Monthly breaks up, it waits for Weekly down, then Daily down (while Weekly stays
// down), then the H4 break down = alert. Buys are the mirror.
//
// Put it on an H4 chart (or lower). The table (top right) shows each timeframe's last break.
// Alerts: create one alert on this indicator with "Any alert() function call".
// ─────────────────────────────────────────────────────────────────────────────

indicator("MummyTKT — Aligned Breakouts", overlay = true, max_lines_count = 100, max_labels_count = 300, max_bars_back = 500)

const string G_TF = "1 · Timeframes"
const string G_LN = "2 · Lines"
const string G_TB = "3 · Table"
const string G_AL = "4 · Alerts"

string tf_m  = input.timeframe("1M", "Monthly", group = G_TF)
string tf_w  = input.timeframe("1W", "Weekly", group = G_TF)
string tf_d  = input.timeframe("1D", "Daily", group = G_TF)
string tf_h  = input.timeframe("240", "H4", group = G_TF)

bool   ln_on = input.bool(true, "Show each timeframe's last broken level", group = G_LN)
color  c_bull = input.color(#22c55e, "Bullish", group = G_LN, inline = "c")
color  c_bear = input.color(#ef4444, "Bearish", group = G_LN, inline = "c")
int    w_mw  = input.int(3, "Monthly line width", minval = 1, maxval = 6, group = G_LN, inline = "wm")
string s_mw  = input.string("Solid", "", options = ["Solid", "Dashed", "Dotted"], group = G_LN, inline = "wm")
int    w_ww  = input.int(2, "Weekly line width", minval = 1, maxval = 6, group = G_LN, inline = "ww")
string s_ww  = input.string("Solid", "", options = ["Solid", "Dashed", "Dotted"], group = G_LN, inline = "ww")
int    w_dw  = input.int(2, "Daily line width", minval = 1, maxval = 6, group = G_LN, inline = "wd")
string s_dw  = input.string("Solid", "", options = ["Solid", "Dashed", "Dotted"], group = G_LN, inline = "wd")
int    w_hw  = input.int(1, "H4 line width", minval = 1, maxval = 6, group = G_LN, inline = "wh")
string s_hw  = input.string("Dashed", "", options = ["Solid", "Dashed", "Dotted"], group = G_LN, inline = "wh")
bool   mk_on = input.bool(true, "Mark alerts on the chart", group = G_LN)

string tb_pos = input.string("Top right", "Table position", options = ["Top right", "Bottom right", "Top left", "Bottom left"], group = G_TB)
string tb_sz  = input.string("Small", "Text size", options = ["Tiny", "Small", "Normal"], group = G_TB)

bool   al_4 = input.bool(true, "Alert 4TF (Monthly, Weekly, Daily, H4)", group = G_AL)
bool   al_3 = input.bool(true, "Alert 3TF (Weekly, Daily, H4; Monthly the other way)", group = G_AL)

'''

BODY = '''

// ── Each timeframe's last break (body levels, body-close breaks) ─────────────
// higher timeframes: lookahead, last completed candle; the chart's own and lower ones: latest CLOSED candle
[m_dir1, m_lvl1, m_bt1, m_cnt1] = request.security(syminfo.tickerid, tf_m, f_last(1), lookahead = barmerge.lookahead_on)
[m_dir0, m_lvl0, m_bt0, m_cnt0] = request.security(syminfo.tickerid, tf_m, f_last(0), lookahead = barmerge.lookahead_off)
bool   m_hi  = timeframe.in_seconds(tf_m) > timeframe.in_seconds()
string m_dir = m_hi ? m_dir1 : m_dir0
float m_lvl = m_hi ? m_lvl1 : m_lvl0
int m_bt = m_hi ? m_bt1 : m_bt0
int m_cnt = m_hi ? m_cnt1 : m_cnt0
[w_dir1, w_lvl1, w_bt1, w_cnt1] = request.security(syminfo.tickerid, tf_w, f_last(1), lookahead = barmerge.lookahead_on)
[w_dir0, w_lvl0, w_bt0, w_cnt0] = request.security(syminfo.tickerid, tf_w, f_last(0), lookahead = barmerge.lookahead_off)
bool   w_hi  = timeframe.in_seconds(tf_w) > timeframe.in_seconds()
string w_dir = w_hi ? w_dir1 : w_dir0
float w_lvl = w_hi ? w_lvl1 : w_lvl0
int w_bt = w_hi ? w_bt1 : w_bt0
int w_cnt = w_hi ? w_cnt1 : w_cnt0
[d_dir1, d_lvl1, d_bt1, d_cnt1] = request.security(syminfo.tickerid, tf_d, f_last(1), lookahead = barmerge.lookahead_on)
[d_dir0, d_lvl0, d_bt0, d_cnt0] = request.security(syminfo.tickerid, tf_d, f_last(0), lookahead = barmerge.lookahead_off)
bool   d_hi  = timeframe.in_seconds(tf_d) > timeframe.in_seconds()
string d_dir = d_hi ? d_dir1 : d_dir0
float d_lvl = d_hi ? d_lvl1 : d_lvl0
int d_bt = d_hi ? d_bt1 : d_bt0
int d_cnt = d_hi ? d_cnt1 : d_cnt0
[h_dir1, h_lvl1, h_bt1, h_cnt1] = request.security(syminfo.tickerid, tf_h, f_last(1), lookahead = barmerge.lookahead_on)
[h_dir0, h_lvl0, h_bt0, h_cnt0] = request.security(syminfo.tickerid, tf_h, f_last(0), lookahead = barmerge.lookahead_off)
bool   h_hi  = timeframe.in_seconds(tf_h) > timeframe.in_seconds()
string h_dir = h_hi ? h_dir1 : h_dir0
float h_lvl = h_hi ? h_lvl1 : h_lvl0
int h_bt = h_hi ? h_bt1 : h_bt0
int h_cnt = h_hi ? h_cnt1 : h_cnt0

// ── Alignment ────────────────────────────────────────────────────────────────
f_word(string d) =>
    d == "bullish" ? "Bullish" : d == "bearish" ? "Bearish" : "—"
f_col(string d) =>
    d == "bullish" ? c_bull : d == "bearish" ? c_bear : color.gray

bool   h_new  = bar_index > 0 and not na(h_cnt) and h_cnt != nz(h_cnt[1]) and (h_dir == "bullish" or h_dir == "bearish")
bool   wd_ok  = h_dir == w_dir and h_dir == d_dir
bool   m_ok   = m_dir == h_dir
string side   = h_dir == "bullish" ? "BUY" : "SELL"
int    n_tf   = wd_ok ? (m_ok ? 4 : 3) : 0

// ── Alert on the H4 break ────────────────────────────────────────────────────
if h_new and wd_ok and ((m_ok and al_4) or (not m_ok and al_3))
    string ar = h_dir == "bullish" ? "↑" : "↓"
    string msg = syminfo.ticker + " " + str.tostring(n_tf) + "TF " + side + "\\n" +
         "M" + (m_dir == "bullish" ? "↑" : m_dir == "bearish" ? "↓" : "–") + " W" + ar + " D" + ar + " H4" + ar + "\\n" +
         "H4 broke " + (h_dir == "bullish" ? "above " : "below ") + str.tostring(h_lvl, format.mintick)
    alert(msg, alert.freq_once_per_bar_close)
    if mk_on
        label.new(bar_index, h_dir == "bullish" ? low : high, str.tostring(n_tf) + "TF " + ar,
             style = h_dir == "bullish" ? label.style_label_up : label.style_label_down,
             color = color.new(f_col(h_dir), 10), textcolor = color.white, size = size.small,
             tooltip = msg)

// ── Lines: each timeframe's last broken level, from where it formed ─────────
var line  l_m = na
var line  l_w = na
var line  l_d = na
var line  l_h = na
var label t_m = na
var label t_w = na
var label t_d = na
var label t_h = na

f_sty(string s) =>
    s == "Dashed" ? line.style_dashed : s == "Dotted" ? line.style_dotted : line.style_solid

// a timeframe's line shows only on that timeframe and lower charts (owner, 2026-12-04)
f_line(line ln, label lb, string name, string dir, float lvl, int bt, int wd, string sty, string tf) =>
    line.delete(ln)
    label.delete(lb)
    line nl = na
    label nb = na
    if ln_on and timeframe.in_seconds() <= timeframe.in_seconds(tf) and not na(lvl) and not na(bt) and (dir == "bullish" or dir == "bearish")
        nl := line.new(bt, lvl, time, lvl, xloc = xloc.bar_time, extend = extend.right, color = f_col(dir), width = wd,
             style = f_sty(sty))
        nb := label.new(bar_index + 3, lvl, name + " " + (dir == "bullish" ? "↑ broke above" : "↓ broke below"),
             style = label.style_label_lower_left, color = color(na), textcolor = f_col(dir), size = size.small)
    [nl, nb]

if barstate.islast
    [a1, b1] = f_line(l_m, t_m, "M", m_dir, m_lvl, m_bt, w_mw, s_mw, tf_m)
    l_m := a1, t_m := b1
    [a2, b2] = f_line(l_w, t_w, "W", w_dir, w_lvl, w_bt, w_ww, s_ww, tf_w)
    l_w := a2, t_w := b2
    [a3, b3] = f_line(l_d, t_d, "D", d_dir, d_lvl, d_bt, w_dw, s_dw, tf_d)
    l_d := a3, t_d := b3
    [a4, b4] = f_line(l_h, t_h, "H4", h_dir, h_lvl, h_bt, w_hw, s_hw, tf_h)
    l_h := a4, t_h := b4

// ── Table (top right, narrow) ────────────────────────────────────────────────
f_pos(string p) =>
    p == "Bottom right" ? position.bottom_right : p == "Top left" ? position.top_left : p == "Bottom left" ? position.bottom_left : position.top_right
f_tsz(string s) =>
    s == "Tiny" ? size.tiny : s == "Normal" ? size.normal : size.small

var table tb = table.new(f_pos(tb_pos), 2, 6, bgcolor = color.new(#0f1420, 15), border_color = color.new(#334155, 0), border_width = 1)
if barstate.isfirst
    table.merge_cells(tb, 0, 0, 1, 0)
    table.merge_cells(tb, 0, 5, 1, 5)
if barstate.islast
    sz = f_tsz(tb_sz)
    table.cell(tb, 0, 0, "Last break", text_color = color.gray, text_size = sz)
    table.cell(tb, 0, 1, "Monthly", text_color = color.white, text_size = sz, text_halign = text.align_left)
    table.cell(tb, 1, 1, f_word(m_dir), text_color = f_col(m_dir), text_size = sz)
    table.cell(tb, 0, 2, "Weekly", text_color = color.white, text_size = sz, text_halign = text.align_left)
    table.cell(tb, 1, 2, f_word(w_dir), text_color = f_col(w_dir), text_size = sz)
    table.cell(tb, 0, 3, "Daily", text_color = color.white, text_size = sz, text_halign = text.align_left)
    table.cell(tb, 1, 3, f_word(d_dir), text_color = f_col(d_dir), text_size = sz)
    table.cell(tb, 0, 4, "H4", text_color = color.white, text_size = sz, text_halign = text.align_left)
    table.cell(tb, 1, 4, f_word(h_dir), text_color = f_col(h_dir), text_size = sz)
    bool all4 = m_dir == w_dir and w_dir == d_dir and d_dir == h_dir and h_dir != "none"
    bool all3 = not all4 and w_dir == d_dir and d_dir == h_dir and h_dir != "none"
    string st = all4 ? "4TF aligned " + (h_dir == "bullish" ? "↑" : "↓") : all3 ? "3TF aligned " + (h_dir == "bullish" ? "↑" : "↓") : "Not aligned"
    color  sc = all4 or all3 ? f_col(h_dir) : color.gray
    table.cell(tb, 0, 5, st, text_color = sc, text_size = sz)
'''

open(OUT, 'w', encoding='utf-8').write(HEADER + engine + BODY)
print('wrote', OUT, len((HEADER + engine + BODY).split('\n')), 'lines')
