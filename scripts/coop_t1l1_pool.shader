// HZM coop [user 2026-12-14] t1l1: the pool under the hanging paratrooper (models/fx/coop_t1l1_pool.tik): the death pool's own
// picture, its dark red baked in, on a flat plane that the script makes grow. polygonOffset: no flicker on the ground.
coop_t1l1_pool
{
	cull none
	polygonOffset
	{
		map textures/sprites/coop_bloodpool.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen identity
	}
}
