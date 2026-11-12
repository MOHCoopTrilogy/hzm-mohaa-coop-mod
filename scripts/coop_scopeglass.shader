// [scopes1025] REAL OPTICAL GLASS for the scoped rifles' ocular / objective lens, seen from the side (hip, sprint, hip reload, idle).
// Dark coated glass (deep blue / green / amber coating) + an environment sheen that moves with the view angle. The names contain "glass" so the gl2 lens pass finds the glass surface (mask);
// while the scope is up the engine skips this surface and shows the live picture instead, crossfading from this glass over the raise.
// Generated rows: docs/proposals/kickoff_2026-10-18/scopes_1025/tools/glass_tiks.py
// [user 2026-11-11] "the stg44 scope looks terrible in first person": the sheen was env_sheen (a ball with black corners)
// laid twice, the second scaled and scrolling, so the ball's edge tiled across the flat lens as hard white bands.
// Now ONE layer of env_lens (a soft glow that fills the square): dark coated glass with a quiet highlight.

coop_scope_glass_blue
{
	nopicmip
	{
		map $whiteimage
		rgbGen const ( 0.010 0.026 0.055 )
	}
	{
		map textures/coop_skins/env_lens.tga
		blendFunc add
		tcGen environment
		rgbGen const ( 0.50 0.58 0.75 )
	}
}

coop_scope_glass_green
{
	nopicmip
	{
		map $whiteimage
		rgbGen const ( 0.010 0.040 0.028 )
	}
	{
		map textures/coop_skins/env_lens.tga
		blendFunc add
		tcGen environment
		rgbGen const ( 0.46 0.66 0.52 )
	}
}

coop_scope_glass_amber
{
	nopicmip
	{
		map $whiteimage
		rgbGen const ( 0.060 0.032 0.006 )
	}
	{
		map textures/coop_skins/env_lens.tga
		blendFunc add
		tcGen environment
		rgbGen const ( 0.72 0.55 0.28 )
	}
}
