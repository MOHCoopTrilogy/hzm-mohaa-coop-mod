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

// HZM coop [squadghost 2026-11-30] the squad order preview's ghost soldier (models/coop/sqghost*.tik, every surface).
// A see-through silhouette that reads on a dark map AND on snow, never like a real man: three stages, none lit.
//   1. the edge darkened (blendFunc GL_ZERO GL_ONE_MINUS_SRC_COLOR; the colour is 1 - (n.v)^2, so only the
//      silhouette's rim): a dark outline that keeps it legible on a bright background.
//   2. a flat translucent tint (blend, alpha 0.20) over the whole body.
//   3. the rim added back in a dimmer tint (*_rim.tga, blendFunc add): the glow on a dark background.
// alphaGen oneMinusDot writes its factor into RGB in both renderers (tr_shade_calc.c RB_CalcAlphaFromOneMinusDot,
// gl2 bug-2508 port), which is why the tint comes from the texture. No depth write: it never hides what is behind it.
coop_sqghost_move
{
	nopicmip
	nomipmaps
	{
		map textures/hud/coop_sq_white.tga
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_COLOR
		alphaGen oneMinusDot 0.0 0.55
	}
	{
		map textures/coop/sqghost_move.tga
		blendFunc blend
		rgbGen identity
		alphaGen const 0.20
	}
	{
		map textures/coop/sqghost_move_rim.tga
		blendFunc add
		alphaGen oneMinusDot 0.0 0.9
	}
}

coop_sqghost_atk
{
	nopicmip
	nomipmaps
	{
		map textures/hud/coop_sq_white.tga
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_COLOR
		alphaGen oneMinusDot 0.0 0.55
	}
	{
		map textures/coop/sqghost_atk.tga
		blendFunc blend
		rgbGen identity
		alphaGen const 0.20
	}
	{
		map textures/coop/sqghost_atk_rim.tga
		blendFunc add
		alphaGen oneMinusDot 0.0 0.9
	}
}
