import bpy

class AnimationCentererOperator(bpy.types.Operator):
    bl_idname = "animation.centerer_execute"
    bl_label = "Animation Centerer Operator"

    def execute(self, context):
        # set the animatioln to be centered at selected frame and have rotation of 0
        selected_frame = bpy.context.scene.frame_current
        rig = bpy.data.objects["rig"]
        
        # Store reference transforms at selected frame
        bpy.context.scene.frame_set(selected_frame)
        location_ref = rig.pose.bones["root"].location.copy()
        rotation_ref = rig.pose.bones["root"].rotation_quaternion.copy()

        # Get all location and rotation fcurves for root bone
        action = rig.animation_data.action
        location_fcurve = action.fcurves.find('pose.bones["root"].location')
        rotation_fcurve = action.fcurves.find('pose.bones["root"].rotation_quaternion')
        
        if not location_fcurve or not rotation_fcurve:
            self.report({'ERROR'}, "Root bone must have location and rotation keyframes")
            return {'CANCELLED'}
        
        # Collect all unique frames from both location and rotation fcurves
        frames = set()
        for fcurve in [location_fcurve, rotation_fcurve]:
            if fcurve:
                for keyframe in fcurve.keyframe_points:
                    frames.add(int(keyframe.co.x))
        
        # Process each keyframe
        for frame in sorted(frames):
            bpy.context.scene.frame_set(frame)
            
            current_location = rig.pose.bones["root"].location.copy()
            current_rotation = rig.pose.bones["root"].rotation_quaternion.copy()
            
            # Calculate delta from reference frame
            delta_location = current_location - location_ref
            delta_rotation = rotation_ref.inverted() @ current_rotation
            
            # Apply inverse rotation to location delta to keep motion relative
            new_location = rotation_ref.inverted() @ delta_location
            new_rotation = delta_rotation
            
            # Set adjusted transforms
            rig.pose.bones["root"].location = new_location
            rig.pose.bones["root"].rotation_quaternion = new_rotation
            rig.pose.bones["root"].keyframe_insert(data_path="location", frame=frame)
            rig.pose.bones["root"].keyframe_insert(data_path="rotation_quaternion", frame=frame)
        
        # Set selected frame to identity transform
        bpy.context.scene.frame_set(selected_frame)
        rig.pose.bones["root"].location = (0, 0, 0)
        rig.pose.bones["root"].rotation_quaternion = (1, 0, 0, 0)  # Identity quaternion
        rig.pose.bones["root"].keyframe_insert(data_path="location", frame=selected_frame)
        rig.pose.bones["root"].keyframe_insert(data_path="rotation_quaternion", frame=selected_frame)
        
        return {'FINISHED'}