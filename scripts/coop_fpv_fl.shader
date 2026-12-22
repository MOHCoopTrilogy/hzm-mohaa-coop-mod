// HZM coop [flgerguns 2026-12-22, user: option B "b is fine"] first-person skins of the Frontline gun
// variants: the stock gun's own shader with the mod's HD texture re-toned to the converted variant's
// colours (docs/tools/frontline: fpv_tone targets are numbers, no disc pixels). Drawn only in the
// player's own first-person view (cgame fpmodel rows); third person and the dropped gun keep the disc model.

coop_fpv_fl_kar98
{
	{
		map textures/coop_fpv/fl/coop_fpv_fl_kar98.tga
		rgbGen lightingSpherical
	}
}

coop_fpv_fl_enfield
{
	{
		map textures/coop_fpv/fl/coop_fpv_fl_enfield.tga
		rgbGen lightingSpherical
	}
}

coop_fpv_fl_sten_smg
{
	{
		map textures/coop_fpv/fl/coop_fpv_fl_sten_smg.tga
		rgbGen lightingSpherical
		alphaFunc ge128
		depthWrite
	}
}

coop_fpv_fl_mg42
{
	cull none
	{
		map textures/coop_fpv/fl/coop_fpv_fl_mg42.tga
		rgbGen lightingSpherical
		alphaFunc ge128
		depthWrite
	}
}

coop_fpv_fl_enfieldcull
{
	cull none
	{
		map textures/coop_fpv/fl/coop_fpv_fl_enfield.tga
		rgbGen lightingSpherical
		alphaFunc ge128
		depthWrite
	}
}
