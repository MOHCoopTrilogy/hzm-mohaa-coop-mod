// HZM coop [engraving 2026-11-09] the personal weapon engraving (client/cl_engrave.cpp carves the images,
// cgame/cg_engrave.c places them on the gun in hand). The images textures/hzm/engrave_dyn.tga (one line, 8:1) and
// engrave_dyn2.tga (two lines, 4:1) are NOT files: the client makes them and the renderer keeps them under those names.
// RGB is a 2x-modulate map (128 = leave the gun alone), so the scratch takes the gun's own lit colour; alpha is how much
// was scratched away, added as pale raw wood (wood) or bright bare metal through the bluing (metal), lit like the gun.
// The metal shader adds the bare metal twice: a scratch in bluing is the brightest thing on the gun.

textures/hzm/engrave_wood
{
	nopicmip
	cull none
	polygonOffset
	sort decal
	// [benchfix] a knife cut through the stain shows raw, pale wood: take the stain away where the blade went (alpha)
	// [benchsize] twice, the second a pixel and a half along: a knife cut in wood is wider than a scratch in bluing, and the
	// thin stroke vanished at hip distance on a light stock (Kar98k)
	{
		map textures/hzm/engrave_dyn.tga
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_ALPHA
		rgbGen identity
	}
	{
		map textures/hzm/engrave_dyn.tga
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_ALPHA
		rgbGen identity
		tcMod transform 1 0 0 1 0.0015 0.0047
	}
	// ... put the bare wood back, lit like the gun (pale on any stain, dark walnut included)
	{
		map textures/hzm/engrave_dyn.tga
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen lightingSpherical
	}
	{
		map textures/hzm/engrave_dyn.tga
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen lightingSpherical
		tcMod transform 1 0 0 1 0.0015 0.0047
	}
	// ... and the cut's own grain and torn edges (2x modulate: 128 leaves the gun alone)
	{
		map textures/hzm/engrave_dyn.tga
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		rgbGen identity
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
		alphaGen const 1.0
	}
	{
		map textures/hzm/engrave_dyn.tga
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen lightingSpherical
		alphaGen const 1.0
	}
}

textures/hzm/engrave_wood2
{
	nopicmip
	cull none
	polygonOffset
	sort decal
	// [benchfix] a knife cut through the stain shows raw, pale wood: take the stain away where the blade went (alpha)
	// [benchsize] twice, the second a pixel and a half along: a knife cut in wood is wider than a scratch in bluing, and the
	// thin stroke vanished at hip distance on a light stock (Kar98k)
	{
		map textures/hzm/engrave_dyn2.tga
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_ALPHA
		rgbGen identity
	}
	{
		map textures/hzm/engrave_dyn2.tga
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_ALPHA
		rgbGen identity
		tcMod transform 1 0 0 1 0.0029 0.0047
	}
	// ... put the bare wood back, lit like the gun (pale on any stain, dark walnut included)
	{
		map textures/hzm/engrave_dyn2.tga
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen lightingSpherical
	}
	{
		map textures/hzm/engrave_dyn2.tga
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen lightingSpherical
		tcMod transform 1 0 0 1 0.0029 0.0047
	}
	// ... and the cut's own grain and torn edges (2x modulate: 128 leaves the gun alone)
	{
		map textures/hzm/engrave_dyn2.tga
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		rgbGen identity
	}
}

textures/hzm/engrave_metal2
{
	nopicmip
	cull none
	polygonOffset
	sort decal
	{
		map textures/hzm/engrave_dyn2.tga
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		rgbGen identity
	}
	{
		map textures/hzm/engrave_dyn2.tga
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen lightingSpherical
		alphaGen const 1.0
	}
	{
		map textures/hzm/engrave_dyn2.tga
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen lightingSpherical
		alphaGen const 1.0
	}
}

// QA only (cg_engraveCheck 1): the quad in flat magenta, depth-tested, so the harness can count how much of it the
// hands leave in view
textures/hzm/engrave_check
{
	nopicmip
	cull none
	polygonOffset
	{
		map $whiteimage
		rgbGen entity
	}
}

// short words (<= 10 letters): two lines on a 2:1 quad, image engrave_dyn3.tga (512 x 256)
textures/hzm/engrave_wood3
{
	nopicmip
	cull none
	polygonOffset
	sort decal
	// [benchfix] a knife cut through the stain shows raw, pale wood: take the stain away where the blade went (alpha)
	// [benchsize] twice, the second a pixel and a half along: a knife cut in wood is wider than a scratch in bluing, and the
	// thin stroke vanished at hip distance on a light stock (Kar98k)
	{
		map textures/hzm/engrave_dyn3.tga
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_ALPHA
		rgbGen identity
	}
	{
		map textures/hzm/engrave_dyn3.tga
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_ALPHA
		rgbGen identity
		tcMod transform 1 0 0 1 0.0029 0.0023
	}
	// ... put the bare wood back, lit like the gun (pale on any stain, dark walnut included)
	{
		map textures/hzm/engrave_dyn3.tga
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen lightingSpherical
	}
	{
		map textures/hzm/engrave_dyn3.tga
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen lightingSpherical
		tcMod transform 1 0 0 1 0.0029 0.0023
	}
	// ... and the cut's own grain and torn edges (2x modulate: 128 leaves the gun alone)
	{
		map textures/hzm/engrave_dyn3.tga
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		rgbGen identity
	}
}

textures/hzm/engrave_metal3
{
	nopicmip
	cull none
	polygonOffset
	sort decal
	{
		map textures/hzm/engrave_dyn3.tga
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		rgbGen identity
	}
	{
		map textures/hzm/engrave_dyn3.tga
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen lightingSpherical
		alphaGen const 1.0
	}
	{
		map textures/hzm/engrave_dyn3.tga
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen lightingSpherical
		alphaGen const 1.0
	}
}
