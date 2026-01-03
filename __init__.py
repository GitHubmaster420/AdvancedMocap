import bpy
bl_info = {
    "name": "Advanced Mocap",
    "author": "ChatGPT & User",
    "version": (1, 0, 0),
    "blender": (4, 0, 0),
    "description": "Kinect mocap addon with poses, bone filtering, and UI",
    "category": "Animation",
}


from . import ui_pie, ui_stick
from .operators import tpose, filters, additional_pose, individual_pose
from .utils import joycon_handler
from .operators import kinect_copy

class ADVANCEDMOCAP_PT_panel(bpy.types.Panel):
    bl_label = "Advanced Mocap"
    bl_idname = "ADVANCEDMOCAP_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Advanced Mocap"

    def draw(self, context):
        layout = self.layout
        
        # Add a button
        layout.operator("wm.joycon_connector", text="Connect JoyCon")
        layout.operator("wm.kinect_connect", text="Connect Kinect")
        
        # Add more UI elements
        # layout.label(text="Panel Controls")
        # layout.prop(context.scene, "my_property")

class WM_OT_my_operator(bpy.types.Operator):
    bl_label = "Joycon Connector"
    bl_idname = "wm.joycon_connector"
    
    def execute(self, context):
        print("My Operator executed")
        joycon_handler.start()
        return {'FINISHED'}

class KinectConnectOperator(bpy.types.Operator):
    """Operator to connect to Kinect via ZeroMQ"""
    bl_idname = "wm.kinect_connect"
    bl_label = "Kinect Connect Operator"

    def execute(self, context):
        print("kinect button pressed")
        kinect_copy.connect_kinect()
        return {'FINISHED'}

classes = [
    ui_pie.ADVANCEDMOCAP_MT_pie,
    tpose.TPoseOperator,
    joycon_handler.JoyConModalOperator,
    ADVANCEDMOCAP_PT_panel,
    WM_OT_my_operator,
    ui_stick.ADVANCEDMOCAP_OT_open_stick_ui,
    ui_stick.ModalTimerOperator,
    ui_stick.SKELETON_OT_bone_select,
    filters.FiltersOperator,
    kinect_copy.KinectCopyOperator,
    kinect_copy.KinectTimerOperator,
    KinectConnectOperator,
    additional_pose.AdditionalPoseOperator,
    additional_pose.AdditionalPoseTimerOperator,
    individual_pose.IndividualPoseOperator,
    individual_pose.IndividuaPoseTimerOperator,
    
    
]

def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
