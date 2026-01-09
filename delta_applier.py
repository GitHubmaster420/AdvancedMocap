import bpy
from mathutils import Quaternion

def set_starting_pose():
    rig  = bpy.data.objects["Armature.001"]

    apply_rig = bpy.data.objects["Armature.003"]

    bone : bpy.types.PoseBone

    for bone in rig.pose.bones:
        if "delta_rotation" in bone:

            bone["start_rotation"] = list(bone.rotation_quaternion)

    #assume pelvis as pivot for now
    root : bpy.types.PoseBone = rig.pose.bones["root"]

    root["start_position"] = root.location.copy()

    root["start_rotation"] = list(root.rotation_quaternion)

    for bone in apply_rig.pose.bones:
        if "reference_rotation" in bone:
            bone["reference_rotation"] = list(apply_rig.rotation_quaternion)

def update_deltas():
    rig  = bpy.data.objects["Armature.001"]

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

def set_root_starting_pose():
    rig = bpy.data.objects["PivotArmature"]

    root : bpy.types.PoseBone = rig.pose.bones["Root"]

    root["original_position"] = root.location.copy()

    root["original_rotation"] = list(root.rotation_quaternion)

def update_root_delta():
    rig = bpy.data.objects["PivotArmature"]
    #go to object mode
    bpy.ops.object.mode_set(mode='OBJECT')
    for obj in bpy.context.selected_objects:
        obj.select_set(False)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='POSE')
    

    root : bpy.types.PoseBone = rig.pose.bones["Root"]

    start_pos = root["original_position"]

    current_pos = root.location.copy()

    root["delta_position"] = current_pos - start_pos

    start_rot_arr = root["original_rotation"]

    start_rot = Quaternion(*start_rot_arr)

    current_rot = root.rotation_quaternion.copy()

    root["delta_rotation"] = current_rot.rotation_difference(start_rot)

    root_parent : bpy.types.PoseBone = rig.pose.bones["RootParent"]
    #deselect everything
    for bone in bpy.context.selected_pose_bones:
        bone.bone.select = False
    root_parent.bone.select = True
    bpy.context.view_layer.objects.active = rig
    bpy.ops.pose.visual_transform_apply()

    copy_rotation_bone_constraint : bpy.types.Constraint = root_parent.constraints["Copy Rotation"]
    #disable constraint
    copy_rotation_bone_constraint.mute = True

    #go back to object mode to select control rig
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.select_set(False)
    control_rig = bpy.data.objects["rig"]
    bpy.context.view_layer.objects.active = control_rig
    control_rig.select_set(True)

    