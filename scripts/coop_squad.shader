// HZM coop [squad commands 2026-11-16] the squad placement marker's ground ring (cgame cg_coopsquad.c CG_CoopSquadAddScene).
// Polys in the world, coloured per vertex (cream = open ground, green = cover, red = refused, grey = cancel).
// polygonOffset against the ground, cull none (the ring's winding is not oriented). Texture: docs/tools/gen_squad_icons.py.

coop_sq_marker
{
	cull none
	polygonOffset
	nopicmip
	nomipmaps
	{
		map textures/hud/coop_sq_white.tga
		blendFunc blend
		rgbGen vertex
		alphaGen vertex
	}
}
