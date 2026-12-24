// HZM coop [bug-14028] mod copy of the xw weapon pack's file: the drum Thompson's pictures (s93_Thompson, clip50) are
// nearly black, so brighter copies in the tone of the normal Thompson are used (docs/tools/weapon_hd/thompson50_tone.py). The rest is unchanged.
s93_garand
{
	qer_editorimage textures/models/weapons/m1garand/s93_garand.tga
	{
		map textures/effects/s93_gloss1.tga
		rgbGen lightingSpherical
		tcgen environmentmodel
	}
	{
		map textures/models/weapons/m1garand/s93_garand.tga
		rgbGen lightingSpherical
		blendfunc gl_one_minus_src_alpha gl_src_alpha 
	}
}
m1d
{
	qer_editorimage textures/models/weapons/m1garand/M1D.tga
	{
		map textures/models/weapons/m1garand/M1D.tga
		rgbGen lightingSpherical
	}
}
m1d2
{
	qer_editorimage textures/models/weapons/m1garand/M1D2.tga
	{
		map textures/models/weapons/m1garand/M1D2.tga
		rgbGen lightingSpherical
	}
}
s93_Thompson
{
	
	{
		map textures/hzm/t50/s93_thompson.jpg
		rgbGen lightingSpherical
	}
}
clip50
{
	qer_editorimage textures/models/weapons/Thompson/clip50.tga
	{
		map textures/hzm/t50/clip50.jpg
		rgbGen lightingSpherical
	}
}
S93_springfield2
{
      qer_editorimage textures/models/weapons/springfield/S93_springfield2.tga
	cull none
	{
		map textures/effects/s93_gloss2.tga
		rgbGen lightingSpherical
		tcgen environmentmodel
	}
	{
		map textures/models/weapons/springfield/S93_springfield2.tga
		rgbGen lightingSpherical
		blendfunc gl_one_minus_src_alpha gl_src_alpha 
	}

}
S93_springfield3
{
      qer_editorimage textures/models/weapons/springfield/S93_springfield3.tga
	cull none
	{
		map textures/effects/s93_gloss2.tga
		rgbGen lightingSpherical
		tcgen environmentmodel
	}
	{
		map textures/models/weapons/springfield/S93_springfield3.tga
		rgbGen lightingSpherical
		blendfunc gl_one_minus_src_alpha gl_src_alpha 
	}

}
S93_springfield4
{
      qer_editorimage textures/models/weapons/springfield/S93_springfield4.tga
	cull none
      {
		map textures/effects/s93_gloss2.tga
		rgbGen lightingSpherical
		tcgen environmentmodel
	}
	{
		map textures/models/weapons/springfield/S93_springfield4.tga
		rgbGen lightingSpherical
		blendfunc gl_one_minus_src_alpha gl_src_alpha 
	}
}
spring_sights
{
      qer_editorimage textures/models/weapons/springfield/spring_sights.tga
	cull none
	{
		map textures/effects/s93_gloss2.tga
		rgbGen lightingSpherical
		tcgen environmentmodel
	}
	{
		map textures/models/weapons/springfield/spring_sights.tga
		rgbGen lightingSpherical
		blendfunc gl_one_minus_src_alpha gl_src_alpha 
	}
}
S93_shotgun
{
      qer_editorimage textures/models/weapons/shotgun/s93_shotgun.tga
	cull none
      {
            map textures/models/weapons/shotgun/s93_shotgun.tga
            rgbGen lightingSpherical
      }
}
S93_colt
{
	qer_editorimage textures/models/weapons/colt/S93_colt.tga
	{
		map textures/effects/s93_gloss2.tga
		rgbGen lightingSpherical
		tcgen environmentmodel
	}
	{
		map textures/models/weapons/colt/S93_colt.tga
		rgbGen lightingSpherical
		blendfunc gl_one_minus_src_alpha gl_src_alpha 
	}
}
colt45s2
{
	qer_editorimage textures/models/weapons/Colt/colt45s2.tga
	{
		map textures/models/weapons/Colt/colt45s2.tga
		rgbGen lightingSpherical
	}
}

colt45s1
{
	qer_editorimage textures/models/weapons/Colt/colt45s1.tga
	cull none
	{
		map textures/models/weapons/Colt/colt45s1.tga
		rgbGen lightingSpherical
	}
}
S93_bar
{
      qer_editorimage textures/models/weapons/bar/S93_bar.tga
	cull none
      {
            map textures/models/weapons/bar/S93_bar.tga
            rgbGen lightingSpherical
      }
}
S93_bar-bipod
{
      qer_editorimage textures/models/weapons/bar/S93_bar-bipod.tga
	cull none
      {
            map textures/models/weapons/bar/S93_bar-bipod.tga
            rgbGen lightingSpherical
      }
}
mohpa_usgrenade
{
      qer_editorimage textures/models/weapons/grenades/usgrenade.jpg
	cull none
      {
            map textures/models/weapons/grenades/usgrenade.jpg
            rgbGen lightingSpherical
      }
}
greaser
{
	qer_editorimage	textures/models/weapons/greasegun/greaser.jpg
	{
		map textures/models/weapons/greasegun/greaser.jpg
		rgbGen lightingSpherical
	}
}