# (bone, name, copy_rotation, copy_position)
Mapping = tuple[str, str, bool, bool]

mapping_order = [
    "LeftThumbDistal",
    "LeftThumbIntermediate",
    "LeftThumbProximal",
    "LeftIndexDistal",
    "LeftIndexIntermediate",
    "LeftIndexProximal",
    "LeftMiddleDistal",
    "LeftMiddleIntermediate",
    "LeftMiddleProximal",
    "LeftRingDistal",
    "LeftRingIntermediate",
    "LeftRingProximal",
    "LeftLittleDistal",
    "LeftLittleIntermediate",
    "LeftLittleProximal",
    "RightThumbDistal",
    "RightThumbIntermediate",
    "RightThumbProximal",
    "RightIndexDistal",
    "RightIndexIntermediate",
    "RightIndexProximal",
    "RightMiddleDistal",
    "RightMiddleIntermediate",
    "RightMiddleProximal",
    "RightRingDistal",
    "RightRingIntermediate",
    "RightRingProximal",
    "RightLittleDistal",
    "RightLittleIntermediate",
    "RightLittleProximal",
    "LeftArmBendGoal",
    "LeftHand",
    "LeftLowerArm",
    "LeftUpperArm",
    "LeftShoulder",
    "RightArmBendGoal",
    "RightHand",
    "RightLowerArm",
    "RightUpperArm",
    "RightShoulder",
    "LeftEye",
    "RightEye",
    "LeftLegBendGoal",
    "LeftToes",
    "LeftFoot",
    "LeftLowerLeg",
    "LeftUpperLeg",
    "RightLegBendGoal",
    "RightToes",
    "RightFoot",
    "RightLowerLeg",
    "RightUpperLeg",
    "Head",
    "Neck",
    "UpperChest",
    "Chest",
    "Spine",
    "Hips",
]

required_bones = [
    "Hips",
    "LeftUpperLeg",
    "RightUpperLeg",
    "LeftLowerLeg",
    "RightLowerLeg",
    "LeftFoot",
    "RightFoot",
    "Spine",
    "Head",
    "LeftUpperArm",
    "RightUpperArm",
    "LeftLowerArm",
    "RightLowerArm",
    "LeftHand",
    "RightHand",
]


def get_default_map() -> list[Mapping]:
    return [(human_name, "", True, True) for human_name in reversed(mapping_order)]


def get_mixamo_map(bone_names) -> list[Mapping]:
    """Resolve a standard deform skeleton, never guess control-rig targets."""
    aliases = {'Hips': 'Hips', 'Spine': 'Spine', 'Chest': 'Spine1',
               'UpperChest': 'Spine2', 'Neck': 'Neck', 'Head': 'Head'}
    for side in ('Left', 'Right'):
        for human, mixamo in (
            ('Shoulder', 'Shoulder'), ('UpperArm', 'Arm'),
            ('LowerArm', 'ForeArm'), ('Hand', 'Hand'),
            ('UpperLeg', 'UpLeg'), ('LowerLeg', 'Leg'),
            ('Foot', 'Foot'), ('Toes', 'ToeBase'), ('Eye', 'Eye')):
            aliases[side + human] = side + mixamo
        for finger, mixamo in (('Thumb', 'Thumb'), ('Index', 'Index'),
                               ('Middle', 'Middle'), ('Ring', 'Ring'),
                               ('Little', 'Pinky')):
            for index, joint in enumerate(('Proximal', 'Intermediate', 'Distal'), 1):
                aliases[side + finger + joint] = f'{side}Hand{mixamo}{index}'
    names = list(bone_names)
    result = []
    for human, _, _, _ in get_default_map():
        suffix = aliases.get(human)
        candidates = [name for name in names
                      if suffix and name.rsplit(':', 1)[-1] == suffix]
        # Multiple namespaces must be resolved explicitly by the user.
        name = candidates[0] if len(candidates) == 1 else ''
        result.append((human, name, True, human == 'Hips'))
    return result


def get_mhx_map(bone_names) -> list[Mapping]:
    """MHX FK controls, matched against Diffeomorphic BVH mhx/mhx2 tables."""
    names = set(bone_names)
    aliases = {'Hips': 'hip' if 'hip' in names else 'root',
               'Spine': 'spine', 'Chest': 'spine-1', 'UpperChest': 'chest-1',
               'Neck': 'neck', 'Head': 'head'}
    for side, suffix in (('Left', '.L'), ('Right', '.R')):
        for human, bone in (('Shoulder', 'clavicle'), ('UpperArm', 'upper_arm.fk'),
                            ('LowerArm', 'forearm.fk'), ('Hand', 'hand.fk'),
                            ('UpperLeg', 'thigh.fk'), ('LowerLeg', 'shin.fk'),
                            ('Foot', 'foot.fk'), ('Toes', 'toe.fk')):
            aliases[side + human] = bone + suffix
        for finger, bone in (('Thumb', 'thumb'), ('Index', 'f_index'),
                             ('Middle', 'f_middle'), ('Ring', 'f_ring'),
                             ('Little', 'f_pinky')):
            for index, joint in enumerate(('Proximal', 'Intermediate', 'Distal'), 1):
                aliases[side + finger + joint] = f'{bone}.{index:02d}{suffix}'
    return [(human, aliases.get(human, '') if aliases.get(human) in names else '',
             True, human == 'Hips') for human, _, _, _ in get_default_map()]
