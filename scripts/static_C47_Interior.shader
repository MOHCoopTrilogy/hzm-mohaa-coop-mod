// HZM coop [user 2026-12-14 "i think the inside of our plane is floating"] t1l1: stock mainta/pak1 file + alphaGen tikiDistFade.
// The cabin of the drop plane is a STATIC model of the BSP, 13.6 k over the barn: no script can hide it, and since the far
// show draws without the farplane's culling (farplane_cull 0) it hung in the night sky as a small dark box. The renderer skips
// a static model's surface past tikiDistFade's distance (tr_staticmodels.cpp): inside the cabin nothing changes (its far end
// is 500 u away), from 1400 u on it is not drawn. The two-pass lamps fade by alpha (alphafunc on the first pass).
c47i_Bars
{
	qer_editorimage textures/models/static/C47_Interior/supports.tga
	{
		map textures/models/static/C47_Interior/supports.tga
		alphafunc GE128
		rgbGen lightingSpherical
		alphaGen tikiDistFade 1300 100
	}
}

c47i_Floor_piece
{
	qer_editorimage textures/models/static/C47_Interior/floor_center.tga
	{
		map textures/models/static/C47_Interior/floor_center.tga
		rgbGen lightingSpherical
		alphaGen tikiDistFade 1300 100
	}
}

c47i_cockpit
{
	qer_editorimage textures/models/static/C47_Interior/cockpit.tga
	{
		map textures/models/static/C47_Interior/cockpit.tga
		rgbGen lightingSpherical
		alphaGen tikiDistFade 1300 100
	}
}

c47i_Wall_cp
{
	qer_editorimage textures/models/static/C47_Interior/wall_2_1.tga
	{
		map textures/models/static/C47_Interior/wall_2_1.tga
		rgbGen lightingSpherical
		alphaGen tikiDistFade 1300 100
	}
}

c47i_Wall_side
{
	qer_editorimage textures/models/static/C47_Interior/metal_1_1.tga
	{
		map textures/models/static/C47_Interior/metal_1_1.tga
		rgbGen lightingSpherical
		alphaGen tikiDistFade 1300 100
	}
}

c47i_Floor
{
	qer_editorimage textures/models/static/C47_Interior/floor.tga
	{
		map textures/models/static/C47_Interior/floor.tga
		rgbGen lightingSpherical
		alphaGen tikiDistFade 1300 100
	}
}

c47i_Metal_panel_1
{
	qer_editorimage textures/models/static/C47_Interior/side_metal.tga
	{
		map textures/models/static/C47_Interior/side_metal.tga
		rgbGen lightingSpherical
		alphaGen tikiDistFade 1300 100
	}
}

c47i_Steel
{
	qer_editorimage textures/models/static/C47_Interior/seat_metal.tga
	{
		map textures/models/static/C47_Interior/seat_metal.tga
		rgbGen lightingSpherical
		alphaGen tikiDistFade 1300 100
	}
}

c47i_Cushin
{
	qer_editorimage textures/models/static/C47_Interior/seat_cushin.tga
	{
		map textures/models/static/C47_Interior/seat_cushin.tga
		rgbGen lightingSpherical
		alphaGen tikiDistFade 1300 100
	}
}

c47i_Support_beam
{
	qer_editorimage textures/models/static/C47_Interior/supports_2.tga
	{
		map textures/models/static/C47_Interior/supports_2.tga
		rgbGen lightingSpherical
		alphaGen tikiDistFade 1300 100
	}
}

c47i_Light_case
{
	qer_editorimage textures/models/static/C47_Interior/light_case.tga
	{
		map textures/models/static/C47_Interior/light_case.tga
		rgbGen lightingSpherical
		alphaGen tikiDistFade 1300 100
	}
}

c47i_Seat_indent
{
	qer_editorimage textures/models/static/C47_Interior/seat_metal_indent.tga
	{
		map textures/models/static/C47_Interior/seat_metal_indent.tga
		rgbGen lightingSpherical
		alphaGen tikiDistFade 1300 100
	}
}

c47i_Light_box
{
	qer_editorimage textures/models/static/C47_Interior/lights.tga
	{
		map textures/models/static/C47_Interior/lights.tga
		rgbGen lightingSpherical
		alphaGen tikiDistFade 1300 100
	}
}

c47i_Light_box_red
{
	qer_editorimage textures/models/static/C47_Interior/lights.tga
	{
		map textures/models/static/C47_Interior/lights.tga
		alphafunc GE128
		rgbGen lightingSpherical
		alphaGen tikiDistFade 1300 100
	}
	{
		map textures/models/static/C47_Interior/lights_alpha.tga
		blendfunc GL_SRC_ALPHA GL_ONE
		alphaGen tikiDistFade 1300 100
	}
}

c47i_Light_box_green
{
	qer_editorimage textures/models/static/C47_Interior/lights.tga
	{
		map textures/models/static/C47_Interior/lights.tga
		alphafunc GE128
		rgbGen lightingSpherical
		alphaGen tikiDistFade 1300 100
	}
	{
		map textures/models/static/C47_Interior/lights_go_alpha.tga
		blendfunc GL_SRC_ALPHA GL_ONE
		alphaGen tikiDistFade 1300 100
	}
}

c47i_Window_1
{
	qer_editorimage textures/models/static/C47_Interior/window_1.tga
	{
		map textures/models/static/C47_Interior/window_1.tga
		rgbGen lightingSpherical
		alphaGen tikiDistFade 1300 100
	}
}

c47i_light
{
	qer_editorimage textures/models/static/C47_Interior/c47_illum.tga
	{
		map textures/models/static/C47_Interior/c47_illum.tga
		rgbGen lightingSpherical
		alphaGen tikiDistFade 1300 100
	}
}

c47i_black
{
	qer_editorimage textures/models/static/C47_Interior/c47_black.tga
	{
		map textures/models/static/C47_Interior/c47_black.tga
		rgbGen lightingSpherical
		alphaGen tikiDistFade 1300 100
	}
}
