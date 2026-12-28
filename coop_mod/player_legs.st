	// ===================================================== //
	// Leg state machine for Mike Powell, the hero of MoH PC //
	// ===================================================== //

// The leg state machine takes care of states for the legs only.  The
// torso state machine can override the leg state machine with states
// which require animations of the whole body, such as climbing and
// sprinting.  The animations in this state file control the whole body,
// but most of the time the torso state machine overrides the animation
// for the upper body.

////////////////////////////////////////////////////////////////
//
// Standing
//
////////////////////////////////////////////////////////////////

state STAND
{
	entrycommands
	{
		modheight "stand"
		movementstealth "1.0"
		moveposflags "standing"
	}
	legs
	{
		mp40_stand_idle				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_stand_idle				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_stand_idle			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_stand_idle			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_stand_idle			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_stand_idle			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_stand_idle	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_stand_idle			: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_stand_idle			: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_stand_idle			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_stand_idle				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_stand_idle				: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_stand_idle			: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_stand_idle			: default
	}

	states
	{
		FALL				: FALLING
		// HZM coop [bug-3560] PRONE FROM ANY UPRIGHT GROUND STATE. Until now only the CROUCH_* states had this
		// row, on the assumption that the crouch press had always been taken first. It is not: a press made in
		// a frame the player is off the ground (rough terrain, a landing) is never taken (ONGROUND +CROUCH),
		// and then Player::TickCoopProne raised COOP_PRONE on a body that stayed standing - crawl speed, no
		// sprint, nothing on screen. The engine now also refuses to raise the flag outside the states that
		// carry this row and drops one the body does not follow within 0.75 s.
		PRONE_IDLE			: COOP_PRONE		// HZM coop [bug-3560] see STAND
		// HZM coop [216] - manning pose that actually fires for coop players: the vanilla rows
		// below require !HAS_WEAPON (never true with a rifle in inventory - bug-309)
		COOP_TURRET_MAN		: COOP_ON_TURRET
		VEHICLE_TURRET_START	: IS_USING_VEHICLE IS_USING_TURRET !HAS_WEAPON
		VEHICLE_START		: IS_USING_VEHICLE !HAS_WEAPON
		TURRET_START		: IS_USING_TURRET !HAS_WEAPON
		
		CROUCH_IDLE			: ONGROUND +CROUCH !DUCKED_VIEW_IN_WATER
		CROUCH_DENIED		: ONGROUND +CROUCH DUCKED_VIEW_IN_WATER

		// HZM coop - TAKE COVER [214]: engine-validated pose requests (Player::TickCoopCover).
		// COOP_COVER = standing back-to-wall, COOP_COVER_LOW = low obstacle ahead (the COVER_LOW
		// state's modheight "duck" tucks the player automatically).
		// [cover v3, user 2026-11-01] Moving no longer cancels cover (you slide along it), so these
		// rows must win over the walk/run edges below - and AIMING from wall cover is a plain
		// standing aim (the body turns to the view, pmove pops it out past the corner), so a peek
		// stays in STAND with the torso in COVER_PEEK_TORSO. Both rows are ALSO in every walk/run/
		// crouch-walk state: cover can now engage while the legs are still in a move state.
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW

		RUN_FORWARD			: RUN FORWARD HAS_VELOCITY !BLOCKED "2"
		RUN_BACKWARD		: RUN BACKWARD HAS_VELOCITY !BLOCKED "2"
		RUN_LEFT			: RUN STRAFE_LEFT HAS_VELOCITY !BLOCKED "2"
		RUN_BACKWARD		: RUN STRAFE_RIGHT HAS_VELOCITY !BLOCKED "2"

		WALK_FORWARD		: FORWARD HAS_VELOCITY !BLOCKED "2"
		WALK_BACKWARD		: BACKWARD HAS_VELOCITY !BLOCKED "2"
		WALK_LEFT			: STRAFE_LEFT HAS_VELOCITY !BLOCKED "2"
		WALK_BACKWARD		: STRAFE_RIGHT HAS_VELOCITY !BLOCKED "2"

		// restart if our weapon has changed
		STAND				: +HAS_WEAPON
		STAND				: -HAS_WEAPON
		
		JUMP_STANDING		: +JUMP ONGROUND !DUCKED_VIEW_IN_WATER
		
		// pitch a new idle anim if the anim finished
		STAND				: ANIMDONE_LEGS
	}
}


////////////////////////////////////////////////////////////////
//
// Running
//
////////////////////////////////////////////////////////////////

state RUN_FORWARD
{
	entrycommands
	{
		movementstealth "0.25"
		moveposflags "standing" "running"
	}
	legs
	{
		mp40_stand_run_fwd				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_stand_run_fwd				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_stand_run_fwd			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_stand_run_fwd			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_stand_run_fwd			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_stand_run_fwd			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_stand_run_fwd	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_stand_run_fwd			: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_stand_run_fwd				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_stand_run_fwd			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_stand_run_fwd				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_stand_run_fwd				: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_stand_run_fwd			: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_stand_run_fwd			: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		LIMP_FORWARD	: COOP_LIMPING		// HZM coop bug-1291 - low-health limp
		SPRINT_FORWARD		: COOP_SPRINTING

		FALL				: FALLING
		PRONE_IDLE			: COOP_PRONE		// HZM coop [bug-3560] see STAND

		CROUCH_IDLE			: ONGROUND +CROUCH !DUCKED_VIEW_IN_WATER
		CROUCH_DENIED		: ONGROUND +CROUCH DUCKED_VIEW_IN_WATER
		
		STAND				: !HAS_VELOCITY
		STAND				: BLOCKED "2"
		
		WALK_FORWARD		: !RUN FORWARD
		WALK_BACKWARD		: !RUN BACKWARD
		WALK_LEFT			: !RUN STRAFE_LEFT !FORWARD !BACKWARD
		WALK_BACKWARD		: !RUN STRAFE_RIGHT !FORWARD !BACKWARD

		RUN_BACKWARD		: BACKWARD
		RUN_LEFT			: STRAFE_LEFT !FORWARD !BACKWARD
		RUN_RIGHT			: STRAFE_RIGHT !FORWARD !BACKWARD
		
		// restart if our weapon has changed
		RUN_FORWARD	: +HAS_WEAPON
		RUN_FORWARD	: -HAS_WEAPON

		JUMP_FORWARD_RUN	: +JUMP ONGROUND !DUCKED_VIEW_IN_WATER
	}
}

state RUN_BACKWARD
{
	entrycommands
	{
		movementstealth "0.25"
		moveposflags "standing" "running"
	}
	legs
	{
		mp40_stand_run_back				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_stand_run_back				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_stand_run_back			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_stand_run_back			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_stand_run_back			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_stand_run_back			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_stand_run_back	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_stand_run_back			: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_stand_run_back			: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_stand_run_back			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_stand_run_back				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_stand_run_back				: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_stand_run_back			: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_stand_run_back			: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		LIMP_BACKWARD	: COOP_LIMPING		// HZM coop bug-1291 - low-health limp
		FALL				: FALLING
		PRONE_IDLE			: COOP_PRONE		// HZM coop [bug-3560] see STAND

		CROUCH_IDLE			: ONGROUND +CROUCH !DUCKED_VIEW_IN_WATER
		CROUCH_DENIED		: ONGROUND +CROUCH DUCKED_VIEW_IN_WATER

		STAND				: !HAS_VELOCITY
		STAND				: BLOCKED "2"

		WALK_FORWARD		: !RUN FORWARD
		WALK_BACKWARD		: !RUN BACKWARD
		WALK_LEFT			: !RUN STRAFE_LEFT !FORWARD !BACKWARD
		WALK_BACKWARD		: !RUN STRAFE_RIGHT !FORWARD !BACKWARD

		RUN_FORWARD			: FORWARD
		RUN_LEFT			: STRAFE_LEFT !FORWARD !BACKWARD
		RUN_RIGHT			: STRAFE_RIGHT !FORWARD !BACKWARD
		
		// restart if our weapon has changed
		RUN_BACKWARD		: +HAS_WEAPON
		RUN_BACKWARD		: -HAS_WEAPON

		JUMP_STANDING		: +JUMP ONGROUND !DUCKED_VIEW_IN_WATER
	}
}

state RUN_LEFT
{
	entrycommands
	{
		movementstealth "0.25"
		moveposflags "standing" "running"
	}
	legs
	{
		mp40_stand_run_left				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_stand_run_left				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_stand_run_left			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_stand_run_left			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_stand_run_left			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_stand_run_left			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_stand_run_left	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_stand_run_left			: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_stand_run_left			: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_stand_run_left			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_stand_run_left				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_stand_run_left				: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_stand_run_left			: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_stand_run_left			: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		LIMP_LEFT	: COOP_LIMPING		// HZM coop bug-1291 - low-health limp
		FALL				: FALLING
		PRONE_IDLE			: COOP_PRONE		// HZM coop [bug-3560] see STAND

		CROUCH_IDLE			: ONGROUND +CROUCH !DUCKED_VIEW_IN_WATER
		CROUCH_DENIED		: ONGROUND +CROUCH DUCKED_VIEW_IN_WATER

		STAND				: !HAS_VELOCITY
		STAND				: BLOCKED "2"

		WALK_FORWARD		: !RUN FORWARD !STRAFE_LEFT !STRAFE_RIGHT
		WALK_BACKWARD		: !RUN BACKWARD !STRAFE_LEFT !STRAFE_RIGHT
		WALK_LEFT			: !RUN STRAFE_LEFT
		WALK_BACKWARD		: !RUN STRAFE_RIGHT

		RUN_FORWARD			: FORWARD !STRAFE_LEFT !STRAFE_RIGHT
		RUN_BACKWARD		: BACKWARD !STRAFE_LEFT !STRAFE_RIGHT
		RUN_RIGHT			: STRAFE_RIGHT
		
		// restart if our weapon has changed
		RUN_LEFT			: +HAS_WEAPON
		RUN_LEFT			: -HAS_WEAPON

		JUMP_STANDING		: +JUMP ONGROUND !DUCKED_VIEW_IN_WATER
	}
}

state RUN_RIGHT
{
	entrycommands
	{
		movementstealth "0.25"
		moveposflags "standing" "running"
	}
	legs
	{
		mp40_stand_run_right			: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_stand_run_right			: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_stand_run_right			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_stand_run_right			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_stand_run_right			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_stand_run_right			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_stand_run_right	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_stand_run_right			: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_stand_run_right			: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_stand_run_right			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_stand_run_right				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_stand_run_right				: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_stand_run_right			: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_stand_run_right			: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		LIMP_RIGHT	: COOP_LIMPING		// HZM coop bug-1291 - low-health limp
		FALL				: FALLING
		PRONE_IDLE			: COOP_PRONE		// HZM coop [bug-3560] see STAND

		CROUCH_IDLE			: ONGROUND +CROUCH !DUCKED_VIEW_IN_WATER
		CROUCH_DENIED		: ONGROUND +CROUCH DUCKED_VIEW_IN_WATER

		STAND				: !HAS_VELOCITY
		STAND				: BLOCKED "2"
		
		WALK_FORWARD		: !RUN FORWARD !STRAFE_LEFT !STRAFE_RIGHT
		WALK_BACKWARD		: !RUN BACKWARD !STRAFE_LEFT !STRAFE_RIGHT
		WALK_LEFT			: !RUN STRAFE_LEFT
		WALK_BACKWARD		: !RUN STRAFE_RIGHT

		RUN_FORWARD			: FORWARD !STRAFE_LEFT !STRAFE_RIGHT
		RUN_BACKWARD		: BACKWARD !STRAFE_LEFT !STRAFE_RIGHT
		RUN_LEFT			: STRAFE_LEFT

		// restart if our weapon has changed
		RUN_RIGHT			: +HAS_WEAPON
		RUN_RIGHT			: -HAS_WEAPON

		JUMP_STANDING		: +JUMP ONGROUND !DUCKED_VIEW_IN_WATER
	}
}

////////////////////////////////////////////////////////////////
//
// Walking
//
////////////////////////////////////////////////////////////////

state WALK_FORWARD
{
	entrycommands
	{
		movementstealth "0.75"
		moveposflags "standing" "walking" // fixed... -1337SMITHY
	}
	legs
	{
		mp40_stand_walk_fwd				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_stand_walk_fwd				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_stand_walk_fwd			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_stand_walk_fwd			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_stand_walk_fwd			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_stand_walk_fwd			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_stand_walk_fwd	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_stand_walk_fwd			: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_stand_walk_fwd			: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_stand_walk_fwd			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_stand_walk_fwd				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_stand_walk_fwd				: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_stand_walk_fwd			: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_stand_walk_fwd			: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		LIMP_FORWARD	: COOP_LIMPING		// HZM coop bug-1291 - low-health limp
		FALL				: FALLING
		PRONE_IDLE			: COOP_PRONE		// HZM coop [bug-3560] see STAND

		CROUCH_IDLE			: ONGROUND +CROUCH !DUCKED_VIEW_IN_WATER
		CROUCH_DENIED		: ONGROUND +CROUCH DUCKED_VIEW_IN_WATER

		STAND				: BLOCKED "2"
		STAND				: !HAS_VELOCITY
		
		RUN_FORWARD			: RUN FORWARD
		RUN_BACKWARD		: RUN BACKWARD
		RUN_LEFT			: RUN STRAFE_LEFT !FORWARD !BACKWARD
		RUN_RIGHT			: RUN STRAFE_RIGHT !FORWARD !BACKWARD
		
		WALK_BACKWARD		: BACKWARD
		WALK_LEFT			: STRAFE_LEFT !FORWARD !BACKWARD
		WALK_RIGHT			: STRAFE_RIGHT !FORWARD !BACKWARD
		
		// restart if our weapon has changed
		WALK_FORWARD		: +HAS_WEAPON
		WALK_FORWARD		: -HAS_WEAPON

		JUMP_FORWARD_RUN	: +JUMP ONGROUND !DUCKED_VIEW_IN_WATER
	}
}

state WALK_BACKWARD
{
	entrycommands
	{
		movementstealth "0.75"
		moveposflags "standing" "walking"
	}
	legs
	{
		mp40_stand_walk_back				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_stand_walk_back				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_stand_walk_back				: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_stand_walk_back				: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_stand_walk_back				: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_stand_walk_back				: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_stand_walk_back	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_stand_walk_back				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_stand_walk_back				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_stand_walk_back				: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_stand_walk_back					: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_stand_walk_back					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_stand_walk_back				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_stand_walk_back				: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		LIMP_BACKWARD	: COOP_LIMPING		// HZM coop bug-1291 - low-health limp
		FALL				: FALLING
		PRONE_IDLE			: COOP_PRONE		// HZM coop [bug-3560] see STAND

		CROUCH_IDLE			: ONGROUND +CROUCH !DUCKED_VIEW_IN_WATER
		CROUCH_DENIED		: ONGROUND +CROUCH DUCKED_VIEW_IN_WATER

		STAND				: BLOCKED "2"
		STAND				: !HAS_VELOCITY
		
		RUN_FORWARD			: RUN FORWARD
		RUN_BACKWARD		: RUN BACKWARD
		RUN_LEFT			: RUN STRAFE_LEFT !FORWARD !BACKWARD
		RUN_RIGHT			: RUN STRAFE_RIGHT !FORWARD !BACKWARD
		
		WALK_FORWARD		: FORWARD
		WALK_LEFT			: STRAFE_LEFT !FORWARD !BACKWARD
		WALK_RIGHT			: STRAFE_RIGHT !FORWARD !BACKWARD
		
		// restart if our weapon has changed
		WALK_BACKWARD		: +HAS_WEAPON
		WALK_BACKWARD		: -HAS_WEAPON

		JUMP_STANDING	: +JUMP ONGROUND !DUCKED_VIEW_IN_WATER
	}
}

state WALK_LEFT
{
	entrycommands
	{
		movementstealth "0.75"
		moveposflags "standing" "walking"
	}
	legs
	{
		mp40_stand_walk_left				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_stand_walk_left				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_stand_walk_left				: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_stand_walk_left				: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_stand_walk_left				: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_stand_walk_left				: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_stand_walk_left	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_stand_walk_left				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_stand_walk_left				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_stand_walk_left				: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_stand_walk_left					: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_stand_walk_left					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_stand_walk_left				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_stand_walk_left				: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		LIMP_LEFT	: COOP_LIMPING		// HZM coop bug-1291 - low-health limp
		FALL				: FALLING
		PRONE_IDLE			: COOP_PRONE		// HZM coop [bug-3560] see STAND

		CROUCH_IDLE			: ONGROUND +CROUCH !DUCKED_VIEW_IN_WATER
		CROUCH_DENIED		: ONGROUND +CROUCH DUCKED_VIEW_IN_WATER

		STAND				: BLOCKED "2"
		STAND				: !HAS_VELOCITY
		
		RUN_FORWARD			: RUN FORWARD !STRAFE_LEFT !STRAFE_RIGHT
		RUN_BACKWARD		: RUN BACKWARD !STRAFE_LEFT !STRAFE_RIGHT
		RUN_LEFT			: RUN STRAFE_LEFT
		RUN_RIGHT			: RUN STRAFE_RIGHT
		
		WALK_FORWARD		: FORWARD !STRAFE_LEFT !STRAFE_RIGHT
		WALK_BACKWARD		: BACKWARD !STRAFE_LEFT !STRAFE_RIGHT
		WALK_RIGHT			: STRAFE_RIGHT
		
		// restart if our weapon has changed
		WALK_LEFT			: +HAS_WEAPON
		WALK_LEFT			: -HAS_WEAPON

		JUMP_STANDING		: +JUMP ONGROUND !DUCKED_VIEW_IN_WATER
	}
}

state WALK_RIGHT
{
	entrycommands
	{
		movementstealth "0.75"
		moveposflags "standing" "walking"
	}
	legs
	{
		mp40_stand_walk_right				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_stand_walk_right				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_stand_walk_right			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_stand_walk_right			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_stand_walk_right			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_stand_walk_right			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_stand_walk_right	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_stand_walk_right				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_stand_walk_right				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_stand_walk_right			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_stand_walk_right				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_stand_walk_right					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_stand_walk_right				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_stand_walk_right			: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		LIMP_RIGHT	: COOP_LIMPING		// HZM coop bug-1291 - low-health limp
		FALL				: FALLING
		PRONE_IDLE			: COOP_PRONE		// HZM coop [bug-3560] see STAND

		CROUCH_IDLE			: ONGROUND +CROUCH !DUCKED_VIEW_IN_WATER
		CROUCH_DENIED		: ONGROUND +CROUCH DUCKED_VIEW_IN_WATER

		STAND				: BLOCKED "2"
		STAND				: !HAS_VELOCITY
		
		RUN_FORWARD			: RUN FORWARD !STRAFE_LEFT !STRAFE_RIGHT
		RUN_BACKWARD		: RUN BACKWARD !STRAFE_LEFT !STRAFE_RIGHT
		RUN_LEFT			: RUN STRAFE_LEFT
		RUN_RIGHT			: RUN STRAFE_RIGHT
		
		WALK_FORWARD		: FORWARD !STRAFE_LEFT !STRAFE_RIGHT
		WALK_BACKWARD		: BACKWARD !STRAFE_LEFT !STRAFE_RIGHT
		WALK_LEFT			: STRAFE_LEFT
		
		// restart if our weapon has changed
		WALK_RIGHT			: +HAS_WEAPON
		WALK_RIGHT			: -HAS_WEAPON

		JUMP_STANDING		: +JUMP ONGROUND !DUCKED_VIEW_IN_WATER
	}
}


////////////////////////////////////////////////////////////////
//
// Crouching
//
////////////////////////////////////////////////////////////////

// this state is called to notify the player that he can't duck
state CROUCH_DENIED
{
	entrycommands
	{
		iprint "Can't duck under water"
	}
	
	states
	{
		STAND	: default
	}
}

state CROUCH_IDLE
{
	entrycommands
	{
		modheight "duck"
		movementstealth "1.25"
		moveposflags "crouching"
	}
	legs
	{
		mp40_crouch_idle				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_crouch_idle				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_crouch_idle				: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_crouch_idle				: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_crouch_idle				: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_crouch_idle				: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_crouch_idle	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_crouch_idle				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_crouch_idle				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_crouch_idle				: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_crouch_idle					: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_crouch_idle					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_crouch_idle				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_crouch_idle				: default
	}

	states
	{
		FALL_DUCKED				: FALLING
		
		STAND					: JUMP CHECK_HEIGHT "stand"
		STAND					: +CROUCH CHECK_HEIGHT "stand"
		STAND					: VIEW_IN_WATER CHECK_HEIGHT "stand"

		// HZM coop - TAKE COVER [214]: already crouched at a low obstacle when the pose engages
		COVER_LOW				: COOP_COVER_LOW
		// [cover v3] a key press crouched against a TALL wall gives wall cover (COVER_WALL stands up)
		COVER_WALL				: COOP_COVER !COOP_COVER_PEEK

		// HZM coop [user 2026-08-24] PRONE. COOP_PRONE is published by Player::TickCoopProne after the
		// crouch key has been HELD for coop_proneHold - a hold, not a tap, because tap-crouch is already
		// the stand/crouch toggle and thousands of existing inputs use it.
		// Leaving prone is guarded ENGINE-side by a standing-clearance trace, so !COOP_PRONE can never
		// fire while the player is under something they cannot stand up into.
		PRONE_IDLE				: COOP_PRONE

		CROUCH_SPRINT			: COOP_CROUCH_SPRINT HAS_VELOCITY !BLOCKED "2"
		CROUCH_RUN_FORWARD		: RUN FORWARD HAS_VELOCITY !BLOCKED "2"
		CROUCH_RUN_BACKWARD		: RUN BACKWARD HAS_VELOCITY !BLOCKED "2"
		CROUCH_RUN_LEFT			: RUN STRAFE_LEFT HAS_VELOCITY !BLOCKED "2"
		CROUCH_RUN_BACKWARD		: RUN STRAFE_RIGHT HAS_VELOCITY !BLOCKED "2"

		CROUCH_WALK_FORWARD		: FORWARD HAS_VELOCITY !BLOCKED "2"
		CROUCH_WALK_BACKWARD	: BACKWARD HAS_VELOCITY !BLOCKED "2"
		CROUCH_WALK_LEFT		: STRAFE_LEFT HAS_VELOCITY !BLOCKED "2"
		CROUCH_WALK_BACKWARD	: STRAFE_RIGHT HAS_VELOCITY !BLOCKED "2"

		// restart if our weapon has changed
		CROUCH_IDLE				: +HAS_WEAPON
		CROUCH_IDLE				: -HAS_WEAPON
	}
}

////////////////////////////////////////////////////////////////
//
// Crouch Walking
//
////////////////////////////////////////////////////////////////

state CROUCH_WALK_FORWARD
{
	entrycommands
	{
		modheight "duck"
		movementstealth "1.0"
		moveposflags "crouching" "walking"
	}
	legs
	{
		mp40_crouch_walk_fwd				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_crouch_walk_fwd				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_crouch_walk_fwd				: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_crouch_walk_fwd				: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_crouch_walk_fwd				: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_crouch_walk_fwd				: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_crouch_walk_fwd	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_crouch_walk_fwd				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_crouch_walk_fwd				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_crouch_walk_fwd				: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_crouch_walk_fwd					: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_crouch_walk_fwd					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_crouch_walk_fwd				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_crouch_walk_fwd				: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		// HZM coop [user 2026-08-24] prone must be reachable while MOVING too - only
		// CROUCH_IDLE had this at first, so holding crouch while walking silently did nothing.
		PRONE_IDLE				: COOP_PRONE
		CROUCH_SPRINT			: COOP_CROUCH_SPRINT HAS_VELOCITY !BLOCKED "2"

		FALL_DUCKED				: FALLING

		STAND					: JUMP CHECK_HEIGHT "stand"
		STAND					: +CROUCH CHECK_HEIGHT "stand"
		STAND					: VIEW_IN_WATER CHECK_HEIGHT "stand"		
	
		CROUCH_IDLE				: !HAS_VELOCITY
		CROUCH_IDLE				: BLOCKED "2"
		
		CROUCH_RUN_FORWARD		: RUN FORWARD
		CROUCH_RUN_BACKWARD		: RUN BACKWARD
		CROUCH_RUN_LEFT			: RUN STRAFE_LEFT !FORWARD !BACKWARD
		CROUCH_RUN_RIGHT		: RUN STRAFE_RIGHT !FORWARD !BACKWARD
		
		CROUCH_WALK_BACKWARD	: BACKWARD
		CROUCH_WALK_LEFT		: STRAFE_LEFT !FORWARD !BACKWARD
		CROUCH_WALK_RIGHT		: STRAFE_RIGHT !FORWARD !BACKWARD
		
		// restart if our weapon has changed
		CROUCH_WALK_FORWARD		: +HAS_WEAPON
		CROUCH_WALK_FORWARD		: -HAS_WEAPON
	}
}

state CROUCH_WALK_BACKWARD
{
	entrycommands
	{
		modheight "duck"
		movementstealth "1.0"
		moveposflags "crouching" "walking"
	}
	legs
	{
		mp40_crouch_walk_back				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_crouch_walk_back				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_crouch_walk_back			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_crouch_walk_back			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_crouch_walk_back			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_crouch_walk_back			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_crouch_walk_back	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_crouch_walk_back				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_crouch_walk_back				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_crouch_walk_back			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_crouch_walk_back				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_crouch_walk_back					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_crouch_walk_back				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_crouch_walk_back			: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		// HZM coop [user 2026-08-24] prone must be reachable while MOVING too - only
		// CROUCH_IDLE had this at first, so holding crouch while walking silently did nothing.
		PRONE_IDLE				: COOP_PRONE

		FALL_DUCKED				: FALLING

		STAND				: JUMP CHECK_HEIGHT "stand"
		STAND				: +CROUCH CHECK_HEIGHT "stand"
		STAND				: VIEW_IN_WATER CHECK_HEIGHT "stand"		

		CROUCH_IDLE			: !HAS_VELOCITY
		CROUCH_IDLE			: BLOCKED "2"

		
		CROUCH_RUN_FORWARD		: RUN FORWARD
		CROUCH_RUN_BACKWARD		: RUN BACKWARD
		CROUCH_RUN_LEFT			: RUN STRAFE_LEFT !FORWARD !BACKWARD
		CROUCH_RUN_RIGHT		: RUN STRAFE_RIGHT !FORWARD !BACKWARD
		
		CROUCH_WALK_FORWARD		: FORWARD
		CROUCH_WALK_LEFT		: STRAFE_LEFT !FORWARD !BACKWARD
		CROUCH_WALK_RIGHT		: STRAFE_RIGHT !FORWARD !BACKWARD
		
		// restart if our weapon has changed
		CROUCH_WALK_BACKWARD	: +HAS_WEAPON
		CROUCH_WALK_BACKWARD	: -HAS_WEAPON
	}
}

state CROUCH_WALK_LEFT
{
	entrycommands
	{
		modheight "duck"
		movementstealth "1.0"
		moveposflags "crouching" "walking"
	}
	legs
	{
		mp40_crouch_walk_left				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_crouch_walk_left				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_crouch_walk_left			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_crouch_walk_left			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_crouch_walk_left			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_crouch_walk_left			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_crouch_walk_left	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_crouch_walk_left				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_crouch_walk_left				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_crouch_walk_left			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_crouch_walk_left				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_crouch_walk_left					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_crouch_walk_left				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_crouch_walk_left			: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		// HZM coop [user 2026-08-24] prone must be reachable while MOVING too - only
		// CROUCH_IDLE had this at first, so holding crouch while walking silently did nothing.
		PRONE_IDLE				: COOP_PRONE

		FALL_DUCKED				: FALLING

		STAND					: JUMP CHECK_HEIGHT "stand"
		STAND					: +CROUCH CHECK_HEIGHT "stand"
		STAND					: VIEW_IN_WATER CHECK_HEIGHT "stand"		

		CROUCH_IDLE				: !HAS_VELOCITY
		CROUCH_IDLE				: BLOCKED "2"

		
		CROUCH_RUN_FORWARD		: RUN FORWARD !STRAFE_LEFT !STRAFE_RIGHT
		CROUCH_RUN_BACKWARD		: RUN BACKWARD !STRAFE_LEFT !STRAFE_RIGHT
		CROUCH_RUN_LEFT			: RUN STRAFE_LEFT
		CROUCH_RUN_RIGHT		: RUN STRAFE_RIGHT
		
		CROUCH_WALK_FORWARD		: FORWARD !STRAFE_LEFT !STRAFE_RIGHT
		CROUCH_WALK_BACKWARD	: BACKWARD !STRAFE_LEFT !STRAFE_RIGHT
		CROUCH_WALK_RIGHT		: STRAFE_RIGHT
		
		// restart if our weapon has changed
		CROUCH_WALK_LEFT		: +HAS_WEAPON
		CROUCH_WALK_LEFT		: -HAS_WEAPON
	}
}

state CROUCH_WALK_RIGHT
{
	entrycommands
	{
		modheight "duck"
		movementstealth "1.0"
		moveposflags "crouching" "walking"
	}
	legs
	{
		mp40_crouch_walk_right				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_crouch_walk_right				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_crouch_walk_right			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_crouch_walk_right			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_crouch_walk_right			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_crouch_walk_right			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_crouch_walk_right	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_crouch_walk_right			: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_crouch_walk_right				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_crouch_walk_right			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_crouch_walk_right				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_crouch_walk_right				: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_crouch_walk_right			: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_crouch_walk_right			: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		// HZM coop [user 2026-08-24] prone must be reachable while MOVING too - only
		// CROUCH_IDLE had this at first, so holding crouch while walking silently did nothing.
		PRONE_IDLE				: COOP_PRONE

		FALL_DUCKED				: FALLING

		STAND					: JUMP CHECK_HEIGHT "stand"
		STAND					: +CROUCH CHECK_HEIGHT "stand"
		STAND					: VIEW_IN_WATER CHECK_HEIGHT "stand"		

		CROUCH_IDLE				: !HAS_VELOCITY
		CROUCH_IDLE				: BLOCKED "2"

		
		CROUCH_RUN_FORWARD		: RUN FORWARD !STRAFE_LEFT !STRAFE_RIGHT
		CROUCH_RUN_BACKWARD		: RUN BACKWARD !STRAFE_LEFT !STRAFE_RIGHT
		CROUCH_RUN_LEFT			: RUN STRAFE_LEFT
		CROUCH_RUN_RIGHT		: RUN STRAFE_RIGHT
		
		CROUCH_WALK_FORWARD		: FORWARD !STRAFE_LEFT !STRAFE_RIGHT
		CROUCH_WALK_BACKWARD	: BACKWARD !STRAFE_LEFT !STRAFE_RIGHT
		CROUCH_WALK_LEFT		: STRAFE_LEFT
		
		// restart if our weapon has changed
		CROUCH_WALK_RIGHT		: +HAS_WEAPON
		CROUCH_WALK_RIGHT		: -HAS_WEAPON
	}
}

////////////////////////////////////////////////////////////////
//
// Crouch Running
//
////////////////////////////////////////////////////////////////

state CROUCH_RUN_FORWARD
{
	entrycommands
	{
		modheight "duck"
		movementstealth "0.75"
		moveposflags "crouching" "running"
	}
	legs
	{
		mp40_crouch_run_fwd				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_crouch_run_fwd				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_crouch_run_fwd			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_crouch_run_fwd			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_crouch_run_fwd			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_crouch_run_fwd			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_crouch_run_fwd	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_crouch_run_fwd			: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_crouch_run_fwd			: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_crouch_run_fwd			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_crouch_run_fwd				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_crouch_run_fwd				: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_crouch_run_fwd			: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_crouch_run_fwd			: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		// HZM coop [user 2026-08-24] prone must be reachable while MOVING too - only
		// CROUCH_IDLE had this at first, so holding crouch while walking silently did nothing.
		PRONE_IDLE				: COOP_PRONE
		CROUCH_SPRINT			: COOP_CROUCH_SPRINT HAS_VELOCITY !BLOCKED "2"

		FALL_DUCKED				: FALLING

		STAND					: JUMP CHECK_HEIGHT "stand"
		STAND					: +CROUCH CHECK_HEIGHT "stand"
		STAND					: VIEW_IN_WATER CHECK_HEIGHT "stand"		

		CROUCH_IDLE				: !HAS_VELOCITY
		CROUCH_IDLE				: BLOCKED "2"
		
		CROUCH_WALK_FORWARD		: !RUN FORWARD
		CROUCH_WALK_BACKWARD	: !RUN BACKWARD
		CROUCH_WALK_LEFT		: !RUN STRAFE_LEFT !FORWARD !BACKWARD
		CROUCH_WALK_BACKWARD	: !RUN STRAFE_RIGHT !FORWARD !BACKWARD

		CROUCH_RUN_BACKWARD		: BACKWARD
		CROUCH_RUN_LEFT			: STRAFE_LEFT !FORWARD !BACKWARD
		CROUCH_RUN_RIGHT		: STRAFE_RIGHT !FORWARD !BACKWARD
		
		// restart if our weapon has changed
		CROUCH_RUN_FORWARD	: +HAS_WEAPON
		CROUCH_RUN_FORWARD	: -HAS_WEAPON
	}
}

// HZM coop [crouch sprint 2026-12-25] already crouched, then sprint key + forward (Player::TickSprint, coop_crouchSprint). The
// crouch hull stays and the stand-up rows are the crouch run's, so a low ceiling keeps him down. A slide is not this state.
state CROUCH_SPRINT
{
	entrycommands
	{
		modheight "duck"
		movementstealth "0.25"
		moveposflags "crouching" "running"
	}

	legs
	{
		// the mine detectors are class grenade: they keep the run they had
		grenade_crouch_run_fwd : IS_WEAPON_ACTIVE "mainhand" "Minedetector"
		grenade_crouch_run_fwd : IS_WEAPON_ACTIVE "mainhand" "Minensuchgerat"
		coop_crouchsprint_bazooka : IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		coop_crouchsprint_panzerschreck : IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		coop_crouchsprint_panzerfaust : IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		coop_crouchsprint_piat : IS_WEAPON_ACTIVE "mainhand" "PIAT"
		coop_crouchsprint_pistol : IS_WEAPONCLASS_ACTIVE "mainhand" "pistol"
		coop_crouchsprint_grenade : IS_WEAPONCLASS_ACTIVE "mainhand" "grenade"
		coop_crouchsprint_2h : default
	}

	states
	{
		CROUCH_RUN_FORWARD	: !COOP_CROUCH_SPRINT

		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		PRONE_IDLE			: COOP_PRONE

		FALL_DUCKED			: FALLING

		STAND				: JUMP CHECK_HEIGHT "stand"
		STAND				: +CROUCH CHECK_HEIGHT "stand"
		STAND				: VIEW_IN_WATER CHECK_HEIGHT "stand"

		CROUCH_IDLE			: !HAS_VELOCITY
		CROUCH_IDLE			: BLOCKED "2"

		CROUCH_SPRINT		: +HAS_WEAPON
		CROUCH_SPRINT		: -HAS_WEAPON
	}
}

state CROUCH_RUN_BACKWARD
{
	entrycommands
	{
		modheight "duck"
		movementstealth "0.75"
		moveposflags "crouching" "running"
	}
	legs
	{
		mp40_crouch_run_back				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_crouch_run_back				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_crouch_run_back				: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_crouch_run_back				: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_crouch_run_back				: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_crouch_run_back				: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_crouch_run_back	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_crouch_run_back				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_crouch_run_back				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_crouch_run_back				: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_crouch_run_back					: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_crouch_run_back					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_crouch_run_back				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_crouch_run_back				: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		// HZM coop [user 2026-08-24] prone must be reachable while MOVING too - only
		// CROUCH_IDLE had this at first, so holding crouch while walking silently did nothing.
		PRONE_IDLE				: COOP_PRONE

		FALL_DUCKED				: FALLING

		STAND					: JUMP CHECK_HEIGHT "stand"
		STAND					: +CROUCH CHECK_HEIGHT "stand"
		STAND					: VIEW_IN_WATER CHECK_HEIGHT "stand"		

		CROUCH_IDLE				: !HAS_VELOCITY
		CROUCH_IDLE				: BLOCKED "2"
		
		CROUCH_WALK_FORWARD		: !RUN FORWARD
		CROUCH_WALK_BACKWARD	: !RUN BACKWARD
		CROUCH_WALK_LEFT		: !RUN STRAFE_LEFT !FORWARD !BACKWARD
		CROUCH_WALK_BACKWARD	: !RUN STRAFE_RIGHT !FORWARD !BACKWARD

		CROUCH_RUN_FORWARD		: FORWARD
		CROUCH_RUN_LEFT			: STRAFE_LEFT !FORWARD !BACKWARD
		CROUCH_RUN_RIGHT		: STRAFE_RIGHT !FORWARD !BACKWARD
		
		// restart if our weapon has changed
		CROUCH_RUN_BACKWARD		: +HAS_WEAPON
		CROUCH_RUN_BACKWARD		: -HAS_WEAPON
	}
}

state CROUCH_RUN_LEFT
{
	entrycommands
	{
		modheight "duck"
		movementstealth "0.75"
		moveposflags "crouching" "running"
	}
	legs
	{
		mp40_crouch_run_left				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_crouch_run_left				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_crouch_run_left				: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_crouch_run_left				: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_crouch_run_left				: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_crouch_run_left				: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_crouch_run_left	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_crouch_run_left				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_crouch_run_left				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_crouch_run_left				: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_crouch_run_left					: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_crouch_run_left					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_crouch_run_left				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_crouch_run_left				: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		// HZM coop [user 2026-08-24] prone must be reachable while MOVING too - only
		// CROUCH_IDLE had this at first, so holding crouch while walking silently did nothing.
		PRONE_IDLE				: COOP_PRONE

		FALL_DUCKED				: FALLING

		STAND					: JUMP CHECK_HEIGHT "stand"
		STAND					: +CROUCH CHECK_HEIGHT "stand"
		STAND					: VIEW_IN_WATER CHECK_HEIGHT "stand"		

		CROUCH_IDLE				: !HAS_VELOCITY
		CROUCH_IDLE				: BLOCKED "2"
		
		CROUCH_WALK_FORWARD		: !RUN FORWARD !STRAFE_LEFT !STRAFE_RIGHT
		CROUCH_WALK_BACKWARD	: !RUN BACKWARD !STRAFE_LEFT !STRAFE_RIGHT
		CROUCH_WALK_LEFT		: !RUN STRAFE_LEFT
		CROUCH_WALK_BACKWARD	: !RUN STRAFE_RIGHT

		CROUCH_RUN_FORWARD		: FORWARD !STRAFE_LEFT !STRAFE_RIGHT
		CROUCH_RUN_BACKWARD		: BACKWARD !STRAFE_LEFT !STRAFE_RIGHT
		CROUCH_RUN_RIGHT		: STRAFE_RIGHT
		
		// restart if our weapon has changed
		CROUCH_RUN_LEFT			: +HAS_WEAPON
		CROUCH_RUN_LEFT			: -HAS_WEAPON
	}
}

state CROUCH_RUN_RIGHT
{
	entrycommands
	{
		modheight "duck"
		movementstealth "0.75"
		moveposflags "crouching" "running"
	}
	legs
	{
		mp40_crouch_run_right				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_crouch_run_right				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_crouch_run_right			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_crouch_run_right			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_crouch_run_right			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_crouch_run_right			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_crouch_run_right	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_crouch_run_right				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_crouch_run_right				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_crouch_run_right			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_crouch_run_right				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_crouch_run_right					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_crouch_run_right				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_crouch_run_right			: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		// HZM coop [user 2026-08-24] prone must be reachable while MOVING too - only
		// CROUCH_IDLE had this at first, so holding crouch while walking silently did nothing.
		PRONE_IDLE				: COOP_PRONE

		FALL_DUCKED				: FALLING

		STAND					: JUMP CHECK_HEIGHT "stand"
		STAND					: +CROUCH CHECK_HEIGHT "stand"
		STAND					: VIEW_IN_WATER CHECK_HEIGHT "stand"		

		CROUCH_IDLE				: !HAS_VELOCITY
		CROUCH_IDLE				: BLOCKED "2"
		
		CROUCH_WALK_FORWARD		: !RUN FORWARD !STRAFE_LEFT !STRAFE_RIGHT
		CROUCH_WALK_BACKWARD	: !RUN BACKWARD !STRAFE_LEFT !STRAFE_RIGHT
		CROUCH_WALK_LEFT		: !RUN STRAFE_LEFT
		CROUCH_WALK_BACKWARD	: !RUN STRAFE_RIGHT

		CROUCH_RUN_FORWARD		: FORWARD !STRAFE_LEFT !STRAFE_RIGHT
		CROUCH_RUN_BACKWARD		: BACKWARD !STRAFE_LEFT !STRAFE_RIGHT
		CROUCH_RUN_LEFT			: STRAFE_LEFT
		
		// restart if our weapon has changed
		CROUCH_RUN_RIGHT		: +HAS_WEAPON
		CROUCH_RUN_RIGHT		: -HAS_WEAPON
	}
}

////////////////////////////////////////////////////////////////
//
// Falling
//
////////////////////////////////////////////////////////////////

// falling in standing position
state FALL
{
	entrycommands
	{
		modheight "stand"
		movementstealth "0.5"
		moveposflags "offground" "falling"
	}
	legs
	{
		mp40_fall				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_fall				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_fall			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_fall			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_fall			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_fall			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_fall	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_fall				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_fall				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_fall			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_fall				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_fall					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_fall				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_fall			: default
	}

	states
	{
//		LAND			: ONGROUND CHECK_HEIGHT "stand"
//		LAND_DUCKED		: ONGROUND
		LAND			: ONGROUND
		
		FALL_DUCKED		: +CROUCH
	}
}

// land from falling in  a standing position
state LAND
{
	entrycommands
	{
		modheight "stand"
		movementstealth "0.5"
		moveposflags "standing"
	}
	states
	{
		LAND_IMPACT_HARD	: HARD_IMPACT
		LAND_IMPACT			: MEDIUM_IMPACT
		STAND				: default
	}
}

// land from falling in  a standing position
state LAND_IMPACT
{
	entrycommands
	{
		movementstealth "0.25"
		moveposflags "standing"
	}
	legs
	{
		mp40_land				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_land				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_land			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_land			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_land			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_land			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_land	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_land				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol"
		rifle_land				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_land			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade"
		smg_land				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_land					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_land				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_land			: default
	}

	states
	{
		STAND 			: ANIMDONE_LEGS CHECK_HEIGHT "stand"
		CROUCH_IDLE		: ANIMDONE_LEGS
	}
}

// land from falling in  a standing position
state LAND_IMPACT_HARD
{
	entrycommands
	{
		movementstealth "0.25"
		moveposflags "standing"
	}
	legs
	{
		mp40_land_hard				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_land_hard				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_land_hard			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_land_hard			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_land_hard			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_land_hard			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_land_hard	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_land_hard			: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_land_hard				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_land_hard			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_land_hard				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_land_hard				: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_land_hard			: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_land_hard			: default
	}

	states
	{
		STAND 			: ANIMDONE_LEGS CHECK_HEIGHT "stand"
		CROUCH_IDLE		: ANIMDONE_LEGS
	}
}

state FALL_DUCKED
{
	entrycommands
	{
		modheight "duck"
		movementstealth "0.75"
		moveposflags "offground" "falling"
	}
	legs
	{
		mp40_fall				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_fall				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_fall			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_fall			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_fall			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_fall			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_fall	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_fall				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_fall				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_fall			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_fall				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_fall					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_fall				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_fall			: default
	}
	
	states
	{
		LAND_DUCKED			: ONGROUND
//		FALL				: !CROUCH DOWN_VELOCITY "100" CHECK_HEIGHT "stand"

//		FALL				: +CROUCH CHECK_HEIGHT "stand"
//		FALL				: +JUMP CHECK_HEIGHT "stand"
	}
}

state FALL_DUCKED_WANT_STAND
{
	entrycommands
	{
		modheight "duck"
		movementstealth "0.75"
		moveposflags "offground" "falling"
	}
	legs
	{
		mp40_fall				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_fall				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_fall			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_fall			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_fall			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_fall			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_fall	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_fall				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_fall				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_fall			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_fall				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_fall					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_fall				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_fall			: default
	}
	
	states
	{
//		FALL				: CHECK_HEIGHT "stand"
//		FALL				: +JUMP CHECK_HEIGHT "stand"
		FALL_DUCKED			: +CROUCH
	
		LAND				: ONGROUND CHECK_HEIGHT "stand"
		LAND_DUCKED			: ONGROUND
	}
}

state LAND_DUCKED
{
	entrycommands
	{
		movementstealth "0.5"
		moveposflags "crouching"
	}
	states
	{
		STAND				: HARD_IMPACT !CROUCH CHECK_HEIGHT "stand"
		CROUCH_IDLE			: default
	}
}


////////////////////////////////////////////////////////////////
//
// JUMPING
//
////////////////////////////////////////////////////////////////

state JUMP_STANDING
{
	entrycommands
	{
		movementstealth "0.3"
		moveposflags "crouching"
//		modheight "duck"
		modheight "jumpstart"
		commanddelay 0.05 jump 56
	}
	legs
	{
		mp40_jump_takeoff				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_jump_takeoff				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_jump_takeoff			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_jump_takeoff			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_jump_takeoff			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_jump_takeoff			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_jump_takeoff	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_jump_takeoff				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_jump_takeoff				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_jump_takeoff			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_jump_takeoff				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_jump_takeoff					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_jump_takeoff				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_jump_takeoff			: default
	}
	
	states
	{
//		FALL_DUCKED				: ANIMDONE_LEGS CROUCH
//		FALL					: ANIMDONE_LEGS CHECK_HEIGHT "stand"
		FALL_DUCKED_WANT_STAND	: ANIMDONE_LEGS !DUCKED_VIEW_IN_WATER
		FALL					: ANIMDONE_LEGS
	}
}

state JUMP_FORWARD_RUN
{
	entrycommands
	{
		movementstealth "0.2"
		moveposflags "crouching" "running"
//		modheight "duck"
		modheight "jumpstart"
		commanddelay 0.05 jump 56
	}
	legs
	{
		mp40_jump_run_takeoff				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_jump_run_takeoff				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_jump_run_takeoff			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_jump_run_takeoff			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_jump_run_takeoff			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_jump_run_takeoff			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_jump_run_takeoff	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_jump_run_takeoff				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_jump_run_takeoff				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_jump_run_takeoff			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_jump_run_takeoff				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_jump_run_takeoff					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_jump_run_takeoff				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		unarmed_jump_run_takeoff			: default
	}
	
	states
	{
//		FALL_DUCKED				: ANIMDONE_LEGS CROUCH
//		FALL					: ANIMDONE_LEGS CHECK_HEIGHT "stand"
		FALL_DUCKED_WANT_STAND	: ANIMDONE_LEGS !DUCKED_VIEW_IN_WATER
		FALL					: ANIMDONE_LEGS
	}
}

////////////////////////////////////////////////////////////////
//
// VEHICLES
//
////////////////////////////////////////////////////////////////

state VEHICLE_START
{
	legs
	{
		unarmed_idle : default
	}
	
	states
	{
		VEHICLE_USING			: ANIMDONE_LEGS
	}
}

state VEHICLE_USING
{
	legs
	{
		unarmed_idle : default
	}
	
	states
	{
		STAND : !IS_USING_VEHICLE
	}
}

// for when using a turret on a vehicle

state VEHICLE_TURRET_START
{
	legs
	{
		unarmed_idle : default
	}
	
	states
	{
		VEHICLE_TURRET_USING	: ANIMDONE_LEGS
	}
}

state VEHICLE_TURRET_USING
{
	legs
	{
		// HZM coop [215] - real manning pose (was unarmed_idle: guy just standing there).
		// MG42_high_* = standing hands-on-grips; fire row keys off the actual trigger.
		coop_turret_stand_fire	: ATTACK_PRIMARY_BUTTON
		coop_turret_stand_idle	: default
	}
	
	states
	{
		STAND		: !IS_USING_VEHICLE
		STAND		: !IS_USING_TURRET
	}
}

////////////////////////////////////////////////////////////////
//
// TURRETS
//
////////////////////////////////////////////////////////////////

state TURRET_START
{
	legs
	{
		unarmed_idle : TURRET_TYPE "MG42"
		unarmed_idle : default
	}

	states
	{
		TURRET_USING			: ANIMDONE_LEGS
	}
}

state TURRET_USING
{
	legs
	{
		// HZM coop [215] - manning pose for ground turrets (MG42 nests) too
		// HZM coop [bug-3658] a LOW gun (one an AI gunner would crouch at, under 55 u over his feet): he
		// crouches behind it. The engine sets the crouched hull / view height and the seat (Player::EnterTurret).
		// On a ground turret the body is the TORSO state's (player_Torso.st TURRET_IDLE, movetype anim) and this
		// legs state is not evaluated; the rows are here for the day it is.
		coop_turret_crouch_fire	: COOP_TURRET_LOW ATTACK_PRIMARY_BUTTON
		coop_turret_crouch_idle	: COOP_TURRET_LOW
		coop_turret_stand_fire	: ATTACK_PRIMARY_BUTTON
		coop_turret_stand_idle	: default
	}

	states
	{
		STAND : !IS_USING_TURRET
	}
}

// HZM coop [216] - the coop manning pose (jeep .30cal / MG42 nests). Entered on the raw
// m_pTurret condition so it works regardless of carried weapons (bug-309).
state COOP_TURRET_MAN
{
	legs
	{
		// HZM coop [bug-3658] a LOW gun (one an AI gunner would crouch at, under 55 u over his feet): he
		// crouches behind it. The engine sets the crouched hull / view height and the seat (Player::EnterTurret).
		// On a ground turret the body is the TORSO state's (player_Torso.st TURRET_IDLE, movetype anim) and this
		// legs state is not evaluated; the rows are here for the day it is.
		coop_turret_crouch_fire	: COOP_TURRET_LOW ATTACK_PRIMARY_BUTTON
		coop_turret_crouch_idle	: COOP_TURRET_LOW
		coop_turret_stand_fire	: ATTACK_PRIMARY_BUTTON
		coop_turret_stand_idle	: default
	}

	states
	{
		STAND : !COOP_ON_TURRET
	}
}

// HZM coop [221] - FORCED variant for script-seated vehicle gunners (m1l3a/m1l3b jeep .30cal):
// the seat attach leaves ALL player-side turret signals bare (bug-309 paradox), so the map
// script forcelegsstate's in and out itself (DBNO/emote recipe). NO condition exits on purpose
// - the empty states block is the DBNO_BLEEDOUT precedent. The ATTACK row still animates fire.
state COOP_TURRET_MAN_F
{
	legs
	{
		coop_turret_stand_fire	: ATTACK_PRIMARY_BUTTON
		coop_turret_stand_idle	: default
	}

	states
	{
	}
}


////////////////////////////////////////////////////////////////
//
// HZM coop - EMOTES [211]
//
// Reachable ONLY via forcelegsstate (coop_mod/player.scr::playerEmote, name-append
// bus indices 23-25) - no entry edges anywhere, so STAND stays untouched. The anims
// are the model-selection-screen idles every player TIK already aliases
// (models/player/base/anims_shared.txt). Full-body legs anim owns every bone while
// torso STAND action is none. Movement / jump / crouch / fire / ADS / weapon switch
// cancel via the exits below; death force-jumps to KILLED regardless of state.
// (research: _research/player_actor_anims.md - a bad .st ERR_DROPs the server,
// boot-test after ANY edit here.)
//
////////////////////////////////////////////////////////////////

state EMOTE_SALUTE
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_emote_salute : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
		STAND : -HAS_WEAPON
	}
}

// HZM coop [user 07-09] - TEAM REVIVE: the reviver kneels over a downed teammate while holding
// [USE]. Forced by dbno.scr::dbno_teamrevive_monitor; loops the pre-staged coop_dbno_medic kneel
// (self : ANIMDONE_LEGS = loop, same recipe as COOP_ANIMTEST2). Script forces STAND when the
// channel ends / cancels; moving or firing also cancels via the exits below.
state REVIVE_MEDIC
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_revive_kneel : default
	}

	states
	{
		REVIVE_MEDIC : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
		STAND : -HAS_WEAPON
	}
}

// HZM coop [230] - ANIM TEST bay: plays the retargeted CoD2 sprint loop (coop_test_sprint alias)
// on the spot for eyeball QA. Trigger: console `append name ,t1x` (bus 27). Loops until any
// movement/action input, same cancel recipe as the looping emotes. PRIVATE EXPERIMENT.
// HZM coop [231] - sprint-candidate test bay 2 (coop_sprint_rifle_a)
state COOP_ANIMTEST2
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_sprint_rifle_a : default
	}

	states
	{
		COOP_ANIMTEST2 : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
		STAND : -HAS_WEAPON
	}
}

// HZM coop [231] - sprint-candidate test bay 3 (coop_sprint_rifle_b)
state COOP_ANIMTEST3
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_sprint_rifle_b : default
	}

	states
	{
		COOP_ANIMTEST3 : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
		STAND : -HAS_WEAPON
	}
}

// HZM coop [231] - sprint-candidate test bay 4 (coop_sprint_rifle_c)
state COOP_ANIMTEST4
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_sprint_rifle_c : default
	}

	states
	{
		COOP_ANIMTEST4 : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
		STAND : -HAS_WEAPON
	}
}

state COOP_ANIMTEST
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_test_sprint : default
	}

	states
	{
		COOP_ANIMTEST : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
		STAND : -HAS_WEAPON
	}
}

state EMOTE_ATEASE
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_emote_atease : default
	}

	states
	{
		EMOTE_ATEASE : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
		STAND : -HAS_WEAPON
	}
}

state EMOTE_STRETCH
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_emote_stretch : default
	}

	states
	{
		EMOTE_STRETCH : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
		STAND : -HAS_WEAPON
	}
}

////////////////////////////////////////////////////////////////
//
// GENERATED by docs/tools/gen_emotes.py BEGIN - DO NOT EDIT BY HAND
// The Tab wheel's EMOTES page (coop_mod/emotes.scr). Reachable ONLY via forcelegsstate - no entry edge
// anywhere, so STAND is untouched. emotes.scr slings the weapon first (safeholster 1), so the torso
// STAND state (action none) takes the full-body clip from these legs and the hands are free. Every
// input exit returns to STAND; a one-shot clip also ends itself on ANIMDONE_LEGS. A looping clip never
// fires ANIMDONE (TRAPS T16) - the script ends it at its cap. A bad .st ERR_DROPs the server: boot-test.

state EMOTE_W_SALUTE
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_emote_salute : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_WAVE
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_emote_wave : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_ATEASE
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_act_atease : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_POINT
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_emote_point : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_CHAT
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_act_talk1 : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_HALT
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_emote_halt : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_LOOKOUT
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_act_lookaround : default
	}

	states
	{
		EMOTE_W_LOOKOUT : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_HOLDSALUTE
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_act_salute_hold : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_SMOKE
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_act_smoke_stand : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_HIPS
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_pose_g100 : default
	}

	states
	{
		EMOTE_W_HIPS : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_KNEEL
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_act_kneel : default
	}

	states
	{
		EMOTE_W_KNEEL : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_OBSERVE
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_act_watch : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_SCRATCH
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_act_scratch : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_CROUCH
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_act_crouch : default
	}

	states
	{
		EMOTE_W_CROUCH : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_LIGHTUP
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_act_smoke_light : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_RESTKNEE
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_act_kneel2 : default
	}

	states
	{
		EMOTE_W_RESTKNEE : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_HANDSUP
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_act_surrender : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_PUSHUPS
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_act_pushups : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_JACKS
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_act_jacks : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_STRETCH
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_emote_stretch : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_CLEANBOOTS
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_act_cleanshoes : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

state EMOTE_W_LEAN
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_act_lean : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		STAND : COOP_PRONE
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
	}
}

// GENERATED by docs/tools/gen_emotes.py END
// HZM coop LOBBY idle - MP skin-select mimic
//
// One self-cycling state that plays the weight-pooled coop_lobbyselect idle set (allied + axis
// selection anims), the same mechanism the multiplayer skin-select screen uses. Engine forces
// torso=STAND (action none) so each full-body legs clip owns the skeleton.
//
////////////////////////////////////////////////////////////////

// The single lobby idle state. Its legs anim is the weight-POOLED name 'coop_lobbyselect' - each time
// this state is (re)entered the anim system resolves it to a fresh weighted-random variation, and the
// only exit is ANIMDONE_LEGS which re-enters THIS state, so it endlessly cycles the pool, blending at
// each anim boundary. That is a 1:1 copy of how americanselectionidle/germanselectionidle drive the MP
// skin-select models. No movement/weapon exits: the lobby player is freezecontrol-locked (no input) and
// the rifle is slung stable, so nothing should fire them - dropping them guarantees the cycle never
// breaks (this is what makes it robust WITHOUT the FL_IMMOBILE freeze, which would stop the cycling).
state EMOTE_LOBBY_SELECT
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_pose_g100 : default
	}

	states
	{
		EMOTE_LOBBY_SELECT : ANIMDONE_LEGS
	}
}


// HZM coop [heal 2026-12-25] the helper gets up as the man he treated does. Forced by dbno.scr when the revive lands, and only
// while his legs are still in REVIVE_MEDIC. Any move, jump, shot or aim leaves it through the normal blend.
state REVIVE_MEDIC_UP
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_revive_up : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		FALL : FALLING
		STAND : ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : COOP_ADS
		STAND : +HAS_WEAPON
		STAND : -HAS_WEAPON
	}
}

////////////////////////////////////////////////////////////////
//
// HZM coop - SPRINT [212]
//
// Entered from RUN_FORWARD while the engine sprint state is active (COOP_SPRINTING =
// m_bCoopSprinting from TickSprint). One-handed classes play the AI sprint cycle (alert_sprint.skc,
// aliased coop_sprint_forward in models/player/base/anims_shared.txt). Falls back to
// RUN_FORWARD the moment sprint ends; jump/crouch/fall/stop exit like the run state.
//
////////////////////////////////////////////////////////////////

state SPRINT_FORWARD
{
	entrycommands
	{
		movementstealth "0.25"
		moveposflags "standing" "running"
	}

	legs
	{
		// HZM coop [sprint 2026-12-25] one sprint per weapon; replaces the shared Omaha charge [2026-08-18] for guns.
		// The mine detectors (class grenade), binoculars, papers and empty hands keep the clip they had.
		coop_sprint_forward : IS_WEAPON_ACTIVE "mainhand" "Minedetector"
		coop_sprint_forward : IS_WEAPON_ACTIVE "mainhand" "Minensuchgerat"
		coop_sprint_mp44 : IS_WEAPON_ACTIVE "mainhand" "StG 44"
		coop_sprint_mp40 : IS_WEAPON_ACTIVE "mainhand" "MP40"
		coop_sprint_shotgun : IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		coop_sprint_bazooka : IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		coop_sprint_panzerschreck : IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		coop_sprint_panzerfaust : IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		coop_sprint_piat : IS_WEAPON_ACTIVE "mainhand" "PIAT"
		coop_sprint_pistol : IS_WEAPONCLASS_ACTIVE "mainhand" "pistol"
		coop_sprint_grenade : IS_WEAPONCLASS_ACTIVE "mainhand" "grenade"
		coop_sprint_rifle : IS_WEAPONCLASS_ACTIVE "mainhand" "rifle"
		coop_sprint_smg : IS_WEAPONCLASS_ACTIVE "mainhand" "smg"
		coop_sprint_mg : IS_WEAPONCLASS_ACTIVE "mainhand" "mg"
		coop_sprint_rifle : IS_WEAPONCLASS_ACTIVE "mainhand" "heavy"
		coop_sprint_2h : default
	}

	states
	{
		// exit the INSTANT sprint ends - checked before everything else. No ANIMDONE
		// self-transition: alert_sprint.skc is a looping anim (re-entry is a stick hazard).
		RUN_FORWARD : !COOP_SPRINTING

		// the clip belongs to the weapon now: a change on the run picks the new one, as in RUN_FORWARD
		SPRINT_FORWARD : +HAS_WEAPON
		SPRINT_FORWARD : -HAS_WEAPON

		FALL : FALLING

		CROUCH_IDLE : ONGROUND +CROUCH !DUCKED_VIEW_IN_WATER
		CROUCH_DENIED : ONGROUND +CROUCH DUCKED_VIEW_IN_WATER

		STAND : !HAS_VELOCITY
		STAND : BLOCKED "2"

		JUMP_FORWARD_RUN : +JUMP ONGROUND !DUCKED_VIEW_IN_WATER
	}
}


////////////////////////////////////////////////////////////////
//
// HZM coop - DBNO CINEMATICS [213]
//
// Reachable ONLY via forcelegsstate from coop_mod/dbno.scr (no entry edges - the DBNO
// system owns entry/exit; KILLED force-overrides everything). Uses the engine's own
// major-pain collapse/crawl/death sequence + a ground writhe idle. Full-body anims:
// torso stays in STAND (action none) so the legs channel owns every bone.
//
////////////////////////////////////////////////////////////////

// HZM coop [t1l1 night drop 2026-12-13] hanging under a canopy, hands on the risers: hang / look down / hang / look round.
// Entered and left only by script (forcelegsstate), torso STAND; no movement edge, so steering keys never break the pose.
state COOP_PARA
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_para_hang : default
	}

	states
	{
		COOP_PARA_DOWN : ANIMDONE_LEGS
	}
}

state COOP_PARA_DOWN
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_para_lookdown : default
	}

	states
	{
		COOP_PARA_B : ANIMDONE_LEGS
	}
}

state COOP_PARA_B
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_para_hang : default
	}

	states
	{
		COOP_PARA_LR : ANIMDONE_LEGS
	}
}

state COOP_PARA_LR
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_para_looklr : default
	}

	states
	{
		COOP_PARA : ANIMDONE_LEGS
	}
}

state DBNO_COLLAPSE
{
	entrycommands
	{
		moveposflags "crouching"
	}

	legs
	{
		coop_dbno_fall : default
	}

	states
	{
		DBNO_IDLE : ANIMDONE_LEGS
	}
}

//[downed 2026-12-25] A DOWNED PLAYER ON HIS BACK AND ON HIS BELLY. COOP_DOWNED (coop_setdbno, dbno.scr) picks this set; the PvP
// revive (mp_dbno.scr) does not set it and keeps DBNO_IDLE <-> DBNO_CRAWL as before.
// Back: IDLE (writhes), AIM (pistol up: COOP_DOWNED_ARMED = fired, aimed or reloaded in the last 1.5 s), SCOOT (backward).
// Forward or sideways: OVER -> DRAG, and he stays on his BELLY when he stops, so tapping the key does not roll him to and fro.
// ROLLBACK when he goes backward or has to be on his back (COOP_DOWNED_ONBACK: he is being revived, or loads a revolver).
// All of them keep moveposflags "crouching": that is what sets his speed and his height, and neither changes here.
state DBNO_IDLE
{
	entrycommands
	{
		moveposflags "crouching"
	}

	legs
	{
		coop_dbno_idle : default
	}

	states
	{
		DBNO_SCOOT : COOP_DOWNED BACKWARD HAS_VELOCITY
		DBNO_SCOOT : COOP_DOWNED_ONBACK HAS_VELOCITY
		DBNO_OVER : COOP_DOWNED FORWARD HAS_VELOCITY
		DBNO_OVER : COOP_DOWNED STRAFE_LEFT HAS_VELOCITY
		DBNO_OVER : COOP_DOWNED STRAFE_RIGHT HAS_VELOCITY
		DBNO_AIM : COOP_DOWNED_ARMED

		DBNO_CRAWL : FORWARD HAS_VELOCITY
		DBNO_CRAWL : BACKWARD HAS_VELOCITY
		DBNO_CRAWL : STRAFE_LEFT HAS_VELOCITY
		DBNO_CRAWL : STRAFE_RIGHT HAS_VELOCITY

		DBNO_IDLE : ANIMDONE_LEGS
	}
}

state DBNO_AIM
{
	entrycommands
	{
		moveposflags "crouching"
	}

	legs
	{
		coop_dbno_aim : default
	}

	states
	{
		DBNO_SCOOT : COOP_DOWNED BACKWARD HAS_VELOCITY
		DBNO_SCOOT : COOP_DOWNED_ONBACK HAS_VELOCITY
		DBNO_OVER : COOP_DOWNED FORWARD HAS_VELOCITY
		DBNO_OVER : COOP_DOWNED STRAFE_LEFT HAS_VELOCITY
		DBNO_OVER : COOP_DOWNED STRAFE_RIGHT HAS_VELOCITY
		DBNO_IDLE : !COOP_DOWNED_ARMED

		DBNO_AIM : ANIMDONE_LEGS
	}
}

state DBNO_OVER
{
	entrycommands
	{
		moveposflags "crouching"
	}

	legs
	{
		coop_dbno_over : default
	}

	states
	{
		DBNO_IDLE : !COOP_DOWNED
		DBNO_ROLLBACK : ANIMDONE_LEGS COOP_DOWNED_ONBACK
		DBNO_ROLLBACK : ANIMDONE_LEGS BACKWARD HAS_VELOCITY
		DBNO_DRAG : ANIMDONE_LEGS HAS_VELOCITY
		DBNO_BELLY : ANIMDONE_LEGS
	}
}

state DBNO_DRAG
{
	entrycommands
	{
		moveposflags "crouching"
	}

	legs
	{
		coop_dbno_drag : default
	}

	states
	{
		DBNO_IDLE : !COOP_DOWNED
		DBNO_ROLLBACK : COOP_DOWNED_ONBACK
		DBNO_ROLLBACK : BACKWARD HAS_VELOCITY
		DBNO_BELLY : !HAS_VELOCITY

		DBNO_DRAG : ANIMDONE_LEGS
	}
}

state DBNO_BELLY
{
	entrycommands
	{
		moveposflags "crouching"
	}

	legs
	{
		coop_dbno_belly : default
	}

	states
	{
		DBNO_IDLE : !COOP_DOWNED
		DBNO_ROLLBACK : COOP_DOWNED_ONBACK
		DBNO_ROLLBACK : BACKWARD HAS_VELOCITY
		DBNO_DRAG : HAS_VELOCITY

		DBNO_BELLY : ANIMDONE_LEGS
	}
}

state DBNO_ROLLBACK
{
	entrycommands
	{
		moveposflags "crouching"
	}

	legs
	{
		coop_dbno_rollback : default
	}

	states
	{
		DBNO_IDLE : !COOP_DOWNED
		DBNO_SCOOT : ANIMDONE_LEGS BACKWARD HAS_VELOCITY
		DBNO_AIM : ANIMDONE_LEGS COOP_DOWNED_ARMED
		DBNO_IDLE : ANIMDONE_LEGS
	}
}

state DBNO_SCOOT
{
	entrycommands
	{
		moveposflags "crouching"
	}

	legs
	{
		coop_dbno_scoot : default
	}

	states
	{
		DBNO_IDLE : !COOP_DOWNED
		DBNO_AIM : !HAS_VELOCITY COOP_DOWNED_ARMED
		DBNO_IDLE : !HAS_VELOCITY
		DBNO_OVER : FORWARD !COOP_DOWNED_ONBACK
		DBNO_OVER : STRAFE_LEFT !BACKWARD !COOP_DOWNED_ONBACK
		DBNO_OVER : STRAFE_RIGHT !BACKWARD !COOP_DOWNED_ONBACK

		DBNO_SCOOT : ANIMDONE_LEGS
	}
}

state DBNO_CRAWL
{
	entrycommands
	{
		moveposflags "crouching"
	}

	legs
	{
		coop_dbno_crawl : default
	}

	states
	{
		DBNO_IDLE : !HAS_VELOCITY

		DBNO_CRAWL : ANIMDONE_LEGS
	}
}

state DBNO_BLEEDOUT
{
	entrycommands
	{
		moveposflags "crouching"
	}

	legs
	{
		coop_dbno_bleedout : default
	}

	states
	{
	}
}

// [downed 2026-12-25] the end on his belly: he lies still, no way out but the respawn or a forced state (dbno.scr::dbno_slump)
state DBNO_BELLY_LAST
{
	entrycommands
	{
		moveposflags "crouching"
	}

	legs
	{
		coop_dbno_belly : default
	}

	states
	{
	}
}

state DBNO_MEDIC
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_dbno_medic : default
	}

	states
	{
		STAND : FORWARD
		STAND : BACKWARD
		STAND : STRAFE_LEFT
		STAND : STRAFE_RIGHT
		STAND : +JUMP
		STAND : +CROUCH
		FALL : FALLING
		STAND : +ATTACK_PRIMARY_BUTTON
		STAND : +ATTACK_SECONDARY_BUTTON
		STAND : +HAS_WEAPON
		STAND : -HAS_WEAPON

		DBNO_MEDIC : ANIMDONE_LEGS
	}
}


////////////////////////////////////////////////////////////////
//
// HZM coop - TAKE COVER [214]
//
// Entered from STAND / CROUCH_IDLE on the engine cover conditions (COOP_COVER =
// standing back-to-wall valid, COOP_COVER_LOW = crouch-height obstacle ahead;
// both computed per frame in Player::TickCoopCover, which also CLEARS the
// request on movement/jump/death/mount - so the "!" exits below restore the
// default states the same frame anything invalidates the pose). Full-body AI
// cornering anims own every bone while the torso sits in COVER_TORSO (action
// none, coop_mod/player_Torso.st).
//
// BLIND FIRE: COOP_BLINDFIRE (covered + fire held + gun-class weapon) routes to
// the COVER_*_FIRE states. Their aliases carry the vanilla AI "N fire" server
// frame commands (models/player/base/anims_shared.txt) - the anim itself pulls
// the trigger, exactly like the stock 3rd-person *_fire action anims. The fire
// states MUST ping-pong back to the hold state on ANIMDONE_LEGS: a
// self-transition would early-return in SetPartAnim (same anim) and stick on
// the last frame with no restart and no further fire commands.
//
////////////////////////////////////////////////////////////////

state COVER_WALL
{
	entrycommands
	{
		modheight "stand"
		movementstealth "1.0"
		moveposflags "standing"
	}

	legs
	{
		// [cover v3] the hold faces the OPEN side: the AI cornering set has both hands-free holds
		// [bug-14775] a hold for every class (the rifle clip used to stand for all of them)
		coop_cover_wall_rifle_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		coop_cover_wall_rifle	: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		coop_cover_wall_rifle_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "Shotgun (Double Barrel)"
		coop_cover_wall_rifle	: IS_WEAPON_ACTIVE "mainhand" "Shotgun (Double Barrel)"
		coop_cover_wall_rifle_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "Gewehrgranate"
		coop_cover_wall_rifle	: IS_WEAPON_ACTIVE "mainhand" "Gewehrgranate"
		coop_cover_wall_heavy_r	: COOP_COVER_OPENRIGHT IS_WEAPONCLASS_ACTIVE "mainhand" "heavy"
		coop_cover_wall_heavy	: IS_WEAPONCLASS_ACTIVE "mainhand" "heavy"
		coop_cover_wall_mglow_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "Portable MG42"
		coop_cover_wall_mglow	: IS_WEAPON_ACTIVE "mainhand" "Portable MG42"
		coop_cover_wall_mglow_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "MG42"
		coop_cover_wall_mglow	: IS_WEAPON_ACTIVE "mainhand" "MG42"
		coop_cover_wall_cal30_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "M1919 30cal"
		coop_cover_wall_cal30	: IS_WEAPON_ACTIVE "mainhand" "M1919 30cal"
		coop_cover_wall_smg_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "Thompson (M3 Grease Gun)"
		coop_cover_wall_smg	: IS_WEAPON_ACTIVE "mainhand" "Thompson (M3 Grease Gun)"
		coop_cover_wall_rifle_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "M1 Garand (Pacific)"
		coop_cover_wall_rifle	: IS_WEAPON_ACTIVE "mainhand" "M1 Garand (Pacific)"
		coop_cover_wall_garand_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "M1 Garand"
		coop_cover_wall_garand	: IS_WEAPON_ACTIVE "mainhand" "M1 Garand"
		coop_cover_wall_thompson_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "Thompson"
		coop_cover_wall_thompson	: IS_WEAPON_ACTIVE "mainhand" "Thompson"
		coop_cover_wall_thompson_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "Thompson 50rd"
		coop_cover_wall_thompson	: IS_WEAPON_ACTIVE "mainhand" "Thompson 50rd"
		coop_cover_wall_thompson_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "PPSH SMG"
		coop_cover_wall_thompson	: IS_WEAPON_ACTIVE "mainhand" "PPSH SMG"
		coop_cover_wall_thompson_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "Sten Mark II"
		coop_cover_wall_thompson	: IS_WEAPON_ACTIVE "mainhand" "Sten Mark II"
		coop_cover_wall_thompson_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "MP28"
		coop_cover_wall_thompson	: IS_WEAPON_ACTIVE "mainhand" "MP28"
		coop_cover_wall_thompson_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "Type 100 SMG"
		coop_cover_wall_thompson	: IS_WEAPON_ACTIVE "mainhand" "Type 100 SMG"
		coop_cover_wall_thompson_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "MP40 (MP18)"
		coop_cover_wall_thompson	: IS_WEAPON_ACTIVE "mainhand" "MP40 (MP18)"
		coop_cover_wall_mg_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "StG 44"
		coop_cover_wall_mg	: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		coop_cover_wall_mg_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "StG44 Scoped"
		coop_cover_wall_mg	: IS_WEAPON_ACTIVE "mainhand" "StG44 Scoped"
		coop_cover_wall_rifle_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "FG 42"
		coop_cover_wall_rifle	: IS_WEAPON_ACTIVE "mainhand" "FG 42"
		coop_cover_wall_rifle_r	: COOP_COVER_OPENRIGHT IS_WEAPON_ACTIVE "mainhand" "FG 42 Irons"
		coop_cover_wall_rifle	: IS_WEAPON_ACTIVE "mainhand" "FG 42 Irons"
		coop_cover_wall_bar_r	: COOP_COVER_OPENRIGHT IS_WEAPONCLASS_ACTIVE "mainhand" "mg"
		coop_cover_wall_bar	: IS_WEAPONCLASS_ACTIVE "mainhand" "mg"
		coop_cover_wall_smg_r	: COOP_COVER_OPENRIGHT IS_WEAPONCLASS_ACTIVE "mainhand" "smg"
		coop_cover_wall_smg	: IS_WEAPONCLASS_ACTIVE "mainhand" "smg"
		coop_cover_wall_rifle_r	: COOP_COVER_OPENRIGHT IS_WEAPONCLASS_ACTIVE "mainhand" "rifle"
		coop_cover_wall_rifle	: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle"
		coop_cover_wall_pistol_r	: COOP_COVER_OPENRIGHT IS_WEAPONCLASS_ACTIVE "mainhand" "pistol"
		coop_cover_wall_pistol	: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol"
		coop_cover_wall_empty_r	: COOP_COVER_OPENRIGHT
		coop_cover_wall_empty	: default
	}

	states
	{
		COVER_WALL_THROW : COOP_COVER_THROW // [coverlook2] a grenade thrown from cover
		COVER_WALL_FIRE : COOP_BLINDFIRE

		// [cover v3] aiming = a plain standing aim, popped out past the corner by pmove
		STAND : COOP_COVER_PEEK

		// [cover v3] sliding along the wall, back to it
		COVER_WALL_MOVE_L : COOP_COVER_MOVE_LEFT
		COVER_WALL_MOVE_R : COOP_COVER_MOVE_RIGHT

		STAND : !COOP_COVER

		FALL : FALLING
	}
}

// HZM coop [cover v3, user 2026-11-01] SLIDING ALONG A WALL, back to it. The body faces OUT of the wall
// (Player::CoopCoverBodyYaw), so a slide to the body's left is a side-step left - the stand walk_left
// set reads right with the back on the wall. Body-relative conditions: the view-relative STRAFE_* say
// nothing here, the body is not facing the view.
state COVER_WALL_MOVE_L
{
	entrycommands
	{
		modheight "stand"
		movementstealth "1.0"
		moveposflags "standing" "walking"
	}

	legs
	{
		mp40_stand_walk_left		: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_stand_walk_left		: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_stand_walk_left		: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_stand_walk_left		: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_stand_walk_left		: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_stand_walk_left		: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_stand_walk_left		: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_stand_walk_left		: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol"
		rifle_stand_walk_left		: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle"
		grenade_stand_walk_left		: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade"
		smg_stand_walk_left		: IS_WEAPONCLASS_ACTIVE "mainhand" "smg"
		mg_stand_walk_left		: IS_WEAPONCLASS_ACTIVE "mainhand" "mg"
		unarmed_stand_walk_left		: default
	}

	states
	{
		STAND : !COOP_COVER
		STAND : COOP_COVER_PEEK
		COVER_WALL_FIRE : COOP_BLINDFIRE
		COVER_WALL : !COOP_COVER_MOVE_LEFT
		FALL : FALLING
	}
}

state COVER_WALL_MOVE_R
{
	entrycommands
	{
		modheight "stand"
		movementstealth "1.0"
		moveposflags "standing" "walking"
	}

	legs
	{
		mp40_stand_walk_right		: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_stand_walk_right		: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_stand_walk_right		: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_stand_walk_right		: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_stand_walk_right		: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_stand_walk_right		: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_stand_walk_right		: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_stand_walk_right		: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol"
		rifle_stand_walk_right		: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle"
		grenade_stand_walk_right		: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade"
		smg_stand_walk_right		: IS_WEAPONCLASS_ACTIVE "mainhand" "smg"
		mg_stand_walk_right		: IS_WEAPONCLASS_ACTIVE "mainhand" "mg"
		unarmed_stand_walk_right		: default
	}

	states
	{
		STAND : !COOP_COVER
		STAND : COOP_COVER_PEEK
		COVER_WALL_FIRE : COOP_BLINDFIRE
		COVER_WALL : !COOP_COVER_MOVE_RIGHT
		FALL : FALLING
	}
}

////////////////////////////////////////////////////////////////
// HZM coop [coverlook2, user v1.10.63] THROW FROM COVER. COOP_COVER_THROW = a grenade throw was asked for in cover
// (quick grenade, or fire with a grenade in hand). At a wall edge the AI corner throw leans round the open side; mid-
// wall the overhand throw goes out from the wall; low cover (COVER_LOW_THROW) turns to face the cover and throws over
// the top. The engine (Player::TickCoopCoverThrow) releases the grenade from the hand at its peak and clears the
// request, so ANIMDONE returns to the hold (the request is gone by then - no re-entry loop).
////////////////////////////////////////////////////////////////
state COVER_WALL_THROW
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_cover_throw_r	: COOP_COVER_ATEDGE COOP_COVER_OPENRIGHT
		coop_cover_throw_l	: COOP_COVER_ATEDGE
		coop_cover_throw_mid	: default
	}

	states
	{
		STAND : !COOP_COVER
		COVER_WALL : ANIMDONE_LEGS
		FALL : FALLING
	}
}

state COVER_LOW_THROW
{
	entrycommands
	{
		modheight "duck"
		moveposflags "crouching"
	}

	legs
	{
		coop_cover_throw_low : default
	}

	states
	{
		CROUCH_IDLE : !COOP_COVER_LOW
		COVER_LOW : ANIMDONE_LEGS
		FALL_DUCKED : FALLING
	}
}

state COVER_WALL_FIRE
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		// HZM coop [215] - spray around the DETECTED corner (side probe in TickCoopCover)
		// [216] overhead spray for RIGHT corners: the mp44 right-corner anim shoots with the
		// LEFT hand while the gun stays on tag_weapon_right = rifle at the ceiling (bug-310)
		// [cover v3] the ROUNDS no longer follow the anim: Weapon::Shoot bends them into the open
		// sector from the corner (BG_CoopBlindfireAim). The anim is the look, not the aim.
		// [cover v3, user 2026-11-02] right corners use the real right-corner clip: the engine moves the gun
		// to the LEFT hand for it (Player::CoopCoverOffhandTick), as the AI TIKI does. Bodies without
		// tag_weapon_left keep the overhead crate spray.
		coop_blindfire_wall_r	: COOP_COVER_OPENRIGHT COOP_COVER_BFOFFHAND
		coop_blindfire_low	: COOP_COVER_OPENRIGHT
		coop_blindfire_wall	: default
	}

	states
	{
		// pose dropped mid-burst (moved / killed the request) - bail immediately
		STAND : !COOP_COVER

		// burst finished - back to the hold; it re-dispatches here while fire stays held
		COVER_WALL : ANIMDONE_LEGS

		FALL : FALLING
	}
}

state COVER_LOW
{
	entrycommands
	{
		modheight "duck"
		movementstealth "1.25"
		moveposflags "crouching"
	}

	legs
	{
		coop_cover_low : default
	}

	states
	{
		// HZM coop [223] - RMB peek from LOW cover RISES to a standing hold so you can actually
		// shoot over the obstacle (user: "increase their height when you aim over shoulder").
		// Must sit above the blindfire row: while peeked, fire is AIMED (torso dispatch).
		COVER_LOW_PEEK : COOP_COVER_PEEK

		COVER_LOW_THROW : COOP_COVER_THROW // [coverlook2] over the top

		COVER_LOW_FIRE : COOP_BLINDFIRE

		// [cover v3] sliding along the obstacle, still tucked
		COVER_LOW_MOVE_L : COOP_COVER_MOVE_LEFT
		COVER_LOW_MOVE_R : COOP_COVER_MOVE_RIGHT

		// drop out still crouched - CROUCH_IDLE owns stand-up from there
		CROUCH_IDLE : !COOP_COVER_LOW

		FALL_DUCKED : FALLING
	}
}

// HZM coop [cover v3, user 2026-11-01] SLIDING ALONG LOW COVER, facing it, crouched.
state COVER_LOW_MOVE_L
{
	entrycommands
	{
		modheight "duck"
		movementstealth "1.25"
		moveposflags "crouching" "walking"
	}

	legs
	{
		mp40_crouch_walk_left		: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_crouch_walk_left		: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_crouch_walk_left		: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_crouch_walk_left		: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_crouch_walk_left		: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_crouch_walk_left		: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_crouch_walk_left		: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_crouch_walk_left		: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol"
		rifle_crouch_walk_left		: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle"
		grenade_crouch_walk_left		: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade"
		smg_crouch_walk_left		: IS_WEAPONCLASS_ACTIVE "mainhand" "smg"
		mg_crouch_walk_left		: IS_WEAPONCLASS_ACTIVE "mainhand" "mg"
		unarmed_crouch_walk_left		: default
	}

	states
	{
		CROUCH_IDLE : !COOP_COVER_LOW
		COVER_LOW_PEEK : COOP_COVER_PEEK
		COVER_LOW : !COOP_COVER_MOVE_LEFT
		FALL_DUCKED : FALLING
	}
}

state COVER_LOW_MOVE_R
{
	entrycommands
	{
		modheight "duck"
		movementstealth "1.25"
		moveposflags "crouching" "walking"
	}

	legs
	{
		mp40_crouch_walk_right		: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_crouch_walk_right		: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_crouch_walk_right		: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_crouch_walk_right		: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_crouch_walk_right		: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_crouch_walk_right		: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_crouch_walk_right		: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_crouch_walk_right		: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol"
		rifle_crouch_walk_right		: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle"
		grenade_crouch_walk_right		: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade"
		smg_crouch_walk_right		: IS_WEAPONCLASS_ACTIVE "mainhand" "smg"
		mg_crouch_walk_right		: IS_WEAPONCLASS_ACTIVE "mainhand" "mg"
		unarmed_crouch_walk_right		: default
	}

	states
	{
		CROUCH_IDLE : !COOP_COVER_LOW
		COVER_LOW_PEEK : COOP_COVER_PEEK
		COVER_LOW : !COOP_COVER_MOVE_RIGHT
		FALL_DUCKED : FALLING
	}
}

// HZM coop [223] - standing peek-over hold for LOW cover: modheight "stand" raises the bbox and
// eye height for the duration of the peek (real line-of-sight over the obstacle), the standing
// wall-cover hold anim keeps the body at-cover, and the exit restores the crouch before COVER_LOW
// re-enters (its own entrycommands re-assert duck as well - belt and braces).
state COVER_LOW_PEEK
{
	entrycommands
	{
		modheight "stand"
		moveposflags "standing"
	}

	exitcommands
	{
		modheight "duck"
		moveposflags "crouching"
	}

	legs
	{
		coop_cover_wall_rifle	: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		coop_cover_wall_rifle	: IS_WEAPON_ACTIVE "mainhand" "Shotgun (Double Barrel)"
		coop_cover_wall_rifle	: IS_WEAPON_ACTIVE "mainhand" "Gewehrgranate"
		coop_cover_wall_heavy	: IS_WEAPONCLASS_ACTIVE "mainhand" "heavy"
		coop_cover_wall_mglow	: IS_WEAPON_ACTIVE "mainhand" "Portable MG42"
		coop_cover_wall_mglow	: IS_WEAPON_ACTIVE "mainhand" "MG42"
		coop_cover_wall_cal30	: IS_WEAPON_ACTIVE "mainhand" "M1919 30cal"
		coop_cover_wall_smg	: IS_WEAPON_ACTIVE "mainhand" "Thompson (M3 Grease Gun)"
		coop_cover_wall_rifle	: IS_WEAPON_ACTIVE "mainhand" "M1 Garand (Pacific)"
		coop_cover_wall_garand	: IS_WEAPON_ACTIVE "mainhand" "M1 Garand"
		coop_cover_wall_thompson	: IS_WEAPON_ACTIVE "mainhand" "Thompson"
		coop_cover_wall_thompson	: IS_WEAPON_ACTIVE "mainhand" "Thompson 50rd"
		coop_cover_wall_thompson	: IS_WEAPON_ACTIVE "mainhand" "PPSH SMG"
		coop_cover_wall_thompson	: IS_WEAPON_ACTIVE "mainhand" "Sten Mark II"
		coop_cover_wall_thompson	: IS_WEAPON_ACTIVE "mainhand" "MP28"
		coop_cover_wall_thompson	: IS_WEAPON_ACTIVE "mainhand" "Type 100 SMG"
		coop_cover_wall_thompson	: IS_WEAPON_ACTIVE "mainhand" "MP40 (MP18)"
		coop_cover_wall_mg	: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		coop_cover_wall_mg	: IS_WEAPON_ACTIVE "mainhand" "StG44 Scoped"
		coop_cover_wall_rifle	: IS_WEAPON_ACTIVE "mainhand" "FG 42"
		coop_cover_wall_rifle	: IS_WEAPON_ACTIVE "mainhand" "FG 42 Irons"
		coop_cover_wall_bar	: IS_WEAPONCLASS_ACTIVE "mainhand" "mg"
		coop_cover_wall_smg	: IS_WEAPONCLASS_ACTIVE "mainhand" "smg"
		coop_cover_wall_rifle	: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle"
		coop_cover_wall_pistol	: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol"
		coop_cover_wall_empty	: default
	}

	states
	{
		// peek released but the pose holds - tuck back down
		COVER_LOW : !COOP_COVER_PEEK

		// pose dropped entirely (moved / geometry lost)
		CROUCH_IDLE : !COOP_COVER_LOW

		FALL_DUCKED : FALLING
	}
}

state COVER_LOW_FIRE
{
	entrycommands
	{
		modheight "duck"
		moveposflags "crouching"
	}

	legs
	{
		coop_blindfire_low_back : default // [cover v3.2] back to the bags, gun over the head
	}

	states
	{
		CROUCH_IDLE : !COOP_COVER_LOW

		COVER_LOW : ANIMDONE_LEGS

		FALL_DUCKED : FALLING
	}
}


////////////////////////////////////////////////////////////////
// HZM coop [user 2026-08-02] bug-1291 - LOW-HEALTH LIMP.
//
// Entered from the WALK_*/RUN_* states while the engine conditional COOP_LIMPING is true
// (Player::TickLimp - health/max_health below coop_limpStart, on the ground, not downed, not on a
// vehicle/turret). Movement speed is clamped server-side in ClientMove, so the clip's own travel
// rate and the player's actual travel rate agree and the feet do not slide.
//
// LEGS ROW ORDER IS THE WHOLE DESIGN. walk_injured*.skc are UNARMED clips, and a STAND torso takes
// its animation FROM the legs (player_Torso.st:14-22) - so driving an armed player with one strips
// his weapon posture and swings an empty arm while he is visibly still holding the rifle. Retail
// ships exactly one ARMED injured cycle (rifle_run_injured.skc), so:
//   rifle class  -> rifle_walk_injured_forward, a real limp WITH the weapon up
//   other armed  -> their normal walk clip, unchanged posture; the limp reads through the
//                   first-person camera and the speed clamp instead
//   unarmed      -> the full walk_injured_* directional cycle
// Every state exits on !COOP_LIMPING as its FIRST row, and none of them self-transition on
// ANIMDONE - these are looping clips and re-entering a looping clip is a stick hazard
// (see the SPRINT_FORWARD comment).
////////////////////////////////////////////////////////////////

state LIMP_FORWARD
{
	entrycommands
	{
		movementstealth "0.75"
		moveposflags "standing" "walking"
	}

	legs
	{
		// [user 2026-08-02] "I'd like for it to work regardless of what weapon you have."
		// EVERY armed class now gets the armed injured cycle, not just rifles. rifle_run_injured is
		// the only ARMED injured clip retail ships, so an SMG/pistol/MG player limps in a long-gun
		// carry rather than a perfectly matched pose - deliberately preferred over the alternative,
		// because the unarmed clip would swing an empty arm while the weapon is still visibly in
		// hand (a STAND torso takes its animation FROM the legs, player_Torso.st:19-21).
		rifle_walk_injured_forward	: HAS_WEAPON
		walk_injured_forward		: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		// leave the instant the limp clears - checked before anything else
		WALK_FORWARD	: !COOP_LIMPING

		FALL			: FALLING
		PRONE_IDLE			: COOP_PRONE		// HZM coop [bug-3560] see STAND

		CROUCH_IDLE		: ONGROUND +CROUCH !DUCKED_VIEW_IN_WATER
		CROUCH_DENIED	: ONGROUND +CROUCH DUCKED_VIEW_IN_WATER

		STAND			: BLOCKED "2"
		STAND			: !HAS_VELOCITY

		LIMP_BACKWARD	: BACKWARD
		LIMP_LEFT		: STRAFE_LEFT !FORWARD !BACKWARD
		LIMP_RIGHT		: STRAFE_RIGHT !FORWARD !BACKWARD

		// restart if our weapon has changed (edge-triggered, not ANIMDONE)
		LIMP_FORWARD	: +HAS_WEAPON
		LIMP_FORWARD	: -HAS_WEAPON

		JUMP_FORWARD_RUN : +JUMP ONGROUND !DUCKED_VIEW_IN_WATER
	}
}

state LIMP_BACKWARD
{
	entrycommands
	{
		movementstealth "0.75"
		moveposflags "standing" "walking"
	}

	legs
	{
		mp40_stand_walk_back				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_stand_walk_back				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_stand_walk_back				: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_stand_walk_back				: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_stand_walk_back				: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_stand_walk_back				: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_stand_walk_back	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_stand_walk_back				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_stand_walk_back				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_stand_walk_back				: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_stand_walk_back					: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_stand_walk_back					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_stand_walk_back				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		walk_injured_back				: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		// leave the instant the limp clears - checked before anything else
		WALK_BACKWARD	: !COOP_LIMPING

		FALL			: FALLING
		PRONE_IDLE			: COOP_PRONE		// HZM coop [bug-3560] see STAND

		CROUCH_IDLE		: ONGROUND +CROUCH !DUCKED_VIEW_IN_WATER
		CROUCH_DENIED	: ONGROUND +CROUCH DUCKED_VIEW_IN_WATER

		STAND			: BLOCKED "2"
		STAND			: !HAS_VELOCITY

		LIMP_FORWARD	: FORWARD
		LIMP_LEFT		: STRAFE_LEFT !FORWARD !BACKWARD
		LIMP_RIGHT		: STRAFE_RIGHT !FORWARD !BACKWARD

		// restart if our weapon has changed (edge-triggered, not ANIMDONE)
		LIMP_BACKWARD	: +HAS_WEAPON
		LIMP_BACKWARD	: -HAS_WEAPON

		JUMP_FORWARD_RUN : +JUMP ONGROUND !DUCKED_VIEW_IN_WATER
	}
}

state LIMP_LEFT
{
	entrycommands
	{
		movementstealth "0.75"
		moveposflags "standing" "walking"
	}

	legs
	{
		mp40_stand_walk_left				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_stand_walk_left				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_stand_walk_left				: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_stand_walk_left				: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_stand_walk_left				: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_stand_walk_left				: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_stand_walk_left	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_stand_walk_left				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_stand_walk_left				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_stand_walk_left				: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_stand_walk_left					: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_stand_walk_left					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_stand_walk_left				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		walk_injured_left				: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		// leave the instant the limp clears - checked before anything else
		WALK_LEFT	: !COOP_LIMPING

		FALL			: FALLING
		PRONE_IDLE			: COOP_PRONE		// HZM coop [bug-3560] see STAND

		CROUCH_IDLE		: ONGROUND +CROUCH !DUCKED_VIEW_IN_WATER
		CROUCH_DENIED	: ONGROUND +CROUCH DUCKED_VIEW_IN_WATER

		STAND			: BLOCKED "2"
		STAND			: !HAS_VELOCITY

		LIMP_FORWARD	: FORWARD
		LIMP_BACKWARD	: BACKWARD
		LIMP_RIGHT		: STRAFE_RIGHT !FORWARD !BACKWARD

		// restart if our weapon has changed (edge-triggered, not ANIMDONE)
		LIMP_LEFT	: +HAS_WEAPON
		LIMP_LEFT	: -HAS_WEAPON

		JUMP_FORWARD_RUN : +JUMP ONGROUND !DUCKED_VIEW_IN_WATER
	}
}

state LIMP_RIGHT
{
	entrycommands
	{
		movementstealth "0.75"
		moveposflags "standing" "walking"
	}

	legs
	{
		mp40_stand_walk_right				: IS_WEAPON_ACTIVE "mainhand" "MP40"
		mp44_stand_walk_right				: IS_WEAPON_ACTIVE "mainhand" "StG 44"
		bazooka_stand_walk_right			: IS_WEAPON_ACTIVE "mainhand" "Bazooka"
		bazooka_stand_walk_right			: IS_WEAPON_ACTIVE "mainhand" "Panzerschreck"
		bazooka_stand_walk_right			: IS_WEAPON_ACTIVE "mainhand" "Panzerfaust"
		shotgun_stand_walk_right			: IS_WEAPON_ACTIVE "mainhand" "Shotgun"
		steilhandgranate_stand_walk_right	: IS_WEAPON_ACTIVE "mainhand" "Stielhandgranate"
		pistol_stand_walk_right				: IS_WEAPONCLASS_ACTIVE "mainhand" "pistol" 
		rifle_stand_walk_right				: IS_WEAPONCLASS_ACTIVE "mainhand" "rifle" 
		grenade_stand_walk_right			: IS_WEAPONCLASS_ACTIVE "mainhand" "grenade" 
		smg_stand_walk_right				: IS_WEAPONCLASS_ACTIVE "mainhand" "smg" 
		mg_stand_walk_right					: IS_WEAPONCLASS_ACTIVE "mainhand" "mg" 
//		pistol_stand_walk_right				: IS_WEAPONCLASS_ACTIVE "mainhand" "item" // hold all items like a pistol for now
		walk_injured_right			: default
	}

	states
	{
		// HZM coop [cover v3] cover can engage mid-move now (see STAND)
		COVER_WALL			: COOP_COVER !COOP_COVER_PEEK
		COVER_LOW			: COOP_COVER_LOW
		// leave the instant the limp clears - checked before anything else
		WALK_RIGHT	: !COOP_LIMPING

		FALL			: FALLING
		PRONE_IDLE			: COOP_PRONE		// HZM coop [bug-3560] see STAND

		CROUCH_IDLE		: ONGROUND +CROUCH !DUCKED_VIEW_IN_WATER
		CROUCH_DENIED	: ONGROUND +CROUCH DUCKED_VIEW_IN_WATER

		STAND			: BLOCKED "2"
		STAND			: !HAS_VELOCITY

		LIMP_FORWARD	: FORWARD
		LIMP_BACKWARD	: BACKWARD
		LIMP_LEFT		: STRAFE_LEFT !FORWARD !BACKWARD

		// restart if our weapon has changed (edge-triggered, not ANIMDONE)
		LIMP_RIGHT	: +HAS_WEAPON
		LIMP_RIGHT	: -HAS_WEAPON

		JUMP_FORWARD_RUN : +JUMP ONGROUND !DUCKED_VIEW_IN_WATER
	}
}

// HZM coop [getup 2026-12-25, user "Really just the single getting up used after DBNO if you can make the animation smooth
// from being down/injured to getting up"] ONE movement from the injured pose (DBNO_IDLE) to the feet, for every co-op revive.
// While he is being treated he stays in DBNO_IDLE: the old rise to the knees (0.2 s, then a hold) is gone, so a cancelled
// channel has nothing to undo. Two states, one clip: DBNO_GETUP holds while he is on the ground, dbno.scr::dbno_getup moves
// him to DBNO_GETUP_FREE once he is in the crouch, where moving / firing / aiming leaves the clip through a normal blend.
// The same alias in both, so the clip runs on (Player::SetPartAnim returns early). Torso: COOP_GETUP, then the weapon raise.
state DBNO_GETUP
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_dbno_getup : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
	}
}

state DBNO_GETUP_FREE
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_dbno_getup : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
		STAND : FORWARD HAS_VELOCITY
		STAND : BACKWARD HAS_VELOCITY
		STAND : STRAFE_LEFT HAS_VELOCITY
		STAND : STRAFE_RIGHT HAS_VELOCITY
		STAND : +JUMP
		STAND : ATTACK_PRIMARY_BUTTON
		STAND : COOP_ADS
	}
}

// The multiplayer revive (coop_mod/mp_dbno.scr) only: from the ground straight to the feet with the stock clip.
state DBNO_GETUP_STAND
{
	entrycommands
	{
		moveposflags "standing"
	}

	legs
	{
		coop_dbno_kneestostand : default
	}

	states
	{
		STAND : ANIMDONE_LEGS
	}
}

////////////////////////////////////////////////////////////////
//
// Prone  [user 2026-08-24]
//
// The LEGS state carries the whole body here: the torso STAND state is `none : default`, which the
// header of player_Torso.st explains takes the torso animation from the leg animation. That is why
// a single legs state is enough for the idle pose.
// It is NOT enough while aiming - the torso AIM state has real per-gun animations and would put an
// upright aim pose on a flat body. Prone aim states are added separately.
//
// All classes use the RIFLE prone set (user call): only rifle/pistol/mp40/mp44 have prone anims and
// mp40 has no crawl, so an SMG is held rifle-style rather than posed brokenly.
////////////////////////////////////////////////////////////////

//=========================================================================
// [user 2026-08-26] SUPINE - EYEBALL PROTOTYPE. Reached only from PRONE_IDLE while the engine
// publishes COOP_SUPINE (today: driven purely by the coop_supineTest cvar; the real trigger -
// prone + ADS aimed far behind the body - is built only if the pose passes the user's eyeball).
// Torso deliberately left to the statemap's normal rules for now; judging the BASE POSE is the
// whole point of this state existing.
//=========================================================================
//=========================================================================
// [user 2026-08-26] P2 - the FLIP between belly and back. The lateral roll plays while the
// engine's body-yaw ease rotates the base 180 (CoopProneBodyYaw drives toward view+180 the
// moment supine latches), so the composite reads as rolling over. bang_rollover was rejected
// as the flip: it measures 11.7 SECONDS - a whole scripted scene, not a transition.
//=========================================================================
state SUPINE_FLIP_IN_L
{
	entrycommands
	{
		modheight "prone"
		movementstealth "0.5"
		moveposflags "prone"
	}
	legs
	{
		coop_prone_rolll		: default
	}
	states
	{
		CROUCH_IDLE				: !COOP_PRONE
		COOP_SUPINE_IDLE		: ANIMDONE_LEGS
	}
}

state SUPINE_FLIP_IN_R
{
	entrycommands
	{
		modheight "prone"
		movementstealth "0.5"
		moveposflags "prone"
	}
	legs
	{
		coop_prone_rollr		: default
	}
	states
	{
		CROUCH_IDLE				: !COOP_PRONE
		COOP_SUPINE_IDLE		: ANIMDONE_LEGS
	}
}

state SUPINE_FLIP_OUT_L
{
	entrycommands
	{
		modheight "prone"
		movementstealth "0.5"
		moveposflags "prone"
	}
	legs
	{
		coop_prone_rolll		: default
	}
	states
	{
		CROUCH_IDLE				: !COOP_PRONE
		PRONE_IDLE		: ANIMDONE_LEGS
	}
}

state SUPINE_FLIP_OUT_R
{
	entrycommands
	{
		modheight "prone"
		movementstealth "0.5"
		moveposflags "prone"
	}
	legs
	{
		coop_prone_rollr		: default
	}
	states
	{
		CROUCH_IDLE				: !COOP_PRONE
		PRONE_IDLE		: ANIMDONE_LEGS
	}
}

state COOP_SUPINE_IDLE
{
	entrycommands
	{
		modheight "prone"
		movementstealth "0.5"
		moveposflags "prone"
	}
	legs
	{
		coop_supine_idle		: default
	}
	states
	{
		SUPINE_FLIP_OUT_L		: !COOP_SUPINE COOP_SUPINE_FLIPL
		SUPINE_FLIP_OUT_R		: !COOP_SUPINE COOP_SUPINE_FLIPR
		PRONE_IDLE				: !COOP_SUPINE
		CROUCH_IDLE				: !COOP_PRONE
	}
}

state PRONE_IDLE
{
	entrycommands
	{
		modheight "prone"
		movementstealth "0.5"
		moveposflags "prone"
	}
	legs
	{
		// coop_prone_legs, NOT coop_prone_idle. rifle_prone_legs.skc is the LEGS-slot pose;
		// rifle_prone_idle.skc is the TORSO one, and putting it in the legs slot posed the whole
		// body from an upper-body-only animation - the "pile of flesh". The torso gets its own via
		// POSITION_TYPE "prone" in player_Torso.st.
		coop_prone_legs				: default
	}

	states
	{
		// [user 2026-08-25] FALL_DUCKED : FALLING REMOVED. Going prone shrinks the hull from 94 to
		// 20, so on the entry frame the player is momentarily unsupported, FALLING goes true, and this
		// transition threw him straight back out - "I go to prone, and then immediately goes right
		// back to crouch". Ground-dependent because the drop distance varies with the surface, which
		// is why it looked like only certain terrain allowed prone.
		// A prone player who genuinely falls simply stays prone and lands prone; the engine still
		// force-exits on death, vehicle, turret, spectate and frozen.

		// the ONLY way out - and the engine refuses to clear COOP_PRONE without standing clearance
		// P1 fluidity: turn-in-place only when NOT moving - the crawl routes above win first
		// [user 2026-08-26, bug-2121] FLIP OUTRANKS TURN AND ROLL. A supine latch puts the body 180
		// degrees from target, which also satisfies the turn condition - with turns first, the turn
		// state grabbed the frame and looped its sweep through the whole half-circle chase while the
		// 0.9s flip window expired unseen ('it gets stuck doing this sweeping side animation').
		SUPINE_FLIP_IN_L		: COOP_SUPINE COOP_SUPINE_FLIPL
		SUPINE_FLIP_IN_R		: COOP_SUPINE COOP_SUPINE_FLIPR
		// evasive rolls: lean keys (Q/E) while prone - engine latches a 0.9s window + side impulse
		PRONE_ROLL_LEFT			: COOP_PRONE_ROLLL
		PRONE_ROLL_RIGHT		: COOP_PRONE_ROLLR
		PRONE_TURN_LEFT			: COOP_PRONE_TURNL
		PRONE_TURN_RIGHT		: COOP_PRONE_TURNR
		COOP_SUPINE_IDLE		: COOP_SUPINE
		CROUCH_IDLE				: !COOP_PRONE

		// crawl. Same guards the crouch walks use - HAS_VELOCITY so the anim only runs when actually
		// moving, !BLOCKED so crawling into a wall does not play a travel anim on the spot.
		// [user 2026-08-25] HAS_VELOCITY REMOVED from every prone direction test. Crawl speed is
		// 0.30 of run and the back/strafe directions are slower still, so only FORWARD cleared the
		// velocity threshold - the others fell straight back to PRONE_IDLE and played the idle pose
		// while the body slid. "I can only move forward with a prone animation, any other direction
		// my body just very slowly slides." The movement INPUT is the right trigger here, not a
		// measured speed that the stance itself makes small.
		PRONE_FORWARD			: FORWARD !BLOCKED "2"
		PRONE_BACKWARD			: BACKWARD !BLOCKED "2"
		PRONE_LEFT				: STRAFE_LEFT !BLOCKED "2"
		PRONE_RIGHT				: STRAFE_RIGHT !BLOCKED "2"

		// restart if our weapon has changed
		PRONE_IDLE				: +HAS_WEAPON
		PRONE_IDLE				: -HAS_WEAPON
	}
}

////////////////////////////////////////////////////////////////
//
// Prone crawling  [user 2026-08-24]
//
// Speed is applied ENGINE-side (coop_proneSpeed, Player::ClientMove) with the other stance
// multipliers, so the weapon-weight and limp terms still compose on top. These states only carry
// the pose. Every one returns to PRONE_IDLE the moment the input or the velocity stops, which is
// what keeps a crawl anim from playing on the spot against a wall.
////////////////////////////////////////////////////////////////
//=========================================================================
// [user 2026-08-26] P1 FLUIDITY - the body turning in place to catch the eased yaw
// (Player::CoopProneBodyYaw). Same one-shot-replay pattern as the crawl states; crawl input
// exits to the move states so turning never blocks movement.
//=========================================================================
//=========================================================================
// [user 2026-08-26] EVASIVE ROLLS - lean keys while prone. One-shot: the anim plays once and the
// engine's roll window (TickCoopProne) expires with it; the side impulse is applied engine-side so
// the body actually displaces instead of rolling in place.
//=========================================================================
state PRONE_ROLL_LEFT
{
	entrycommands
	{
		modheight "prone"
		movementstealth "0.6"
		moveposflags "prone"
	}
	legs
	{
		coop_prone_rolll		: default
	}
	states
	{
		CROUCH_IDLE				: !COOP_PRONE
		PRONE_IDLE				: ANIMDONE_LEGS
		PRONE_IDLE				: !COOP_PRONE_ROLLL
	}
}

state PRONE_ROLL_RIGHT
{
	entrycommands
	{
		modheight "prone"
		movementstealth "0.6"
		moveposflags "prone"
	}
	legs
	{
		coop_prone_rollr		: default
	}
	states
	{
		CROUCH_IDLE				: !COOP_PRONE
		PRONE_IDLE				: ANIMDONE_LEGS
		PRONE_IDLE				: !COOP_PRONE_ROLLR
	}
}

state PRONE_TURN_LEFT
{
	entrycommands
	{
		modheight "prone"
		movementstealth "0.4"
		moveposflags "prone"
	}
	legs
	{
		coop_prone_turnl		: default
	}
	states
	{
		// bug-2121: a supine latch mid-turn escapes at once instead of finishing the sweep
		SUPINE_FLIP_IN_L		: COOP_SUPINE COOP_SUPINE_FLIPL
		SUPINE_FLIP_IN_R		: COOP_SUPINE COOP_SUPINE_FLIPR
		COOP_SUPINE_IDLE		: COOP_SUPINE
		// [pass4, bug-2127] roll rows were PRONE_IDLE-only - a lean press here fired the
		// 170 u/s side impulse with no animation routed (the statue-slide class).
		PRONE_ROLL_LEFT			: COOP_PRONE_ROLLL
		PRONE_ROLL_RIGHT		: COOP_PRONE_ROLLR
		PRONE_TURN_LEFT			: ANIMDONE_LEGS COOP_PRONE_TURNL
		CROUCH_IDLE				: !COOP_PRONE
		PRONE_FORWARD			: FORWARD !BLOCKED "2"
		PRONE_BACKWARD			: BACKWARD !BLOCKED "2"
		PRONE_LEFT				: STRAFE_LEFT !BLOCKED "2"
		PRONE_RIGHT				: STRAFE_RIGHT !BLOCKED "2"
		PRONE_IDLE				: !COOP_PRONE_TURNL
	}
}

state PRONE_TURN_RIGHT
{
	entrycommands
	{
		modheight "prone"
		movementstealth "0.4"
		moveposflags "prone"
	}
	legs
	{
		coop_prone_turnr		: default
	}
	states
	{
		// bug-2121: a supine latch mid-turn escapes at once instead of finishing the sweep
		SUPINE_FLIP_IN_L		: COOP_SUPINE COOP_SUPINE_FLIPL
		SUPINE_FLIP_IN_R		: COOP_SUPINE COOP_SUPINE_FLIPR
		COOP_SUPINE_IDLE		: COOP_SUPINE
		// [pass4, bug-2127] roll rows were PRONE_IDLE-only - a lean press here fired the
		// 170 u/s side impulse with no animation routed (the statue-slide class).
		PRONE_ROLL_LEFT			: COOP_PRONE_ROLLL
		PRONE_ROLL_RIGHT		: COOP_PRONE_ROLLR
		PRONE_TURN_RIGHT			: ANIMDONE_LEGS COOP_PRONE_TURNR
		CROUCH_IDLE				: !COOP_PRONE
		PRONE_FORWARD			: FORWARD !BLOCKED "2"
		PRONE_BACKWARD			: BACKWARD !BLOCKED "2"
		PRONE_LEFT				: STRAFE_LEFT !BLOCKED "2"
		PRONE_RIGHT				: STRAFE_RIGHT !BLOCKED "2"
		PRONE_IDLE				: !COOP_PRONE_TURNR
	}
}

state PRONE_FORWARD
{
	entrycommands
	{
		modheight "prone"
		movementstealth "0.35"
		moveposflags "prone" "walking"
	}
	legs
	{
		coop_prone_fwd				: default
	}

	states
	{
		// [pass4, bug-2127] roll rows were PRONE_IDLE-only - a lean press here fired the
		// 170 u/s side impulse with no animation routed (the statue-slide class).
		PRONE_ROLL_LEFT			: COOP_PRONE_ROLLL
		PRONE_ROLL_RIGHT		: COOP_PRONE_ROLLR

		// The crawl .skc is a ONE-SHOT: without this it plays once and then sticks on its last
		// frame ("stuck crawling anim"). Re-entering the state on ANIMDONE replays it, which is
		// how a non-loop-flagged animation is made continuous here.
		PRONE_FORWARD			: ANIMDONE_LEGS FORWARD

		CROUCH_IDLE				: !COOP_PRONE
		PRONE_IDLE				: !FORWARD
		PRONE_IDLE				: BLOCKED
	}
}

state PRONE_BACKWARD
{
	entrycommands
	{
		modheight "prone"
		movementstealth "0.35"
		moveposflags "prone" "walking"
	}
	legs
	{
		coop_prone_back				: default
	}

	states
	{
		// [pass4, bug-2127] roll rows were PRONE_IDLE-only - a lean press here fired the
		// 170 u/s side impulse with no animation routed (the statue-slide class).
		PRONE_ROLL_LEFT			: COOP_PRONE_ROLLL
		PRONE_ROLL_RIGHT		: COOP_PRONE_ROLLR

		// The crawl .skc is a ONE-SHOT: without this it plays once and then sticks on its last
		// frame ("stuck crawling anim"). Re-entering the state on ANIMDONE replays it, which is
		// how a non-loop-flagged animation is made continuous here.
		PRONE_BACKWARD			: ANIMDONE_LEGS BACKWARD

		CROUCH_IDLE				: !COOP_PRONE
		PRONE_IDLE				: !BACKWARD
		PRONE_IDLE				: BLOCKED
	}
}

state PRONE_LEFT
{
	entrycommands
	{
		modheight "prone"
		movementstealth "0.35"
		moveposflags "prone" "walking"
	}
	legs
	{
		coop_prone_left				: default
	}

	states
	{
		// [pass4, bug-2127] roll rows were PRONE_IDLE-only - a lean press here fired the
		// 170 u/s side impulse with no animation routed (the statue-slide class).
		PRONE_ROLL_LEFT			: COOP_PRONE_ROLLL
		PRONE_ROLL_RIGHT		: COOP_PRONE_ROLLR

		// The crawl .skc is a ONE-SHOT: without this it plays once and then sticks on its last
		// frame ("stuck crawling anim"). Re-entering the state on ANIMDONE replays it, which is
		// how a non-loop-flagged animation is made continuous here.
		PRONE_LEFT			: ANIMDONE_LEGS STRAFE_LEFT

		CROUCH_IDLE				: !COOP_PRONE
		PRONE_IDLE				: !STRAFE_LEFT
		PRONE_IDLE				: BLOCKED
	}
}

state PRONE_RIGHT
{
	entrycommands
	{
		modheight "prone"
		movementstealth "0.35"
		moveposflags "prone" "walking"
	}
	legs
	{
		coop_prone_right				: default
	}

	states
	{
		// [pass4, bug-2127] roll rows were PRONE_IDLE-only - a lean press here fired the
		// 170 u/s side impulse with no animation routed (the statue-slide class).
		PRONE_ROLL_LEFT			: COOP_PRONE_ROLLL
		PRONE_ROLL_RIGHT		: COOP_PRONE_ROLLR

		// The crawl .skc is a ONE-SHOT: without this it plays once and then sticks on its last
		// frame ("stuck crawling anim"). Re-entering the state on ANIMDONE replays it, which is
		// how a non-loop-flagged animation is made continuous here.
		PRONE_RIGHT			: ANIMDONE_LEGS STRAFE_RIGHT

		CROUCH_IDLE				: !COOP_PRONE
		PRONE_IDLE				: !STRAFE_RIGHT
		PRONE_IDLE				: BLOCKED
	}
}
