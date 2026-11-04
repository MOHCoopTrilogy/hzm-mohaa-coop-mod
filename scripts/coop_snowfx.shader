// HZM coop [v1.10.63] the powder for the snow impacts (models/fx/bh_snow_hard.tik, bh_snow_lite.tik, grenexp_snow.tik).
// Stock snowPlume_02 (tasprites.shader) has rgbGen vertex and NO alphaGen vertex: a tiki "alpha" / "fade" only darkens the
// colour while the texture keeps it opaque, so every fading plume turned into a black smudge (snowfx163b). Same texture,
// with the vertex alpha honoured, so the powder fades out white.
coop_snowPlume
{
	cull none
	spriteGen parallel_oriented
	{
		clampmap textures/fx/strafe/snowTrail_02.tga
		blendfunc blend
		rgbGen vertex
		alphaGen vertex
	}
}
