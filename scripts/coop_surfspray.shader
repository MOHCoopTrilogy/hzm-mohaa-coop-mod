// HZM coop [omahawater, 2026-12-22] spray at the lip of a breaking wave (cgame cg_view.c CG_HzmSurfSpray, only while the
// Omaha swell is drawn: sv_omahaSwell / r_hzmWaterSwell). Own generated images (tools/gen_spray.py): white, shape in alpha.

coop_surfspray1
{
	cull none
	nopicmip
	surfaceparm nolightmap
	surfaceparm noimpact
	surfaceparm nomarks
	{
		clampmap textures/coop_water/coop_surfspray1.tga
		blendFunc blend
		rgbGen vertex
		alphaGen vertex
	}
}

coop_surfspray2
{
	cull none
	nopicmip
	surfaceparm nolightmap
	surfaceparm noimpact
	surfaceparm nomarks
	{
		clampmap textures/coop_water/coop_surfspray2.tga
		blendFunc blend
		rgbGen vertex
		alphaGen vertex
	}
}

coop_surfspray3
{
	cull none
	nopicmip
	surfaceparm nolightmap
	surfaceparm noimpact
	surfaceparm nomarks
	{
		clampmap textures/coop_water/coop_surfspray3.tga
		blendFunc blend
		rgbGen vertex
		alphaGen vertex
	}
}
