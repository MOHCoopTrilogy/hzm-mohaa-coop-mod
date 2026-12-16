// HZM coop dismember C0 (docs/proposals/dismember_2026-12-15): the stump CAP the renderer draws on a cut limb
// (renderergl2/tr_hzm_limb.cpp). Radial UVs: the bone ring sits at the cap's centre, pale fat/skin at the rim.
// Opaque, lit like the body it sits on; cull none because a cap is a single sheet.
coop_limbcap
{
	cull none
	{
		map textures/coop_gore/coop_limbcap.tga
		rgbGen lightingSpherical
	}
}
