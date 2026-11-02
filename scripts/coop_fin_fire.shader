// HZM coop - the Norway ending's hole fires (user 2026-11-02: "can you source other flames?" - the stock cfx_flame read as small
// white-cored tongues from the one-shot camera, 4000-5000 u away). Same in-house flame flipbook (textures/coop_fx/fx/flame*, already
// shipped in zzzzzzzzzzzzz_coop_fx.pk3), but VERTEX-TINTED and alpha-weighted additive: the emitter's colour gives an orange-red body
// and overlapping tongues build up orange instead of clipping to white. _b runs the loop from mid-cycle at another rate, so tongues
// side by side never pulse in step.
cfx_fin_flame
{
	cull none
	spriteGen parallel_upright
	{
		animMap 24 textures/coop_fx/fx/flame001.jpg textures/coop_fx/fx/flame002.jpg textures/coop_fx/fx/flame003.jpg textures/coop_fx/fx/flame004.jpg textures/coop_fx/fx/flame005.jpg textures/coop_fx/fx/flame006.jpg textures/coop_fx/fx/flame007.jpg textures/coop_fx/fx/flame008.jpg textures/coop_fx/fx/flame009.jpg textures/coop_fx/fx/flame010.jpg textures/coop_fx/fx/flame011.jpg textures/coop_fx/fx/flame012.jpg textures/coop_fx/fx/flame013.jpg textures/coop_fx/fx/flame014.jpg textures/coop_fx/fx/flame015.jpg textures/coop_fx/fx/flame016.jpg textures/coop_fx/fx/flame017.jpg textures/coop_fx/fx/flame018.jpg textures/coop_fx/fx/flame019.jpg textures/coop_fx/fx/flame020.jpg textures/coop_fx/fx/flame021.jpg textures/coop_fx/fx/flame022.jpg textures/coop_fx/fx/flame023.jpg textures/coop_fx/fx/flame024.jpg textures/coop_fx/fx/flame025.jpg textures/coop_fx/fx/flame026.jpg
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen vertex
		alphaGen vertex
	}
}

cfx_fin_flame_b
{
	cull none
	spriteGen parallel_upright
	{
		animMap 19 textures/coop_fx/fx/flame014.jpg textures/coop_fx/fx/flame015.jpg textures/coop_fx/fx/flame016.jpg textures/coop_fx/fx/flame017.jpg textures/coop_fx/fx/flame018.jpg textures/coop_fx/fx/flame019.jpg textures/coop_fx/fx/flame020.jpg textures/coop_fx/fx/flame021.jpg textures/coop_fx/fx/flame022.jpg textures/coop_fx/fx/flame023.jpg textures/coop_fx/fx/flame024.jpg textures/coop_fx/fx/flame025.jpg textures/coop_fx/fx/flame026.jpg textures/coop_fx/fx/flame001.jpg textures/coop_fx/fx/flame002.jpg textures/coop_fx/fx/flame003.jpg textures/coop_fx/fx/flame004.jpg textures/coop_fx/fx/flame005.jpg textures/coop_fx/fx/flame006.jpg textures/coop_fx/fx/flame007.jpg textures/coop_fx/fx/flame008.jpg textures/coop_fx/fx/flame009.jpg textures/coop_fx/fx/flame010.jpg textures/coop_fx/fx/flame011.jpg textures/coop_fx/fx/flame012.jpg textures/coop_fx/fx/flame013.jpg
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen vertex
		alphaGen vertex
	}
}
