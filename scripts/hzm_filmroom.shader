// HZM coop - the Film Room: the attic projector "switched on" while it is highlighted (ui/main.urc frBeam / frLamp,
// placed on the lens by scenelabel). Additive light with a projector's slight flicker.
textures/mohmenu/filmroom/fr_beam_on
{
	nomipmaps
	nopicmip
	cull none
	{
		map textures/mohmenu/filmroom/fr_beam.jpg
		blendFunc add
		rgbGen wave noise 0.86 0.12 0 11
	}
}
textures/mohmenu/filmroom/fr_lamp_on
{
	nomipmaps
	nopicmip
	cull none
	{
		map textures/mohmenu/filmroom/fr_lamp.jpg
		blendFunc add
		rgbGen wave noise 0.9 0.1 0.3 13
	}
}
