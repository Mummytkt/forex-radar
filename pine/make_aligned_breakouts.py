"""Builds MummyTKT_AlignedBreakouts.pine (standalone, owner 2026-12-04) from the live script's structure engine.

The engine (external + internal layers at any depth, the most recent break on any layer) is copied from
MummyTKT_BiasPointer.pine so the breaks are exactly the Bias Pointer's. Re-run this after the engine changes.
"""
SRC = 'C:/Users/u/forex-radar/pine/MummyTKT_BiasPointer.pine'
OUT = 'C:/Users/u/forex-radar/pine/MummyTKT_AlignedBreakouts.pine'

lines = open(SRC, encoding='utf-8').read().split('\n')
start = next(i for i, l in enumerate(lines) if l.startswith('// A break: a wick beyond the level'))
end = next(i for i, l in enumerate(lines) if 'b_t[1] + 0 * nz(t_keep)]' in l)
engine = '\n'.join(lines[start:end + 1])
# sh = how many candles back the state is read: 1 on a higher timeframe (its last COMPLETED candle, no repaint),
# 0 when it is the chart's own timeframe (so an H4 break shows on the H4 candle that made it, not one later)
engine = engine.replace('f_structure(bool bd, bool bw) =>', 'f_structure(bool bd, bool bw, int sh) =>')
ret_at = engine.index('    [c_dir[1]')
engine = engine[:ret_at] + engine[ret_at:].replace('[1]', '[sh]')
assert engine.count('[sh]') == 16, engine.count('[sh]')

HEADER = '''//@version=6
// ─────────────────────────────────────────────────────────────────────────────
// MummyTKT — Aligned Breakouts (standalone, for testing) · 2026-12-04
//
// The most recent breakout on Monthly, Weekly, Daily and H4. A breakout = a candle BODY closing
// beyond an A-shape (up) or V-shape (down) level, external OR internal: the Bias Pointer's own
// structure engine, run on each timeframe. OC breaks don't count.
//
// Alert when H4 breaks and the last break on Weekly and Daily is the same way:
//   4TF = Monthly agrees too, 3TF = Monthly's last break is the other way.
// Sells: until Monthly breaks up, it waits for Weekly down, then Daily down (while Weekly stays
// down), then the H4 break down = alert. Buys are the mirror.
//
// Put it on an H4 chart (or lower). The table (top right) shows each timeframe's last break.
// Alerts: create one alert on this indicator with "Any alert() function call".
// ─────────────────────────────────────────────────────────────────────────────

indicator("MummyTKT — Aligned Breakouts", overlay = true, max_lines_count = 100, max_labels_count = 300, max_bars_back = 5000)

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

// ── Each timeframe's structure (body levels, body-close breaks) ─────────────
f_sh(string tf) =>
    tf == timeframe.period ? 0 : 1

[m_cd, m_hi, m_lo, m_hf, m_lf, m_ht, m_lt, m_cnt, m_dir, m_lvl, m_opp, m_da, m_dat, m_dv, m_dvt, m_bt] = request.security(syminfo.tickerid, tf_m, f_structure(true, false, f_sh(tf_m)), lookahead = barmerge.lookahead_on)
[w_cd, w_hi, w_lo, w_hf, w_lf, w_ht, w_lt, w_cnt, w_dir, w_lvl, w_opp, w_da, w_dat, w_dv, w_dvt, w_bt] = request.security(syminfo.tickerid, tf_w, f_structure(true, false, f_sh(tf_w)), lookahead = barmerge.lookahead_on)
[d_cd, d_hi, d_lo, d_hf, d_lf, d_ht, d_lt, d_cnt, d_dir, d_lvl, d_opp, d_da, d_dat, d_dv, d_dvt, d_bt] = request.security(syminfo.tickerid, tf_d, f_structure(true, false, f_sh(tf_d)), lookahead = barmerge.lookahead_on)
[h_cd, h_hi, h_lo, h_hf, h_lf, h_ht, h_lt, h_cnt, h_dir, h_lvl, h_opp, h_da, h_dat, h_dv, h_dvt, h_bt] = request.security(syminfo.tickerid, tf_h, f_structure(true, false, f_sh(tf_h)), lookahead = barmerge.lookahead_on)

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
