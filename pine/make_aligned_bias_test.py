"""Builds MummyTKT_BiasPointer_AlignedTEST.pine (owner, 2026-12-04): the live Bias Pointer + the Aligned
Breakouts alignment (Monthly / Weekly / Daily / H4 last breaks). The live script is NOT changed.

The owner's rules (2026-12-04):
  * An alert comes through only when Weekly and Daily (and Monthly for 4TF) already agree with it AND
    H4's most recent break is in line too. H4 against = wait for H4 to break back in line.
  * Tag: 4TF when Monthly agrees, else 3TF.
  * Not aligned: a setting, "Stay silent" (grey mark only) or "Send, marked not aligned".
  * Plan: whatever the Bias Pointer is set to (she uses Daily -> H4).
Re-run after the live Bias Pointer changes.
"""
SRC = 'C:/Users/u/forex-radar/pine/MummyTKT_BiasPointer.pine'
OUT = 'C:/Users/u/forex-radar/pine/MummyTKT_BiasPointer_AlignedTEST.pine'

s = open(SRC, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a))
    s = s.replace(a, b)


rep('// MummyTKT\'s Bias Pointer v14: the MTF Storyline with alerts · 2026-11-04',
    '// MummyTKT\'s Bias Pointer v14 + ALIGNMENT (TEST, 2026-12-04): the live Bias Pointer, with its alerts\n'
    '// passed only when the chain is complete: Weekly, then Daily, then H4 broke that way, in that order (4TF when the Monthly last break agrees, 3TF when it does not). Live script unchanged.\n'
    '// MummyTKT\'s Bias Pointer v14: the MTF Storyline with alerts · 2026-11-04')
rep('indicator("MummyTKT Bias Pointer",', 'indicator("MummyTKT Bias Pointer — Aligned TEST",')
# the alignment table replaces the Bias Pointer's status table (owner, 2026-12-04): status table off by default
rep('bool   tb_on    = input.bool(true, "Status table"', 'bool   tb_on    = input.bool(false, "Status table"')

# settings for the alignment
rep('string wh_secret = input.string("", "Webhook secret", group = G_AL)\n',
    'string wh_secret = input.string("", "Webhook secret", group = G_AL)\n'
    'const string G_AG = "7b · Alignment (TEST)"\n'
    'string ag_na    = input.string("Stay silent", "When not aligned", options = ["Stay silent", "Send, marked not aligned"], group = G_AG,\n'
    '     tooltip = "Aligned = the chain is complete in the alert direction: a Weekly break, then a Daily break inside the Weekly breakout candle or after it, then an H4 break on or after the Daily break (4TF: the Monthly last break is the same way; 3TF: it is the other way). Stay silent: only a grey mark on the chart.")\n'
    'bool   ag_tb    = input.bool(true, "Alignment table", group = G_AG, inline = "agt")\n'
    'string ag_pos   = input.string("Top right", "", options = ["Top right", "Bottom right", "Top left", "Bottom left", "Middle right", "Middle left"], group = G_AG, inline = "agt")\n'
    'color  ag_mute  = input.color(color.new(#64748b, 15), "Muted mark", group = G_AG)\n'
    '// chart marks: each kind can be switched on / off (owner, 2026-12-04). The 4TF / 3TF tag is shown only by the\n'
    '// alignment alert marks below, not on the Bias Pointer marks (owner, 2026-12-04)\n'
    'bool   ag_sB    = input.bool(true, "Show the Bias Pointer alert on the marks", group = G_AG)\n'
    'bool   ag_sM    = input.bool(true, "Show muted (not aligned) marks", group = G_AG)\n'
    '// the alignment alert itself: an H4 break in line with Weekly + Daily (owner, 2026-12-04), separate from the Bias Pointer alerts\n'
    'bool   ag_al4   = input.bool(true, "Alignment alert 4TF (H4 break with Monthly, Weekly, Daily)", group = G_AG)\n'
    'bool   ag_al3   = input.bool(true, "Alignment alert 3TF (H4 break with Weekly, Daily; Monthly the other way)", group = G_AG)\n'
    'bool   ag_mk    = input.bool(true, "Mark the alignment alerts on the chart", group = G_AG)\n'
    'int    ag_mop   = input.int(90, "Alignment mark: box opacity %", minval = 0, maxval = 100, group = G_AG, inline = "agmk")\n'
    'int    ag_mto   = input.int(100, "text %", minval = 0, maxval = 100, group = G_AG, inline = "agmk")\n'
    'string ag_msz   = input.string("Small", "size", options = ["Tiny", "Small", "Normal"], group = G_AG, inline = "agmk")\n'
    'const string G_AGL = "7c · Alignment lines (M / W / D / H4 last break)"\n'
    'bool   agl_on   = input.bool(true, "Show each timeframe\'s last broken level", group = G_AGL,\n'
    '     tooltip = "Each line shows on its own timeframe and lower: Monthly from the Monthly chart down, Weekly from Weekly down, Daily from Daily down, H4 from H4 down.")\n'
    'color  agl_bu   = input.color(#22c55e, "Bullish", group = G_AGL, inline = "agc")\n'
    'color  agl_be   = input.color(#ef4444, "Bearish", group = G_AGL, inline = "agc")\n'
    'bool   agl_m    = input.bool(true, "Monthly", group = G_AGL, inline = "agm")\n'
    'int    agl_mw   = input.int(3, "width", minval = 1, maxval = 6, group = G_AGL, inline = "agm")\n'
    'string agl_ms   = input.string("Solid", "", options = ["Solid", "Dashed", "Dotted"], group = G_AGL, inline = "agm")\n'
    'bool   agl_w    = input.bool(true, "Weekly", group = G_AGL, inline = "agw")\n'
    'int    agl_ww   = input.int(2, "width", minval = 1, maxval = 6, group = G_AGL, inline = "agw")\n'
    'string agl_ws   = input.string("Solid", "", options = ["Solid", "Dashed", "Dotted"], group = G_AGL, inline = "agw")\n'
    'bool   agl_d    = input.bool(true, "Daily", group = G_AGL, inline = "agd")\n'
    'int    agl_dw   = input.int(2, "width", minval = 1, maxval = 6, group = G_AGL, inline = "agd")\n'
    'string agl_ds   = input.string("Solid", "", options = ["Solid", "Dashed", "Dotted"], group = G_AGL, inline = "agd")\n'
    'bool   agl_h    = input.bool(true, "H4", group = G_AGL, inline = "agh")\n'
    'int    agl_hw   = input.int(1, "width", minval = 1, maxval = 6, group = G_AGL, inline = "agh")\n'
    'string agl_hs   = input.string("Dashed", "", options = ["Solid", "Dashed", "Dotted"], group = G_AGL, inline = "agh")\n')

# the engine can read the chart's own timeframe without a one-candle delay
rep('f_structure(bool bd, bool bw) =>', 'f_structure(bool bd, bool bw, int sh = 1) =>')
ret_at = s.index('    [c_dir[1], c_hi[1], c_lo[1]')
end_at = s.index('b_t[1] + 0 * nz(t_keep)]', ret_at) + len('b_t[1] + 0 * nz(t_keep)]')
s = s[:ret_at] + s[ret_at:end_at].replace('[1]', '[sh]') + s[end_at:]

# the four timeframes' last breaks (body levels, body closes), right after the Bias Pointer's own call
anchor = '[x1o, x1h, x1l, x1c, x1t] = request.security(syminfo.tickerid, T1, f_cnd(), lookahead = barmerge.lookahead_on)\n'
rep(anchor, '''// ── Alignment (TEST): the last break on each timeframe = newest body close beyond the latest A / V shape (owner, 2026-12-04)
// A-shape = a bullish candle then a bearish one; its level = the higher body top of the two.
// V-shape = a bearish candle then a bullish one; its level = the lower body bottom of the two.
// A break = a candle BODY closing beyond the latest unbroken A (up) or V (down). The last one wins.
f_aglast() =>
    // Watched level = the NEWEST A (up) / V (down) that is still unbroken; when it breaks, the one before it (if still
    // unbroken) is watched next. A body close beyond the watched level = a break, and any older levels the same candle
    // closes beyond go with it ("broke the immediate high and an existing high" - owner, 2026-12-05).
    var aL = array.new_float()
    var aT = array.new_int()
    var vL = array.new_float()
    var vT = array.new_int()
    var string dir  = "none"
    var float  lvl  = na
    var int    lt   = na
    var int    cnt  = 0
    var int    bo   = na    // the breaking candle: its open time (shown) and close time (when the break was confirmed)
    var int    bc   = na
    if aL.size() > 0 and close > aL.last()
        dir := "bullish", lvl := aL.last(), lt := aT.last(), cnt := cnt + 1, bo := time, bc := time_close
        for i = aL.size() - 1 to 0
            if aL.get(i) < close
                aL.remove(i)
                aT.remove(i)
    if vL.size() > 0 and close < vL.last()
        dir := "bearish", lvl := vL.last(), lt := vT.last(), cnt := cnt + 1, bo := time, bc := time_close
        for i = vL.size() - 1 to 0
            if vL.get(i) > close
                vL.remove(i)
                vT.remove(i)
    if close[1] > open[1] and close < open
        aL.push(math.max(close[1], open))
        aT.push(close[1] >= open ? time[1] : time)
        if aL.size() > 200
            aL.shift()
            aT.shift()
    if close[1] < open[1] and close > open
        vL.push(math.min(close[1], open))
        vT.push(close[1] <= open ? time[1] : time)
        if vL.size() > 200
            vL.shift()
            vT.shift()
    // every timeframe, on every chart: the state after its last CLOSED candle (read without lookahead,
    // so a weekly candle that spans two months can't pull in the wrong month). A candle still forming
    // doesn't count until it closes.
    int k = barstate.isconfirmed ? 0 : 1
    [dir[k], lvl[k], lt[k], cnt[k], bo[k], bc[k]]
[gm_dir, gm_lvl, gm_bt, gm_cnt, gm_bo, gm_bc] = request.security(syminfo.tickerid, "1M", f_aglast(), lookahead = barmerge.lookahead_off)
[gw_dir, gw_lvl, gw_bt, gw_cnt, gw_bo, gw_bc] = request.security(syminfo.tickerid, "1W", f_aglast(), lookahead = barmerge.lookahead_off)
[gd_dir, gd_lvl, gd_bt, gd_cnt, gd_bo, gd_bc] = request.security(syminfo.tickerid, "1D", f_aglast(), lookahead = barmerge.lookahead_off)
[gh_dir, gh_lvl, gh_bt, gh_cnt, gh_bo, gh_bc] = request.security(syminfo.tickerid, "240", f_aglast(), lookahead = barmerge.lookahead_off)
// ── The alignment chain (owner, 2026-12-04). It starts on the Weekly; the Monthly only names it:
//   Weekly's last break the Monthly's way = 4TF, against it = 3TF (a Weekly break from before the Monthly turned counts).
//   Each step counts from the MOST RECENT break of the step above, ON or after the moment that candle closed
//   (a lower break confirmed at the same close as the higher one counts; only one from before does not - owner, 2026-12-04):
//   · the Daily's last break is the Weekly's way and happened INSIDE the Weekly breakout candle or after it (a Daily
//     break earlier in the same week counts: it moved with the Weekly break - owner, 2026-12-05);
//   · then every H4 break that way that closes on or after the Daily's last break alerts.
//   A new Weekly break = the Daily has to break again after it; a new Daily break = H4 has to break again after it.
string gc_dir = gw_dir == "bullish" or gw_dir == "bearish" ? gw_dir : "none"
bool   gc_w4  = gc_dir != "none" and gw_dir == gm_dir
bool   gc_w3  = gc_dir != "none" and gw_dir != gm_dir
bool   gc_d   = gc_dir != "none" and gd_dir == gc_dir and gd_bc > gw_bo
bool   gc_h   = gc_d and gh_dir == gc_dir and gh_bc >= gd_bc
string gc_tag = gc_w4 ? "4TF" : "3TF"
''' + anchor)

# the gate: every Bias Pointer alert passes through f_al
rep('''f_al(bool on, string ev, string txt, int dir, float lvl, bool with_, string ab) =>
    if on
        if al_live and al_ok
            alert(f_hdr("STORY") + '","event":"' + ev + '","direction":"' + (dir > 0 ? "bullish" : "bearish") + '",''',
    '''f_al(bool on, string ev, string txt, int dir, float lvl, bool with_, string ab) =>
    // Alignment (TEST): the chain must be complete (Weekly, then Daily, then H4, in order) in this alert's direction
    string ag_ed  = dir > 0 ? "bullish" : "bearish"
    bool   ag_in  = gc_h and gc_dir == ag_ed
    string ag_tag = ag_in ? gc_tag : "not aligned"
    bool   ag_send = ag_in or ag_na == "Send, marked not aligned"
    if on
        if al_live and al_ok and ag_send
            alert(f_hdr("STORY") + '","align":"' + ag_tag + '","event":"' + ev + '","direction":"' + (dir > 0 ? "bullish" : "bearish") + '",''')
rep('''            array.push(al_l, label.new(time, dir > 0 ? high : low, ab_on ? "! " + ab : "ALERT · " + txt, xloc = xloc.bar_time, style = dir > 0 ? label.style_label_down : label.style_label_up,
                 color = with_ ? al_cwc : al_cac, textcolor = al_tx, size = size.tiny))''',
    '''            bool ag_muted = not ag_in and not ag_send
            if ag_sB and (ag_sM or not ag_muted)
                string ag_tx = (ab_on ? "! " + ab : "ALERT · " + txt) + (ag_in ? "" : ag_send ? " · not aligned" : "")
                array.push(al_l, label.new(time, dir > 0 ? high : low, ag_tx, xloc = xloc.bar_time, style = dir > 0 ? label.style_label_down : label.style_label_up,
                     color = ag_muted ? ag_mute : with_ ? al_cwc : al_cac, textcolor = al_tx, size = size.tiny))''')

# the alignment table
s = s.rstrip('\n') + '''

// ── Alignment table (TEST) ───────────────────────────────────────────────────
f_agw(string d) =>
    d == "bullish" ? "Bullish" : d == "bearish" ? "Bearish" : "—"
f_agc(string d) =>
    d == "bullish" ? #22c55e : d == "bearish" ? #ef4444 : color.gray
// the date the breaking candle CLOSED (the break is confirmed then), so the order of the breaks can be checked (owner, 2026-12-04)
f_agdt(int t, bool hr) =>
    na(t) ? "" : " · " + str.format_time(t, hr ? "dd MMM HH:mm" : "dd MMM yy")
var table ag = table.new(f_tpos(ag_pos), 2, 6, bgcolor = color.new(#0f1420, 15), border_color = color.new(#334155, 0), border_width = 1)
if barstate.isfirst
    table.merge_cells(ag, 0, 0, 1, 0)
    table.merge_cells(ag, 0, 5, 1, 5)
if barstate.islast and ag_tb
    table.cell(ag, 0, 0, "Last break · confirmed (candle close)", text_color = color.gray, text_size = size.small)
    table.cell(ag, 0, 1, "Monthly", text_color = color.white, text_size = size.small, text_halign = text.align_left)
    table.cell(ag, 1, 1, f_agw(gm_dir) + f_agdt(gm_bc, false), text_color = f_agc(gm_dir), text_size = size.small)
    table.cell(ag, 0, 2, "Weekly", text_color = color.white, text_size = size.small, text_halign = text.align_left)
    table.cell(ag, 1, 2, f_agw(gw_dir) + f_agdt(gw_bc, false), text_color = f_agc(gw_dir), text_size = size.small)
    table.cell(ag, 0, 3, "Daily", text_color = color.white, text_size = size.small, text_halign = text.align_left)
    table.cell(ag, 1, 3, f_agw(gd_dir) + f_agdt(gd_bc, false), text_color = f_agc(gd_dir), text_size = size.small)
    table.cell(ag, 0, 4, "H4", text_color = color.white, text_size = size.small, text_halign = text.align_left)
    table.cell(ag, 1, 4, f_agw(gh_dir) + f_agdt(gh_bc, true), text_color = f_agc(gh_dir), text_size = size.small)
    string ag_ar = gc_dir == "bullish" ? "↑" : "↓"
    string agst = gc_h ? gc_tag + " aligned " + ag_ar : gc_d ? gc_tag + " · waiting for H4 " + ag_ar : gc_dir != "none" ? gc_tag + " · waiting for Daily " + ag_ar : "Not aligned"
    table.cell(ag, 0, 5, agst, text_color = gc_h ? f_agc(gc_dir) : gc_dir != "none" ? #eab308 : color.gray, text_size = size.small)

// ── Alignment lines (TEST): each timeframe's last broken level, on its own timeframe and lower ─────
var line  agl_l1 = na
var line  agl_l2 = na
var line  agl_l3 = na
var line  agl_l4 = na
var label agl_b1 = na
var label agl_b2 = na
var label agl_b3 = na
var label agl_b4 = na
f_agline(line ln, label lb, bool on, string name, string dir, float lvl, int bt, int wd, string sty, string tf) =>
    line.delete(ln)
    label.delete(lb)
    line nl = na
    label nb = na
    if agl_on and on and timeframe.in_seconds() <= timeframe.in_seconds(tf) and not na(lvl) and not na(bt) and (dir == "bullish" or dir == "bearish")
        color c = dir == "bullish" ? agl_bu : agl_be
        nl := line.new(bt, lvl, time, lvl, xloc = xloc.bar_time, extend = extend.right, color = c, width = wd, style = f_sty(sty))
        nb := label.new(bar_index + 3, lvl, (ab_on ? name + ".B" + (dir == "bullish" ? "↑" : "↓") : name + " " + (dir == "bullish" ? "↑ broke above" : "↓ broke below")),
             style = label.style_label_lower_left, color = color(na), textcolor = c, size = size.small)
    [nl, nb]
if barstate.islast
    [n1, m1] = f_agline(agl_l1, agl_b1, agl_m, "M", gm_dir, gm_lvl, gm_bt, agl_mw, agl_ms, "1M")
    agl_l1 := n1, agl_b1 := m1
    [n2, m2] = f_agline(agl_l2, agl_b2, agl_w, "W", gw_dir, gw_lvl, gw_bt, agl_ww, agl_ws, "1W")
    agl_l2 := n2, agl_b2 := m2
    [n3, m3] = f_agline(agl_l3, agl_b3, agl_d, "D", gd_dir, gd_lvl, gd_bt, agl_dw, agl_ds, "1D")
    agl_l3 := n3, agl_b3 := m3
    [n4, m4] = f_agline(agl_l4, agl_b4, agl_h, "H4", gh_dir, gh_lvl, gh_bt, agl_hw, agl_hs, "240")
    agl_l4 := n4, agl_b4 := m4

// ── Alignment alert (TEST): every H4 break that completes / follows the chain (Weekly, then Daily, then H4) ─────
var array<label> ga_l = array.new<label>()
bool gh_new = bar_index > 0 and not na(gh_cnt) and gh_cnt != nz(gh_cnt[1]) and (gh_dir == "bullish" or gh_dir == "bearish")
if gh_new and gc_h and ((gc_w4 and ag_al4) or (gc_w3 and ag_al3))
    string ga_ar  = gh_dir == "bullish" ? "↑" : "↓"
    string ga_tag = gc_tag
    string ga_msg = syminfo.ticker + " " + ga_tag + " " + (gh_dir == "bullish" ? "BUY" : "SELL") + "\\n" +
         "M" + (gm_dir == "bullish" ? "↑" : gm_dir == "bearish" ? "↓" : "–") + " W" + ga_ar + " D" + ga_ar + " H4" + ga_ar + "\\n" +
         "H4 broke " + (gh_dir == "bullish" ? "above " : "below ") + str.tostring(gh_lvl, format.mintick)
    alert(ga_msg, alert.freq_once_per_bar_close)
    if ag_mk and timeframe.in_seconds() <= timeframe.in_seconds("240")
        array.push(ga_l, label.new(bar_index, gh_dir == "bullish" ? low : high, ga_tag + " " + ga_ar + " aligned", style = gh_dir == "bullish" ? label.style_label_up : label.style_label_down,
             color = color.new(gh_dir == "bullish" ? agl_bu : agl_be, 100 - ag_mop), textcolor = color.new(color.white, 100 - ag_mto), size = f_sz(ag_msz), tooltip = ga_msg))
        while array.size(ga_l) > al_n
            label.delete(array.shift(ga_l))
'''
# short tags for the alignment lines also go in the key table (owner, 2026-12-05)
rep('var table ky = table.new(f_tpos(ky_pos), 2, 16,', 'var table ky = table.new(f_tpos(ky_pos), 2, 17,')
rep('    table.clear(ky, 0, 0, 1, 15)', '    table.clear(ky, 0, 0, 1, 16)')
rep('        f_key(15, N2 + ".P+C", N2 + " pullback and continuation closed by one candle: one alert")\n',
    '        f_key(15, N2 + ".P+C", N2 + " pullback and continuation closed by one candle: one alert")\n'
    '        f_key(16, "M / W / D / H4.B↑ ↓", "alignment lines: that timeframe\'s last break (↑ broke above, ↓ broke below)")\n')
open(OUT, 'w', encoding='utf-8').write(s)
print('wrote', OUT, s.count('\n'), 'lines')
