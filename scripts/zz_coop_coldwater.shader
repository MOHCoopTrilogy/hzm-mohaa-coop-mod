// HZM coop - COLD HARBOUR WATER, the shader-script half (docs/proposals/kickoff_2026-10-18/ice_1025/DESIGN.md part B).
//
// gl2: the r_hzmWater pass (renderergl2/tr_hzm_water.c, preset COLD on m2l2a/b/c + co_lobby7) covers these stages with
//      a body colour + swell + reflections + ice floes, so on those maps the stages below only show through the 3 %
//      the pass leaves, and when r_hzmWater is 0.
// gl1: no pass - THIS is the fallback look: a dark green-grey-black body with a slow two-layer drift, the BSP lightmap,
//      and no milky sheet. Same keywords, surfaceparms and stage order as the retail definitions in
//      scripts/misc_outside.shader, so collision, sounds, water contents and the HZM allowlist (matched by NAME) are unchanged.
//
// SCOPE NOTE: these two NAMES are shared by other maps (canal_sludge: e2l2 e3l3 t1l2 m3l2 mohdm4 mp_holland_dm mp_stadt_dm
// obj_team4; subpen_water4: m3l2). A shader script cannot be per-map, so on gl1 (and with r_hzmWater 0) those canals take the
// same dark cold-green body. On gl2 their preset arrives with the per-environment presets (DESIGN part C).

textures/misc_outside/subpen_water4
{
	qer_editorimage textures/misc_outside/ocean2.tga
	qer_keyword natural
	qer_keyword liquid
	qer_keyword ocean
	surfaceparm trans
	surfaceparm water
	{
		map textures/hzm/coldwater.tga
		tcMod scroll 0.006 0.004
		tcMod turb 0 0.012 0 0.05
	nextbundle
		map $lightmap
	}
}

textures/misc_outside/canal_sludge
{
	qer_editorimage textures/misc_outside/canal_sludge.tga
	qer_keyword natural
	qer_keyword liquid
	qer_keyword ocean
	qer_trans .4
	surfaceparm trans
	surfaceparm water
	surfaceparm nolightmap
	cull none
	deformvertexes wave 2 sin 0 1 0 .2
	{
		map textures/hzm/coldwater_add.tga
		depthwrite
		blendfunc add
		tcMod scroll 0.012 0.009
	nextbundle
		map textures/hzm/coldwater_add.tga
		tcMod scale 0.62 0.62
		tcMod rotate 2.5
		tcMod scroll -0.008 0.01
	}
	{
		map $lightmap
		rgbGen identity
		blendFunc GL_DST_COLOR GL_ZERO
		depthfunc equal
	}
}

// ICE (part A): frozenriver, used ONLY by m6l2a, m6l2b, mp_verschneit_dm, mohdm5. gl2 draws the ICE preset of the water
// pass over this; gl1 shows this: the cracked-ice colour at two scales/rotations (kills the 1-tile-per-256-u smear), the
// retail lightmap multiply last.
textures/central_europe_winter/frozenriver
{
	qer_keyword snow
	qer_keyword terrain
	surfaceparm snow
	{
		map textures/hzm/ice_gl1.tga
		depthWrite
		rgbGen identity
		tcMod scale 0.5 0.5
	}
	{
		map textures/hzm/ice_gl1.tga
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		depthFunc equal
		tcMod transform 0.41 0.29 -0.29 0.41 0.37 0.11
	}
	{
		map $lightmap
		rgbGen identity
		blendFunc GL_DST_COLOR GL_ZERO
		depthFunc equal
	}
}
