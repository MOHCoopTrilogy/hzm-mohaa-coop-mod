// HZM coop (Frontline pilot coop_fl_1_1): fade-capable copies of the stock paratrooper shaders for the jeep crew
// (models/human/coop_fl_fade_airborne.tik). Same stock textures; the only change is the entity alpha, so the
// script's "alpha" command fades the man out. At alpha 1 they draw as the stock shaders do.
coop_fl_fade_air_top
{
	{
		map textures/models/human/usmaps/airborne/air_coat.tga
		blendFunc blend
		depthWrite
		rgbGen lightingSpherical
		alphaGen entity
	}
}
coop_fl_fade_air_pants
{
	{
		map textures/models/human/usmaps/airborne/air_pants.tga
		blendFunc blend
		depthWrite
		rgbGen lightingSpherical
		alphaGen entity
	}
}
coop_fl_fade_air_top_cull
{
	cull none
	{
		map textures/models/human/usmaps/airborne/air_coat.tga
		blendFunc blend
		depthWrite
		rgbGen lightingSpherical
		alphaGen entity
	}
}
coop_fl_fade_us_north
{
	{
		map textures/models/human/faces/us_north.tga
		blendFunc blend
		depthWrite
		rgbGen lightingSpherical
		alphaGen entity
	}
}
coop_fl_fade_hands
{
	{
		map textures/models/human/handsnew.tga
		blendFunc blend
		depthWrite
		rgbGen lightingSpherical
		alphaGen entity
	}
}
coop_fl_fade_air_gear
{
	{
		map textures/models/human/usmaps/airborne/air_gear.tga
		blendFunc blend
		depthWrite
		rgbGen lightingSpherical
		alphaGen entity
	}
}
coop_fl_fade_blank_web
{
	cull none
	{
		map textures/models/human/usmaps/ranger/blank_web.tga
		blendFunc blend
		depthWrite
		rgbGen lightingSpherical
		alphaGen entity
	}
}
