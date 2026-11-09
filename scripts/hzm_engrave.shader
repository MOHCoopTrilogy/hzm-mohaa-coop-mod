// HZM coop [engraving 2026-11-09] the personal weapon engraving (client/cl_engrave.cpp carves the image,
// cgame/cg_engrave.c places it on the gun in hand). The image textures/hzm/engrave_dyn.tga is NOT a file: the client
// makes it and the renderer keeps it under that name. RGB is a 2x-modulate map (128 = leave the gun alone), so the
// scratch takes the gun's own lit colour; alpha is how much was scratched away, added as pale raw wood (wood) or bright
// bare metal through the bluing (metal), lit like the gun.
textures/hzm/engrave_wood
{
	nopicmip
	cull none
	polygonOffset
	sort decal
	{
		map textures/hzm/engrave_dyn.tga
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		rgbGen identity
	}
	{
		map textures/hzm/engrave_dyn.tga
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen lightingSpherical
		alphaGen const 0.32
	}
}

textures/hzm/engrave_metal
{
	nopicmip
	cull none
	polygonOffset
	sort decal
	{
		map textures/hzm/engrave_dyn.tga
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		rgbGen identity
	}
	{
		map textures/hzm/engrave_dyn.tga
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen lightingSpherical
		alphaGen const 0.9
	}
}
