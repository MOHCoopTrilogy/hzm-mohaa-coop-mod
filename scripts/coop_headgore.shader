// HZM coop goreface: the wound core of a destroyed face (renderercommon/hzm_limb_core.inl, hzm_headgore_mesh.inl): broken
// skull, brain, palate, teeth, the hanging lower jaw. The texture and the mesh are generated (own work) by docs/proposals/gorehead_2026-12-22/tools.
// Same two light stages as coop_limbcap: lit like the skin around it, and a faint wet sheen scaled by that light.
coop_headgore
{
	{
		map textures/coop_gore/coop_headgore.tga
		rgbGen lightingSpherical
	}
	{
		map textures/coop_gore/coop_limbwet.tga
		tcGen environment
		blendFunc GL_ONE GL_ONE
		rgbGen lightingSpherical
	}
}
