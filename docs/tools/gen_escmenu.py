#!/usr/bin/env python3
"""
gen_escmenu.py - the IN-GAME ESC BOARD: writes ui/dm_main.urc and ui/hzm_escconfirm.urc. Edit THIS file, re-run.

WHY ONE FILE NAMED dm_main
    ESC in a game pushes the menu "dm_main" (engine UI_MenuEscape). The mod ships ui/dm_main.urc at the SAME path as the
    retail copy (maintt/pak1.pk3), so the filesystem returns only ours: there is ONE dm_main container, never a stock
    board under a mod board (the 2026-07 overlap: a second, differently named board, bug-720/767/777). Every mode's rows
    live in this one menu, each gated by enabledcvar on the mode, so exactly one stack is ever enabled (draw and hit-test
    follow the gate: uiwidget.cpp isEnabled / FindResponder).

MODES (all client-side cvars)
    SP    cg_gametype==0                        (engine >= escmenu pushes this board in a mission; older engines keep
                                                 the stock SP route, the main menu)
    COOP  cg_gametype>0 coop_isCoopSession      (coop player.scr re-pushes coop_isCoopSession every 2 s; cgame zeroes
                                                 it on every map load)
    MP    cg_gametype>0 !coop_isCoopSession
    host = sv_running (a listen server: leaving ends the game for everyone), else joined.

ENGINE CONTRACT (cl_ui.cpp, escmenu)
    - a widget named hzm_esc_resume marks this board as the mod's (SP routing and the SP pause key off it);
    - ui_hzmEscTitle = the map's display name (ui/hzm_mapnames.txt), set each time the board opens;
    - the vote row keeps the retail widget names callvotebutton / votebutton / alreadyvoted / cantvote: the engine
      enables and disables them by name every frame (UI_MultiplayerMainMenuWidgetsUpdate).
    - MP rows keep the retail commands verbatim (team, weapon, mpoptions, spectator, vote): the MP armory / deploy path
      is not changed here.

USAGE   python docs/tools/gen_escmenu.py [--check]      (--check: build in memory, compare, exit 1 if the files differ)
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT_BOARD = os.path.join(MOD, "ui", "dm_main.urc")
OUT_CONFIRM = os.path.join(MOD, "ui", "hzm_escconfirm.urc")

# ---- palette: the Armory's (ui/coop_loadout.urc, gen_armory_urc.py) ----
CREAM = "0.94 0.91 0.84 1.00"
ROWTXT = "0.90 0.87 0.80 1.00"
GREY = "0.61 0.58 0.53 1.00"
DIMTXT = "0.50 0.48 0.45 1.00"
AMBER = "1.00 0.66 0.20 1.00"
LEAVETXT = "0.90 0.62 0.52 1.00"
PANEL = "0.07 0.07 0.07 1.00"
EDGE = "0.24 0.22 0.20 1.00"
CLEAR = "0.00 0.00 0.00 0.00"
HOVER = "textures/mohmenu/hzm_theme/mpui_glow"   # the Armory's hover wash (zzzzzzzzzzzzzz_hzm_menus3d.pk3)

SP = "cg_gametype==0"
COOP = "cg_gametype>0 coop_isCoopSession"
MP = "cg_gametype>0 !coop_isCoopSession"
HOST, JOINED = "sv_running", "!sv_running"
MODES = (("sp", SP), ("coop", COOP), ("mp", MP))

# commands
C_RESUME = "popmenu 0"
C_SCORES = "popmenu 0; togglescores"   # [escmenu] cgame latch; ESC / USE / again close it
C_OBJ = "popmenu 0; exec ui/coop_objectives/obj_add.cfg"         # the coop objectives panel (the 'o' key's show half)
C_COOP_ARMORY = "exec ui/loadout/open.cfg"                       # the Armory, as the Join Game scene opens it
C_OPTIONS = "pushmenu hzm_radios"                                 # the radio shelf (flat; BACK returns here)
C_CONTROLS = "pushmenu hzm_radio_controls"
C_LOADSAVE = "pushmenu_sp loadsave"
C_SR_COOP = "coop_srsync ; pushmenu coop_sr"
# (no MP Service Record row: check_mp_isolation clause 7a keeps MP menus / cvars (coop_mp_record, coop_mpSrP*) out of
#  coop files, and this board is a coop file. The MP record is one click away on the MP ARMORY screen.)
C_REPORT = 'popmenu 0; seta coop_reportResult \\"\\"; pushmenu coop_report; coop_reportopen'
C_MAIN = "popmenu 0;wait 250;pushmenu main"                        # retail dm_main MAIN MENU, verbatim
C_LEAVE_ASK = "set ui_hzmEscAsk 1; pushmenu hzm_escconfirm"
C_QUIT_ASK = "set ui_hzmEscAsk 2; pushmenu hzm_escconfirm"
# retail dm_main (maintt/pak1.pk3) MP commands, verbatim
C_TEAM = "popmenu 0;wait 250;pushmenu_teamselect"
C_WEAPON = "popmenu 0;wait 50;pickweapon"
C_MPOPT = "popmenu 0;wait 250;ui_getplayermodel;pushmenu mpoptions"
C_SPECT = "popmenu 0;wait 250;spectator"
C_CALLVOTE = "popmenu 0;wait 250;pushcallvote"
C_VOTE = "popmenu 0;wait 250;pushvote"

# rows per mode: (key, title, command, colour) - None = a group separator; "VOTE" = the retail vote row
ROWS = {
    "sp": [("resume", "RESUME", C_RESUME, CREAM), None,
           ("loadsave", "LOAD / SAVE", C_LOADSAVE, ROWTXT), None,
           ("options", "OPTIONS", C_OPTIONS, ROWTXT), ("controls", "CONTROLS", C_CONTROLS, ROWTXT), None,
           ("report", "REPORT A BUG", C_REPORT, ROWTXT), ("main", "MAIN MENU", C_MAIN, ROWTXT), None,
           ("leave", "LEAVE MISSION", C_LEAVE_ASK, LEAVETXT), ("quit", "QUIT GAME", C_QUIT_ASK, LEAVETXT)],
    "coop": [("resume", "RESUME", C_RESUME, CREAM), ("scores", "SCOREBOARD", C_SCORES, ROWTXT), None,
             ("objectives", "OBJECTIVES", C_OBJ, ROWTXT), ("armory", "ARMORY", C_COOP_ARMORY, ROWTXT), None,
             ("options", "OPTIONS", C_OPTIONS, ROWTXT), ("controls", "CONTROLS", C_CONTROLS, ROWTXT), None,
             ("record", "SERVICE RECORD", C_SR_COOP, ROWTXT), ("report", "REPORT A BUG", C_REPORT, ROWTXT),
             ("main", "MAIN MENU", C_MAIN, ROWTXT), None,
             ("leave", "DISCONNECT", C_LEAVE_ASK, LEAVETXT), ("quit", "QUIT GAME", C_QUIT_ASK, LEAVETXT)],
    "mp": [("resume", "RESUME", C_RESUME, CREAM), ("scores", "SCOREBOARD", C_SCORES, ROWTXT), None,
           ("team", "CHANGE TEAM", C_TEAM, ROWTXT), ("weapon", "SELECT WEAPON", C_WEAPON, ROWTXT),
           ("armory", "ARMORY", C_MPOPT, ROWTXT), ("spectate", "SPECTATE", C_SPECT, ROWTXT), "VOTE", None,
           ("options", "OPTIONS", C_OPTIONS, ROWTXT), ("controls", "CONTROLS", C_CONTROLS, ROWTXT), None,
           ("report", "REPORT A BUG", C_REPORT, ROWTXT),
           ("main", "MAIN MENU", C_MAIN, ROWTXT), None,
           ("leave", "DISCONNECT", C_LEAVE_ASK, LEAVETXT), ("quit", "QUIT GAME", C_QUIT_ASK, LEAVETXT)],
}
MODELINE = {  # (gate suffix, text)
    "sp": [("", "CAMPAIGN  //  PAUSED")],
    "coop": [(HOST, "CO-OP  //  HOSTING"), (JOINED, "CO-OP  //  JOINED")],
    "mp": [(HOST, "MULTIPLAYER  //  HOSTING"), (JOINED, "MULTIPLAYER  //  ONLINE")],
}

# geometry (virtual 640x480; stretched to the screen like every menu, text drawn undistorted - uifont.cpp)
PW = 196                     # the card (narrow: its longest row, SERVICE RECORD, is ~120 units)
PX = (640 - PW) // 2
TW = 420                     # the title / mode line above the card (the longest mission title is 234 units)
TX = (640 - TW) // 2
PADH, PADV = 7, 8            # card padding around the row bars
TXT_IN = 8                   # row text inset on its bar
ROW_H, ROW_P = 18, 20        # row bar height / pitch (2-unit gap between bars)
ROW_GAP = ROW_P - ROW_H
SEP = 8                      # extra gap between groups
HEAD = 48                    # title + mode line + amber rule, above the card
ROWBAR = "0.13 0.125 0.115 1.00"   # the Armory's row plate (coop_loadout.urc tiles: 0.15 0.14 0.13)
HINTS = {"resume": "ESC"}    # right-aligned key hints (only keys that cannot be rebound)


def esc(s):
    return s.replace('"', '\\"') if '\\"' not in s else s


def widget(kind, name, rect, fg, bg, extra=(), gate=None, title=None, font=None, align=None):
    L = ["resource", kind, "{", 'name "%s"' % name]
    if title is not None:
        L.append('title "%s"' % title)
    L += ["rect %d %d %d %d" % rect, "fgcolor " + fg, "bgcolor " + bg, 'borderstyle "NONE"']
    if font:
        L.append('font "%s"' % font)
    if align:
        L.append("textalign " + align)
    L += list(extra)
    if gate:
        L.append('enabledcvar "%s"' % gate)
    L.append("}")
    return "\n".join(L)


def stack_height(rows):
    h = 0
    for r in rows:
        h += SEP if r is None else ROW_P
    return h


def board():
    out = ["// GENERATED by docs/tools/gen_escmenu.py - do not hand-edit. The in-game ESC board for single player, co-op and",
           "// multiplayer (one menu, rows gated per mode). Overrides the retail ui/dm_main.urc at the same path.",
           'menu "dm_main" 640 480 NONE 0',
           "align centerx centery",
           "fgcolor 1.00 1.00 1.00 1.00",
           "bgcolor 0.00 0.00 0.00 0.00",
           "borderstyle NONE",
           "bgfill 0 0 0 0.55",          # the whole screen dimmed behind the board, any aspect (uiwidget.cpp bgfill)
           "virtualres 1",
           ""]
    # the engine's marker (cl_ui.cpp UI_HzmEscBoard): never drawn, never clicked
    out.append(widget("Label", "hzm_esc_resume", (0, 0, 0, 0), CLEAR, CLEAR, gate="hzm_esc_never_1"))
    for mode, gate in MODES:
        rows = ROWS[mode]
        # [coordinator review 2026-11-10] the title + mode line sit ABOVE a narrow card, centred over the dim (the
        # longest mission title is 234 units, wider than a card needs to be); the whole block is centred vertically
        # in menu space, which the stretch keeps centred at 4:3, 16:9 and 21:9
        ph = 2 * PADV + stack_height(rows) - ROW_GAP
        block = HEAD + ph
        top = (480 - block) // 2
        py = top + HEAD
        g = gate
        out.append("\n// ---------------- %s ----------------" % mode.upper())
        out.append(widget("Label", "hzm_esc_%s_title" % mode, (TX, top, TW, 20), CREAM, CLEAR,
                          extra=['linkcvar "ui_hzmEscTitle"', "dontlocalize"], gate=g, font="facfont-20", align="center"))
        for j, (sfx, text) in enumerate(MODELINE[mode]):
            out.append(widget("Label", "hzm_esc_%s_mode%d" % (mode, j), (TX, top + 21, TW, 12), GREY, CLEAR,
                              extra=["dontlocalize"], gate=(g + " " + sfx).strip(), title=text, font="verdana-12",
                              align="center"))
        out.append(widget("Label", "hzm_esc_%s_ul" % mode, (320 - 22, top + 37, 44, 2), CREAM, "1.00 0.66 0.20 1.00",
                          gate=g))
        out.append(widget("Label", "hzm_esc_%s_panel" % mode, (PX, py, PW, ph), CREAM, PANEL, gate=g))
        for i, r in enumerate([(PX, py, PW, 1), (PX, py + ph - 1, PW, 1), (PX, py, 1, ph), (PX + PW - 1, py, 1, ph)]):
            out.append(widget("Label", "hzm_esc_%s_edge%d" % (mode, i), r, CREAM, EDGE, gate=g))
        y = py + PADV
        for r in rows:
            if r is None:
                y += SEP
                continue
            bar = (PX + PADH, y, PW - 2 * PADH, ROW_H)
            text = (PX + PADH + TXT_IN, y, PW - 2 * PADH - 2 * TXT_IN, ROW_H)
            # the Armory's row plate: a faint bar per row so each line reads as a control
            out.append(widget("Label", "hzm_esc_%s_bar%d" % (mode, y), bar, CREAM, ROWBAR, gate=g))
            if r == "VOTE":
                out.append(vote_row(text, g, bar))
                y += ROW_P
                continue
            key, title, cmd, col = r
            snd = "sound/menu/back.wav" if key == "resume" else "sound/menu/apply.wav"
            # text (a Label) inset on the bar; a right-aligned key hint where one is fixed; then the title-less Button
            # over the whole bar (drawn last = the row's responder, its hover wash covers the bar)
            out.append(widget("Label", "hzm_esc_%s_%s_txt" % (mode, key), text, col, CLEAR, gate=g, title=title,
                              font="facfont-20", align="left", extra=["dontlocalize"]))
            if key in HINTS:
                out.append(widget("Label", "hzm_esc_%s_%s_hint" % (mode, key), text, GREY, CLEAR, gate=g,
                                  title=HINTS[key], font="verdana-12", align="right", extra=["dontlocalize"]))
            out.append(widget("Button", "hzm_esc_%s_%s" % (mode, key), bar, col, CLEAR, gate=g, title="",
                              extra=['hovershader "%s"' % HOVER, 'clicksound "%s"' % snd, 'stuffcommand "%s"' % cmd]))
            y += ROW_P
    out.append("\nend.\n")
    return "\n".join(out)


def vote_row(rect, g, bar=None):
    """the retail vote row: four widgets on one rect, names the engine drives (UI_MultiplayerMainMenuWidgetsUpdate).
    The two buttons carry their own titles (the engine swaps them), so they sit on the text rect, not the bar."""
    common = ['hovershader "%s"' % HOVER, "dontlocalize"]
    w = [widget("Button", "callvotebutton", rect, ROWTXT, CLEAR, gate=g, title="CALL A VOTE", font="facfont-20",
                align="left", extra=common + ['clicksound "sound/menu/apply.wav"', 'stuffcommand "%s"' % C_CALLVOTE]),
         widget("Button", "votebutton", rect, AMBER, CLEAR, gate=g, title="VOTE NOW", font="facfont-20", align="left",
                extra=common + ['clicksound "sound/menu/apply.wav"', 'stuffcommand "%s"' % C_VOTE, "disable"]),
         widget("Label", "alreadyvoted", rect, DIMTXT, CLEAR, gate=g, title="VOTE CAST", font="facfont-20", align="left",
                extra=["dontlocalize", "disable"]),
         widget("Label", "cantvote", rect, DIMTXT, CLEAR, gate=g, title="VOTING IS OFF", font="facfont-20", align="left",
                extra=["dontlocalize", "disable"])]
    return "\n".join(w)


# ---------------- the confirmation card ----------------
CW, CH = 300, 118
CX, CY = (640 - CW) // 2, (480 - CH) // 2
ASK_LEAVE, ASK_QUIT = "ui_hzmEscAsk==1", "ui_hzmEscAsk==2"
NET = "cg_gametype>0"
# (gate, title, line1, line2)
CARDS = [
    (ASK_LEAVE + " " + SP, "LEAVE THE MISSION?", "You will return to the main menu.", "Progress since your last save is lost."),
    (ASK_LEAVE + " " + NET + " " + HOST, "LEAVE THE GAME?", "You are the host: leaving ends", "the game for everyone."),
    (ASK_LEAVE + " " + NET + " " + JOINED, "LEAVE THE GAME?", "You will return to the main menu.", "Your rank and records are kept."),
    (ASK_QUIT + " " + SP, "QUIT THE GAME?", "Close the game and go to the desktop.", "Progress since your last save is lost."),
    (ASK_QUIT + " " + NET + " " + HOST, "QUIT THE GAME?", "You are the host: quitting ends", "the game for everyone."),
    (ASK_QUIT + " " + NET + " " + JOINED, "QUIT THE GAME?", "Close the game and go to the desktop.", "Your rank and records are kept."),
]


def confirm():
    out = ["// GENERATED by docs/tools/gen_escmenu.py - do not hand-edit. The ESC board's LEAVE / QUIT confirmation",
           "// (ui_hzmEscAsk 1 = leave, 2 = quit). STAY or ESC returns to the board.",
           'menu "hzm_escconfirm" 640 480 NONE 0',
           "align centerx centery",
           "fgcolor 1.00 1.00 1.00 1.00",
           "bgcolor 0.00 0.00 0.00 0.00",
           "borderstyle NONE",
           "bgfill 0 0 0 0.70",
           "virtualres 1",
           ""]
    out.append(widget("Label", "ec_panel", (CX, CY, CW, CH), CREAM, PANEL))
    for i, r in enumerate([(CX, CY, CW, 1), (CX, CY + CH - 1, CW, 1), (CX, CY, 1, CH), (CX + CW - 1, CY, 1, CH)]):
        out.append(widget("Label", "ec_edge%d" % i, r, CREAM, EDGE))
    out.append(widget("Label", "ec_ul", (CX + 16, CY + 34, 44, 2), CREAM, "1.00 0.66 0.20 1.00"))
    out.append(widget("Label", "ec_rule", (CX + 16, CY + 36, CW - 32, 1), CREAM, EDGE))
    for i, (g, title, l1, l2) in enumerate(CARDS):
        out.append(widget("Label", "ec_title%d" % i, (CX + 16, CY + 12, CW - 32, 18), CREAM, CLEAR, gate=g, title=title,
                          font="facfont-20", align="left", extra=["dontlocalize"]))
        out.append(widget("Label", "ec_l1_%d" % i, (CX + 16, CY + 44, CW - 32, 16), ROWTXT, CLEAR, gate=g, title=l1,
                          font="verdana-14", align="left", extra=["dontlocalize"]))
        out.append(widget("Label", "ec_l2_%d" % i, (CX + 16, CY + 61, CW - 32, 16), GREY, CLEAR, gate=g, title=l2,
                          font="verdana-14", align="left", extra=["dontlocalize"]))
    bw, bh, by = 120, 22, CY + CH - 34
    go = (CX + 16, by, bw, bh)
    stay = (CX + CW - 16 - bw, by, bw, bh)
    btn = ["hovershader \"%s\"" % HOVER, "dontlocalize"]
    # LEAVE: off the card and the board ONE FRAME APART (a second popmenu in the same frame is dropped - the menu
    # manager locks during a pop, bug-461 - and the board then stayed up over the black disconnected screen), then
    # the clean disconnect, then the main menu (nothing pushes it after a disconnect; the retail board pushed it too).
    # LEAVE: off the board and the card, then the clean disconnect (the engine writes this player's saves on the way
    # out: G_ClientDisconnect / G_ShutdownGame -> G_CoopSave_Flush*, '^~^~^ COOPSAVE flush ... why=disconnect|shutdown')
    out.append(widget("Button", "ec_leave", go, LEAVETXT, "0.15 0.14 0.13 1.00", gate=ASK_LEAVE, title="LEAVE",
                      font="facfont-20", align="center",
                      extra=btn + ['clicksound "sound/menu/apply.wav"', 'stuffcommand "popmenu 0; wait 1; popmenu 0; wait 1; disconnect; wait 5; pushmenu main"']))
    out.append(widget("Button", "ec_quit", go, LEAVETXT, "0.15 0.14 0.13 1.00", gate=ASK_QUIT, title="QUIT",
                      font="facfont-20", align="center",
                      extra=btn + ['clicksound "sound/menu/apply.wav"', 'stuffcommand "quit"']))
    out.append(widget("Button", "ec_stay", stay, CREAM, "0.15 0.14 0.13 1.00", title="STAY", font="facfont-20",
                      align="center", extra=btn + ['clicksound "sound/menu/back.wav"', 'stuffcommand "popmenu 0"']))
    out.append("\nend.\n")
    return "\n".join(out)


def check_text(txt, path):
    bad = [c for c in txt if ord(c) > 126 or (ord(c) < 32 and c not in "\n\t")]
    if bad:
        sys.exit("%s: non-ASCII / control characters %r" % (path, bad[:5]))
    depth = 0
    for ln in txt.splitlines():
        depth += ln.count("{") - ln.count("}")
        if depth < 0 or depth > 1:
            sys.exit("%s: brace depth %d at %r" % (path, depth, ln))
    if depth:
        sys.exit("%s: unbalanced braces" % path)


FONTS = r"G:/GOG/Medal of Honor - Allied Assault War Chest/main/Pak0.pk3"


def check_fit(txt, path):
    """every static title fits its widget, measured with the retail font metrics (glyph widths are virtual units)"""
    import zipfile
    try:
        z = zipfile.ZipFile(FONTS)
    except OSError:
        print("fit check skipped (no %s)" % FONTS)
        return
    fonts = {}
    for n in z.namelist():
        m = re.match(r"fonts/([a-z0-9-]+)\.ritualfont$", n.lower())
        if m:
            d = z.read(n).decode("latin-1")
            ind = [int(x) for x in re.search(r"indirections\s*\{([^}]*)\}", d).group(1).split()]
            locs = [float(t[2]) for t in re.findall(r"\{\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*\}",
                                                    d.split("locations", 1)[1])]
            fonts[m.group(1)] = (ind, locs)
    for blk in txt.split("resource")[1:]:
        t = re.search(r'title "([^"]*)"', blk)
        f = re.search(r'font "([^"]*)"', blk)
        r = re.search(r"rect (-?\d+) (-?\d+) (\d+) (\d+)", blk)
        if not (t and f and r):
            continue
        ind, locs = fonts[f.group(1).lower()]
        w = sum(locs[ind[ord(c)]] for c in t.group(1) if 0 <= ind[ord(c)] < len(locs))
        if w > int(r.group(3)) - 4:
            sys.exit("%s: %r is %d wide in %s, the widget %s" % (path, t.group(1), w, f.group(1), r.group(3)))


def main():
    files = {OUT_BOARD: board(), OUT_CONFIRM: confirm()}
    stale = []
    for p, txt in files.items():
        check_text(txt, p)
        check_fit(txt, p)
        data = txt.replace("\n", "\r\n").encode("ascii")
        cur = open(p, "rb").read() if os.path.exists(p) else b""
        if cur != data:
            stale.append(p)
            if "--check" not in sys.argv:
                open(p, "wb").write(data)
    if "--check" in sys.argv:
        print("stale: %s" % stale if stale else "up to date")
        sys.exit(1 if stale else 0)
    print("wrote %d file(s): %s" % (len(stale), ", ".join(os.path.relpath(p, MOD) for p in stale) or "none changed"))


if __name__ == "__main__":
    main()
