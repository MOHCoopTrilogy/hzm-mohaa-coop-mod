# material -> (texture, (r,g,b) tint, sort or None, flags)   shared by the preview and the shader writer
W='textures/mohcommon/strctrset_1base'; BD='textures/algiers/jh_woodwall_1'; FL='textures/algiers/whsflrset1_1a'; ST='textures/mohtest/stonewl1'; JO='textures/mohtest/joist'; AR='textures/mohtest/argent2d2'; SH='textures/mohtest/shngl1'
M={
's2_back':(FL,(.20,.15,.12),3.10,''),'s2_side':(W,(.16,.12,.10),3.11,''),'s2_gab':(FL,(.10,.08,.08),3.12,''),'s2_roof':(BD,(.13,.10,.08),3.13,''),
's1_back':(W,(.30,.20,.13),3.20,''),'s1_side':(W,(.22,.15,.10),3.21,''),'s1_gab':(FL,(.12,.09,.08),3.22,''),'s1_ceil':(BD,(.17,.12,.09),3.23,''),'s1_edge':(JO,(.5,.4,.32),3.24,''),'s1_joist':(JO,(.34,.26,.2),3.25,''),
's0_back':(ST,(.30,.20,.13),3.30,''),'s0_side':(ST,(.22,.15,.10),3.31,''),'s0_gab':(ST,(.12,.09,.08),3.32,''),'s0_ceil':(BD,(.17,.12,.09),3.33,''),'s0_edge':(JO,(.5,.4,.32),3.34,''),'s0_joist':(JO,(.34,.26,.2),3.35,''),
's_beams':(JO,(.22,.17,.14),3.50,''),'rim_stone':(ST,(.30,.28,.27),3.60,''),'rim_wall':(W,(.30,.25,.22),3.61,''),'rim_roof':(BD,(.30,.26,.24),3.62,''),
'o_beam':(JO,(.62,.55,.52),None,''),'r_stone':(ST,(.30,.29,.32),None,''),'r_wall':(W,(.28,.26,.27),None,''),'r_shingle':(SH,(.46,.46,.52),None,''),'r_board':(BD,(.22,.2,.2),None,''),
'r_mound':('textures/models/items/rubblebase',(.36,.34,.35),None,'solid'),'soot':('textures/coop_fx/fx/scorch',(1,1,1),None,'blend'),
}
BK='textures/coop_fx/housecrash/'
for k,b in (('s2',3.10),('s1',3.20),('s0',3.30)):
    for j,w in enumerate(('back','side','gab','ceil')): M[k+'_'+w]=(BK+k+'_'+w,(1,1,1),b+.01*j,'bake')
WD='textures/algiers/jh_woodwall_1'
M['s2_slope']=(SH,(.20,.20,.23),3.04,'')
M['s2_chim']=(ST,(.20,.20,.22),3.045,'')
M['s2_rear']=(WD,(.055,.048,.046),3.05,'')
M['s2_raft']=(WD,(.075,.06,.054),3.14,'conv')
for k,b in (('s1',3.2),('s0',3.3)):
    M[k+'_slab']=(WD,(.05,.042,.038),b-.01,''); M[k+'_edge']=(WD,(.17,.135,.115),b+.04,''); M[k+'_joist']=(WD,(.13,.10,.085),b+.05,'conv')
M['s1_furn']=(WD,(.17,.11,.08),3.26,'conv'); M['s1_cloth']=('textures/general_structure/plaster_wall1',(.26,.25,.25),3.265,'conv')
M['o_furn']=(WD,(.21,.14,.10),None,'solid'); M['o_cloth']=('textures/general_structure/plaster_wall1',(.32,.31,.32),None,'solid')
M['s_beams']=(WD,(.06,.05,.045),3.50,'conv'); M['o_beam']=(WD,(.22,.175,.15),None,'solid')
M['rim_stone']=(ST,(.20,.185,.18),3.60,''); M['rim_wall']=('textures/mohtest/plasterwal1brk',(.165,.15,.145),3.61,''); M['rim_roof']=(SH,(.17,.15,.15),3.62,'')
M['o_brk']=(WD,(.16,.125,.10),None,''); M['o_brkst']=('textures/algiers/jh_brick3',(.22,.20,.20),None,'')
M['r_mound']=('textures/it_3-2cassino/it_e_3-2rubble06-512',(.25,.245,.255),None,'solid')
M['r_wall']=('textures/mohtest/plasterwal1brk',(.27,.26,.265),None,'')
M['r_stone']=(ST,(.225,.22,.24),None,''); M['r_shingle']=(SH,(.35,.35,.40),None,'')
M['crack']=('textures/decals/cracked1',(.02,.02,.02),None,'blend'); M['dust']=('textures/coop_fx/fx/scorch',(.175,.165,.155),None,'blend'); M['soot']=('textures/coop_fx/fx/scorch',(.02,.017,.015),None,'blend')
M['s_sky']=('$whiteimage',(.02,.02,.03),3.05,'')
M['mask']=('$whiteimage',(0,0,0),3.9,'mask')
M['wreck']=('textures/models/vehicles/c47_destroyed/c47_destroyed',(1,1,1),None,'ent')
M['hull']=('textures/models/vehicles/c47_damage_tail/C47',(1,1,1),None,'ent')
M['prop']=('textures/models/vehicles/c47/c47prop',(1,1,1),None,'prop')
M['cw_stone']=('textures/mohtest/argent2d2',(.30,.30,.42),None,'')
M['cw_win']=('textures/mohcommon/strctrset_1d',(.22,.22,.30),None,'')
M['cw_wall']=(W,(.22,.22,.30),None,'')
M['cw_roof']=(SH,(.47,.47,.54),None,'')
M['furrow']=('textures/ddaydark/rubbledark',(.17,.175,.20),None,'')
