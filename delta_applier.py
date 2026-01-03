import bpy
from mathutils import Quaternion

def set_starting_pose():
    rig  = bpy.ops.objects["placeholder"]

    bone : bpy.types.PoseBone

    for bone in rig.pose.bones:
        if "delta_rotation" in bone.custom_properties:

            bone["start_rotation"] = list(bone.rotation_quaternion)

    #assume pelvis as pivot for now
    root : bpy.types.PoseBone = rig.pose.bones["root"]

    root["start_position"] = root.location.copy()

    root["start_rotation"] = list(root.rotation_quaternion)

def update_deltas():
    rig  = bpy.ops.objects["placeholder"]

    bone : bpy.types.PoseBone

    for bone in rig.pose.bones:
        if "delta_rotation" in bone:

            org = bone["start_rotation"]

            start_rot : Quaternion = Quaternion(*org)

            current_rot = bone.rotation_quaternion.copy()

            bone["delta_rotation"] = start_rot.rotation_difference(current_rot)
        if "delta_position" in bone:
            org = bone["start_position"]

            start_pos = org

            current_pos = bone.location.copy()

            bone["delta_position"] = current_pos - start_pos

def update_root_delta():
    #assume pelvis as pivot for now
    rig = bpy.ops.objects["placeholder"]

    root : bpy.types.PoseBone = rig.pose.bones["root"]

    start_pos = root["start_position"]

    current_pos = root.location.copy()

    root["delta_position"] = current_pos - start_pos

    start_rot_arr = root["start_rotation"]

    start_rot = Quaternion(*start_rot_arr)

    current_rot = root.rotation_quaternion.copy()

    root["delta_rotation"] = current_rot.rotation_difference(start_rot)

    