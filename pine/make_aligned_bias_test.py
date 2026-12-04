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
    '// passed only when Weekly, Daily and H4 last breaks agree (4TF when Monthly does too). Live script unchanged.\n'
    '// MummyTKT\'s Bias Pointer v14: the MTF Storyline with alerts · 2026-11-04')
rep('indicator("MummyTKT Bias Pointer",', 'indicator("MummyTKT Bias Pointer — Aligned TEST",')
# the alignment table replaces the Bias Pointer's status table (owner, 2026-12-04): status table off by default
rep('bool   tb_on    = input.bool(true, "Status table"', 'bool   tb_on    = input.bool(false, "Status table"')

# settings for the alignment
rep('string wh_secret = input.string("", "Webhook secret", group = G_AL)\n',
    'string wh_secret = input.string("", "Webhook secret", group = G_AL)\n'
    'const string G_AG = "7b · Alignment (TEST)"\n'
    'string ag_na    = input.string("Stay silent", "When not aligned", options = ["Stay silent", "Send, marked not aligned"], group = G_AG,\n'
    '     tooltip = "Aligned = the last break on Weekly, Daily and H4 all agree with the alert (4TF when Monthly does too). Stay silent: only a grey mark on the chart.")\n'
    'bool   ag_tb    = input.bool(true, "Alignment table", group = G_AG, inline = "agt")\n'
    'string ag_pos   = input.string("Top right", "", options = ["Top right", "Bottom right", "Top left", "Bottom left", "Middle right", "Middle left"], group = G_AG, inline = "agt")\n'
    'color  ag_mute  = input.color(color.new(#64748b, 15), "Muted mark", group = G_AG)\n')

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
f_aglast(int sh) =>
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
    // sh = 1 on a higher timeframe: its last COMPLETED candle (no repaint)
    [dir[sh], lvl[sh], lt[sh], cnt[sh]]
f_agsh(string tf) =>
    tf == timeframe.period ? 0 : 1
[gm_dir, gm_lvl, gm_bt, gm_cnt] = request.security(syminfo.tickerid, "1M", f_aglast(f_agsh("1M")), lookahead = barmerge.lookahead_on)
[gw_dir, gw_lvl, gw_bt, gw_cnt] = request.security(syminfo.tickerid, "1W", f_aglast(f_agsh("1W")), lookahead = barmerge.lookahead_on)
[gd_dir, gd_lvl, gd_bt, gd_cnt] = request.security(syminfo.tickerid, "1D", f_aglast(f_agsh("1D")), lookahead = barmerge.lookahead_on)
[gh_dir, gh_lvl, gh_bt, gh_cnt] = request.security(syminfo.tickerid, "240", f_aglast(f_agsh("240")), lookahead = barmerge.lookahead_on)
''' + anchor)

# the gate: every Bias Pointer alert passes through f_al
rep('''f_al(bool on, string ev, string txt, int dir, float lvl, bool with_, string ab) =>
    if on
        if al_live and al_ok
            alert(f_hdr("STORY") + '","event":"' + ev + '","direction":"' + (dir > 0 ? "bullish" : "bearish") + '",''',
    '''f_al(bool on, string ev, string txt, int dir, float lvl, bool with_, string ab) =>
    // Alignment (TEST): Weekly + Daily + H4 last breaks must agree with this alert's direction
    string ag_ed  = dir > 0 ? "bullish" : "bearish"
    bool   ag_in  = gw_dir == ag_ed and gd_dir == ag_ed and gh_dir == ag_ed
    string ag_tag = ag_in ? (gm_dir == ag_ed ? "4TF" : "3TF") : "not aligned"
    bool   ag_send = ag_in or ag_na == "Send, marked not aligned"
    if on
        if al_live and al_ok and ag_send
            alert(f_hdr("STORY") + '","align":"' + ag_tag + '","event":"' + ev + '","direction":"' + (dir > 0 ? "bullish" : "bearish") + '",''')
rep('''            array.push(al_l, label.new(time, dir > 0 ? high : low, ab_on ? "! " + ab : "ALERT · " + txt, xloc = xloc.bar_time, style = dir > 0 ? label.style_label_down : label.style_label_up,
                 color = with_ ? al_cwc : al_cac, textcolor = al_tx, size = size.tiny))''',
    '''            string ag_lb = ag_in ? ag_tag + " " + (dir > 0 ? "↑" : "↓") + " · " : ag_send ? "not aligned · " : "muted · "
            array.push(al_l, label.new(time, dir > 0 ? high : low, ag_lb + (ab_on ? "! " + ab : "ALERT · " + txt), xloc = xloc.bar_time, style = dir > 0 ? label.style_label_down : label.style_label_up,
                 color = not ag_in and not ag_send ? ag_mute : with_ ? al_cwc : al_cac, textcolor = al_tx, size = size.tiny))''')

# the alignment table
s = s.rstrip('\n') + '''

// ── Alignment table (TEST) ───────────────────────────────────────────────────
f_agw(string d) =>
    d == "bullish" ? "Bullish" : d == "bearish" ? "Bearish" : "—"
f_agc(string d) =>
    d == "bullish" ? #22c55e : d == "bearish" ? #ef4444 : color.gray
var table ag = table.new(f_tpos(ag_pos), 2, 6, bgcolor = color.new(#0f1420, 15), border_color = color.new(#334155, 0), border_width = 1)
if barstate.isfirst
    table.merge_cells(ag, 0, 0, 1, 0)
    table.merge_cells(ag, 0, 5, 1, 5)
if barstate.islast and ag_tb
    table.cell(ag, 0, 0, "Last break", text_color = color.gray, text_size = size.small)
    table.cell(ag, 0, 1, "Monthly", text_color = color.white, text_size = size.small, text_halign = text.align_left)
    table.cell(ag, 1, 1, f_agw(gm_dir), text_color = f_agc(gm_dir), text_size = size.small)
    table.cell(ag, 0, 2, "Weekly", text_color = color.white, text_size = size.small, text_halign = text.align_left)
    table.cell(ag, 1, 2, f_agw(gw_dir), text_color = f_agc(gw_dir), text_size = size.small)
    table.cell(ag, 0, 3, "Daily", text_color = color.white, text_size = size.small, text_halign = text.align_left)
    table.cell(ag, 1, 3, f_agw(gd_dir), text_color = f_agc(gd_dir), text_size = size.small)
    table.cell(ag, 0, 4, "H4", text_color = color.white, text_size = size.small, text_halign = text.align_left)
    table.cell(ag, 1, 4, f_agw(gh_dir), text_color = f_agc(gh_dir), text_size = size.small)
    bool ag4 = gm_dir == gw_dir and gw_dir == gd_dir and gd_dir == gh_dir and gh_dir != "none"
    bool ag3 = not ag4 and gw_dir == gd_dir and gd_dir == gh_dir and gh_dir != "none"
    bool agw = not ag4 and not ag3 and gw_dir == gd_dir and gd_dir != "none"
    string agst = ag4 ? "4TF aligned " + (gh_dir == "bullish" ? "↑" : "↓") : ag3 ? "3TF aligned " + (gh_dir == "bullish" ? "↑" : "↓") : agw ? "Waiting for H4 " + (gd_dir == "bullish" ? "↑" : "↓") : "Not aligned"
    table.cell(ag, 0, 5, agst, text_color = ag4 or ag3 ? f_agc(gh_dir) : agw ? #eab308 : color.gray, text_size = size.small)
'''
open(OUT, 'w', encoding='utf-8').write(s)
print('wrote', OUT, s.count('\n'), 'lines')
