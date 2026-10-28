
## 15. coop_finCine - jump straight to the ending (2026-10-27)
Console, BEFORE the map loads (it is read once in `finale_m2l3.scr::fin_main` and resets itself to 0):
```
set coop_finCine 1
set ui_dmmap m2l3
ui_startdmmap 2
```
(or pick the m2l3 tile in the coop menu and Apply after the first line). The finale skips the objectives, prep and defence, shows the train, marks the charges as planted, runs the whole ending cutscene and then the normal hand-off to briefing3. Test-only variants: `coop_finNoEnd 1` stays on the map after the cutscene.
Other test cvars of the redesign: `coop_finPrep <s>`, `coop_finAllies 0/1`, `coop_finWx 0`, `coop_finFixed <ms>` (steady frame capture), `coop_finDump 1`, `coop_ammobox_heavy`, `coop_wxFogMin`.
