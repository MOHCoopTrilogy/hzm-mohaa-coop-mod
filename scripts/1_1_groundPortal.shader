// HZM coop [user 2026-12-14, the open cabin door draws as a flat white/grey cutout] t1l1: stock mainta/pak1 file, whole-file
// override (a shader NAME override loses, TRAPS). The four $clouds brushes that slide past the door until the green light use
// textures/weather/cloud64.tga, near-white (rgb ~235) at ~18% alpha, drawn unlit (no rgbGen = identity) and nofog; seen
// through the door the stacked faces of four brushes add up to an almost opaque white sheet in a night sky. rgbGen const
// gives them a moonlit grey-blue and alphaGen const 0.4 thins the stack, so the dark night shows through the sliding
// wisps (MOHAA syntax: rgbGen const r g b, no parentheses). Scroll and everything else stay stock.
textures/weather/cloud64_close
{
	qer_editorimage textures/weather/cloud64_index.tga
	{
		map textures/weather/cloud64.tga
		rgbGen const 0.22 0.24 0.30
		alphaGen const 0.4
		nofog
		blendfunc blend
		tcmod scroll .5 0
	}
}

textures/weather/cloud64_close2
{
	qer_editorimage textures/weather/cloud64_index.tga
	{
		map textures/weather/cloud64.tga
		rgbGen const 0.22 0.24 0.30
		alphaGen const 0.4
		nofog
		blendfunc blend
		tcmod scroll .7 0
	}
}

textures/weather/cloud64_far
{
	qer_editorimage textures/weather/cloud64_index.tga
	{
		map textures/weather/cloud64.tga
		rgbGen const 0.22 0.24 0.30
		alphaGen const 0.4
		nofog
		blendfunc blend
		tcmod scroll .3 0
	}
}

textures/weather/cloud64_far2
{
	qer_editorimage textures/weather/cloud64_index.tga
	{
		map textures/weather/cloud64.tga
		rgbGen const 0.22 0.24 0.30
		alphaGen const 0.4
		nofog
		blendfunc blend
		tcmod scroll .37 0
	}
}

miniaa
{
	cull none
	qer_editorimage textures/fx/miniaa.tga
	{
		map textures/fx/miniaa.tga
		nofog
		blendfunc blend
		tcmod scroll 0 .12
	}
	
	{
			map textures/fx/miniaa.tga
			nofog
			blendfunc add
			tcmod scroll 0 .12
	}
}

GroundPortal/t1l1_a
{
	qer_editorimage textures/groundportal/t1l1_a.tga
	fullbright
	surfaceparm rock
	{
		map textures/groundportal/t1l1_a.tga
		nofog
		surfaceparm nolightmap
	}
}

GroundPortal/t1l1_b
{
	qer_editorimage textures/groundportal/t1l1_b.tga
	fullbright
	surfaceparm rock
	{
		map textures/groundportal/t1l1_b.tga
		nofog
		surfaceparm nolightmap
	}
}

GroundPortal/t1l1_c
{
	qer_editorimage textures/groundportal/t1l1_c.tga
	fullbright
	surfaceparm rock
	{
		map textures/groundportal/t1l1_c.tga
		nofog
		surfaceparm nolightmap
	}
}

GroundPortal/t1l1_d
{
	qer_editorimage textures/groundportal/t1l1_d.tga
	fullbright
	surfaceparm rock
	{
		map textures/groundportal/t1l1_d.tga
		nofog
		surfaceparm nolightmap
	}
}

GroundPortal/t1l1_e
{
	qer_editorimage textures/groundportal/t1l1_e.tga
	fullbright
	surfaceparm rock
	{
		map textures/groundportal/t1l1_e.tga
		nofog
		surfaceparm nolightmap
	}
}

GroundPortal/t1l1_f
{
	qer_editorimage textures/groundportal/t1l1_f.tga
	fullbright
	surfaceparm rock
	{
		map textures/groundportal/t1l1_f.tga
		nofog
		surfaceparm nolightmap
	}
}

GroundPortal/t1l1_g
{
	qer_editorimage textures/groundportal/t1l1_g.tga
	fullbright
	surfaceparm rock
	{
		map textures/groundportal/t1l1_g.tga
		nofog
		surfaceparm nolightmap
	}
}

GroundPortal/t1l1_h
{
	qer_editorimage textures/groundportal/t1l1_h.tga
	fullbright
	surfaceparm rock
	{
		map textures/groundportal/t1l1_h.tga
		nofog
		surfaceparm nolightmap
	}
}

GroundPortal/t1l1_i
{
	qer_editorimage textures/groundportal/t1l1_i.tga
	fullbright
	surfaceparm rock
	{
		map textures/groundportal/t1l1_i.tga
		nofog
		surfaceparm nolightmap
	}
}

GroundPortal/t1l1_center_a
{
	qer_editorimage textures/groundportal/t1l1_center_a.tga
	fullbright
	surfaceparm rock
	{
		map textures/groundportal/t1l1_center_a.tga
		nofog
		surfaceparm nolightmap
	}
}

GroundPortal/t1l1_center_b
{
	qer_editorimage textures/groundportal/t1l1_center_b.tga
	fullbright
	surfaceparm rock
	{
		map textures/groundportal/t1l1_center_b.tga
		nofog
		surfaceparm nolightmap
	}
}

GroundPortal/t1l1_center_c
{
	qer_editorimage textures/groundportal/t1l1_center_c.tga
	fullbright
	surfaceparm rock
	{
		map textures/groundportal/t1l1_center_c.tga
		nofog
		surfaceparm nolightmap
	}
}

GroundPortal/t1l1_center_d
{
	qer_editorimage textures/groundportal/t1l1_center_d.tga
	fullbright
	surfaceparm rock
	{
		map textures/groundportal/t1l1_center_d.tga
		nofog
		surfaceparm nolightmap
	}
}

GroundPortal/t1l1_center_e
{
	qer_editorimage textures/groundportal/t1l1_center_e.tga
	fullbright
	surfaceparm rock
	{
		map textures/groundportal/t1l1_center_e.tga
		nofog
		surfaceparm nolightmap
	}
}

GroundPortal/t1l1_center_f
{
	qer_editorimage textures/groundportal/t1l1_center_f.tga
	fullbright
	surfaceparm rock
	{
		map textures/groundportal/t1l1_center_f.tga
		nofog
		surfaceparm nolightmap
	}
}

GroundPortal/t1l1_center_g
{
	qer_editorimage textures/groundportal/t1l1_center_g.tga
	fullbright
	surfaceparm rock
	{
		map textures/groundportal/t1l1_center_g.tga
		nofog
		surfaceparm nolightmap
	}
}

GroundPortal/t1l1_center_h
{
	qer_editorimage textures/groundportal/t1l1_center_h.tga
	fullbright
	surfaceparm rock
	{
		map textures/groundportal/t1l1_center_h.tga
		nofog
		surfaceparm nolightmap
	}
}

GroundPortal/t1l1_center_i
{
	qer_editorimage textures/groundportal/t1l1_center_i.tga
	fullbright
	surfaceparm rock
	{
		map textures/groundportal/t1l1_center_i.tga
		nofog
		surfaceparm nolightmap
	}
}

TAnatural/m3l3grass_shed
{
	qer_editorimage textures/TAnatural/m3l3grass_shed.tga
	qer_keyword natural
	qer_keyword TA 
	qer_keyword ass
	surfaceparm glass
	{
		map textures/TAnatural/m313grass_shed.tga
		
	}
}
