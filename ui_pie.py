import bpy
from bpy.types import Menu, Operator
from . import ui_stick
from .operators import tpose, additional_pose, individual_pose

def menu_func(self, context):
    pass

class ADVANCEDMOCAP_MT_pie(Menu):
    bl_label = "Advanced Mocap Pie"
    bl_idname = "ADVANCEDMOCAP_MT_pie"
    def draw(self, context):
        layout = self.layout
        pie = layout.menu_pie()
        
        # Filter Operator
        pie.operator(ui_stick.ADVANCEDMOCAP_OT_open_stick_ui.bl_idname, text="Open Stick UI")
        # Execute T-Pose
        pie.operator(tpose.TPoseOperator.bl_idname, text="T-Pose")
        # Execute Additional Pose
        pie.operator(additional_pose.AdditionalPoseOperator.bl_idname, text="Additional Pose")
        # Execute Individual Pose
        pie.operator(individual_pose.IndividualPoseOperator.bl_idname, text="Individual Pose")

