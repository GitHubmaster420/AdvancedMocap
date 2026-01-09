import bpy
from ..utils import joycon_handler
from .. import delta_applier

class IndividualPoseOperator(bpy.types.Operator):
    bl_idname = "individual_pose.execute"
    bl_label = "Individual Pose Operator"

    def execute(self, context):
        bpy.ops.wm.individual_pose.timer_execute()
        delta_applier.set_starting_pose()
        return {'FINISHED'}

class IndividuaPoseTimerOperator(bpy.types.Operator):
    bl_idname = "wm.individual_pose.timer_execute"
    bl_label = "Individual Pose Timer Operator"

    _timer = None
    started = False

    def modal(self, context, event):
        if event.type == 'TIMER':
            delta_applier.update_root_delta()
            for event_type, status in joycon_handler.joycon.events():
                if "zr" in event_type and status == 1:
                    if not self.started:
                        self.started = True
                        delta_applier.set_starting_pose()
                    else:
                        for bone in context.selected_pose_bones:
                            bone.keyframe_insert(data_path="BUILTIN_KSI_VisualLocRot", frame=bpy.context.scene.frame_current) 
                            self.cancel(context)
                            joycon_handler.start()
                            return {'CANCELLED'}
                if "r" in event_type and "z" not in event_type and status == 1:
                    self.cancel(context)
                    joycon_handler.start()
                    return {'CANCELLED'}
                
        return {'PASS_THROUGH'}

    def execute(self, context):
        wm = context.window_manager
        self._timer = wm.event_timer_add(0.1, window=context.window)
        wm.modal_handler_add(self)
        return {'RUNNING_MODAL'}

    def cancel(self, context):
        wm = context.window_manager
        wm.event_timer_remove(self._timer)

def start_copying_pose():
    pass
