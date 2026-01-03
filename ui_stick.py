import bpy
from bpy.types import Operator
from pyjoycon import ButtonEventJoyCon, get_R_id, get_L_id
from enum import Enum
import numpy as np
import pyautogui
import copy
from .utils import joycon_handler

body_buttons = []

button_connectors = {}

def get_rig_ui():
    return bpy.data.objects['RigUI']
def get_mats():
    return get_rig_ui().data.materials

def get_rig():
    return bpy.data.objects['rig']


class Direction(Enum):
    NEUTRAL = 0
    UP = 1
    RIGHT = 2
    DOWN = 3
    LEFT = 4

class BodyButton:
    bone = ""
    constraints = {}
    
    selected = False
    
    active = True
    
    up_next = False
    
    def __init__(self, bone_name, constraints):
        self.bone = bone_name
        self.constraints = constraints
        body_buttons.append(self)
        button_connectors[bone_name] = self
    
    def select(self):
        self.selected = True
        self.get_material().node_tree.nodes["Principled BSDF"].inputs['Alpha'].default_value = 1.0
    def deselect(self):
        self.selected = False
        self.get_material().node_tree.nodes["Principled BSDF"].inputs['Alpha'].default_value = 0.1
    
    def activate(self):
        self.active = True
        self.get_material().node_tree.nodes["Principled BSDF"].inputs['Base Color'].default_value = (0.0, 1.0, 0.0, 1.0)
        self.get_material().node_tree.nodes["Principled BSDF"].inputs['Emission Color'].default_value = (0.0, 1.0, 0.0, 1.0)
        for bone in self.constraints.keys():
            try:
                get_rig().pose.bones[bone].constraints[self.constraints[bone]].enabled = True
            except:
                print("no constraint found for bone:", bone)
    def deactivate(self):
        self.active = False
        self.get_material().node_tree.nodes["Principled BSDF"].inputs['Base Color'].default_value = (1.0, 0.0, 0.0, 1.0)
        self.get_material().node_tree.nodes["Principled BSDF"].inputs['Emission Color'].default_value = (1.0, 0.0, 0.0, 1.0)
        for bone in self.constraints.keys():
            try:
                get_rig().pose.bones[bone].constraints[self.constraints[bone]].enabled = False
            except:
                print("no constraint found for bone:", bone)
    def update_material(self):
        mat = self.get_material()
        if self.selected:
            mat.node_tree.nodes["Principled BSDF"].inputs['Alpha'].default_value = 1.0
        else:
            mat.node_tree.nodes["Principled BSDF"].inputs['Alpha'].default_value = 0.1
        
        if self.active:
            mat.node_tree.nodes["Principled BSDF"].inputs['Base Color'].default_value = (0.0, 1.0, 0.0, 1.0)
            mat.node_tree.nodes["Principled BSDF"].inputs['Emission Color'].default_value = (0.0, 1.0, 0.0, 1.0)
        else:
            mat.node_tree.nodes["Principled BSDF"].inputs['Base Color'].default_value = (1.0, 0.0, 0.0, 1.0)
            mat.node_tree.nodes["Principled BSDF"].inputs['Emission Color'].default_value = (1.0, 0.0, 0.0, 1.0)
        
        if self.up_next:
            mat.node_tree.nodes["Principled BSDF"].inputs['Emission Strength'].default_value = 3.0
        else:
            mat.node_tree.nodes["Principled BSDF"].inputs['Emission Strength'].default_value = 0.0

    def get_material(self):
        return get_mats().get(self.bone)
    
    def next_up(self):
        self.up_next = True
        self.get_material().node_tree.nodes["Principled BSDF"].inputs['Emission Strength'].default_value = 3.0
    
    def not_next_up(self):
        self.up_next = False
        self.get_material().node_tree.nodes["Principled BSDF"].inputs['Emission Strength'].default_value = 0.0

class Layer:
    parts = []
    up_selection = None
    down_selection = None
    right_selection = None
    left_selection = None
    neutral_selection = None

    
    
    def __init__(self, parts):
        self.parts = parts
    
    def select(self):
        for part in self.parts:
            part.select()
    
    def deselect(self):
        for part in self.parts:
            part.deselect()
    
    def activate(self):
        for part in self.parts:
            part.activate()
            
    def deactivate(self):
        for part in self.parts:
            part.deactivate()
    
    def next_up(self):
        for part in self.parts:
            part.next_up()
    
    def not_next_up(self):
        for part in self.parts:
            part.not_next_up()
    
    def update_material(self):
        for part in self.parts:
            part.update_material()

    def get_sublayer(self, dir):
        sub_layer = None
        match dir:
            case Direction.NEUTRAL:
                sub_layer = self.neutral_selection
            case Direction.UP:
                sub_layer = self.up_selection
            case Direction.RIGHT:
                sub_layer = self.right_selection
            case Direction.DOWN:
                sub_layer = self.down_selection
            case Direction.LEFT:
                sub_layer = self.left_selection
        return sub_layer
    
    def select_sublayer(self, dir):
        sub_layer = self.get_sublayer(dir)
        if not sub_layer:
            return
        print("selecting sublayer")
        self.deselect() #so only current layer gets activated
        sub_layer.select()
    
    def activate_sublayer(self, dir):
        sub_layer = self.get_sublayer(dir)
        if not sub_layer:
            return
        sub_layer.activate()
    
    def deactivate_sublayer(self, dir):
        sub_layer = self.get_sublayer(dir)
        if not sub_layer:
            return
        sub_layer.deactivate()

class Skeleton:
    right_foot = BodyButton("Foot.R", {"foot_fk.R" : "Copy Rotation"})
    right_knee = BodyButton("LowLeg.R", {"shin_fk.R" : "Copy Rotation"})
    right_uleg = BodyButton("UpLeg.R", {"thigh_fk.R" : "Copy Rotation"})
    
    right_leg = Layer([right_foot, right_knee, right_uleg])
    
    right_leg.up_selection = right_uleg
    right_leg.neutral_selection = right_knee
    right_leg.down_selection = right_foot
    
    left_foot = BodyButton("Foot.L", {"foot_fk.L" : "Copy Rotation"})
    left_knee = BodyButton("LowLeg.L", {"shin_fk.L" : "Copy Rotation"})
    left_uleg = BodyButton("UpLeg.L", {"thigh_fk.L" : "Copy Rotation"})
    
    left_leg = Layer([left_foot, left_knee, left_uleg])
    
    left_leg.up_selection = left_uleg
    left_leg.neutral_selection = left_knee
    left_leg.down_selection = left_foot
    
    hips_b = BodyButton("Hips", {"hips" : "Copy Rotation", "torso" : "Copy Location"})
    hips = Layer([hips_b])
    hips.neutral_selection = hips_b
    
    lower_body = Layer([right_leg, left_leg, hips])
    lower_body.up_selection = hips
    lower_body.right_selection = right_leg
    lower_body.left_selection = left_leg
    
    right_shoulder = BodyButton("UpArm.R", {"upper_arm_fk.R" : "Copy Rotation"})
    right_elbow = BodyButton("LowArm.R", {"forearm_fk.R" : "Copy Rotation"})
    right_hand = BodyButton("Hand.R", {"hand_fk.R" : "Copy Rotation"})
    
    right_arm = Layer([right_shoulder, right_elbow, right_hand])
    right_arm.left_selection = right_shoulder
    right_arm.neutral_selection = right_elbow
    right_arm.right_selection = right_hand
    
    
    left_shoulder = BodyButton("UpArm.L", {"upper_arm_fk.L" : "Copy Rotation"})
    left_elbow = BodyButton("LowArm.L", {"forearm_fk.L" : "Copy Rotation"})
    left_hand = BodyButton("Hand.L", {"hand_fk.L" : "Copy Rotation"})
    
    left_arm = Layer([left_shoulder, left_elbow, left_hand])
    left_arm.right_selection = left_shoulder
    left_arm.neutral_selection = left_elbow
    left_arm.left_selection = left_hand
    
    head = BodyButton("Head", {"head" : "Copy Rotation"})
    neck = BodyButton("Neck", {"neck" : "Copy Rotation"})
    
    head_and_neck = Layer([head, neck])
    
    head_and_neck.up_selection = head
    head_and_neck.down_selection = neck
    
    chest_b = BodyButton("Chest", {"chest" : "Copy Rotation"})
    chest = Layer([chest_b])
    chest.neutral_selection = chest_b
    
    stomach = BodyButton("Stomach", {"torso" : "Copy Rotation"})
    spine = Layer([stomach])
    spine.neutral_selection = stomach
    
    upper_body = Layer([right_arm, left_arm, head_and_neck, chest, spine])
    upper_body.up_selection = head_and_neck
    upper_body.right_selection = right_arm
    upper_body.left_selection = left_arm
    upper_body.neutral_selection = chest
    upper_body.down_selection = spine
    
    skeleton = Layer([upper_body, lower_body])
    skeleton.up_selection = upper_body
    skeleton.down_selection = lower_body

class SKELETON_OT_bone_select(Operator):
    bl_idname = "skeleton.bone_select"
    bl_label = "Select Bone"
    
    bone_name: bpy.props.StringProperty()
    
    def execute(self, context):
        print(f"Selected: {self.bone_name}")
        self.report({'INFO'}, f"Bone: {self.bone_name}")
        return {'FINISHED'}


class ModalTimerOperator(bpy.types.Operator):
    """Operator which runs itself from a timer"""
    bl_idname = "wm.stick_modal_timer_operator"
    bl_label = "Modal Timer Operator"

    _timer = None
    
    skeleton = Skeleton()
    
    current_layer = skeleton.skeleton
    
    layer_hierarchy = []
    
    current_dir = Direction.NEUTRAL
    prev_dir = copy.copy(current_dir)
    

    def select_layer(self, dir):
        self.current_layer.select_sublayer(dir)
        if isinstance(self.current_layer, Layer):
            self.layer_hierarchy.append(self.current_layer)
            if self.current_layer.get_sublayer(dir):
                self.current_layer = self.current_layer.get_sublayer(dir)
    
    def go_up_a_layer(self):
        if len(self.layer_hierarchy) > 0:
            self.current_layer = self.layer_hierarchy[-1]
            del self.layer_hierarchy[-1]
            self.current_layer.select()
    
    def activate_layer(self, dir):
        self.current_layer.activate_sublayer(dir)
    
    def deactivate_layer(self, dir):
        self.current_layer.deactivate_sublayer(dir)
    
    def modal(self, context, event):
        if event.type in {'RIGHTMOUSE'}:
            self.cancel(context)
            return {'CANCELLED'}
        
        if event.type == 'TIMER':
            jc = joycon_handler.joycon
            if jc is None:
                # JoyCon not yet initialized by handler; skip this tick
                return {'PASS_THROUGH'}
            state = jc.get_status()
            left_stick = state.get('analog-sticks', {}).get('right', {})

            raw_h = left_stick.get('horizontal', 2048)
            raw_v = left_stick.get('vertical', 2048)

            # Normalize to -1..1
            h = max(-1.0, min(1.0, (raw_h - 2048) / 2048))
            v = max(-1.0, min(1.0, (raw_v - 2048) / 2048))
            
            v1 = np.array([h, v])
            up = np.array([0, 1])
            right = np.array([1, 0])
            left = np.array([-1, 0])
            down = np.array([0, -1])
            
            if v1.dot(up) > 0.36:
                self.current_dir = Direction.UP
            elif v1.dot(right) > 0.36:
                self.current_dir = Direction.RIGHT
            elif v1.dot(left) > 0.36:
                self.current_dir = Direction.LEFT
            elif v1.dot(down) > 0.36:
                self.current_dir = Direction.DOWN
            else:
                self.current_dir = Direction.NEUTRAL
            
            if hasattr(self.current_layer, "not_next_up"):
                self.current_layer.not_next_up()
            if hasattr(self.current_layer, "get_sublayer"):
                next_layer = self.current_layer.get_sublayer(self.current_dir)
                if next_layer:
                    if hasattr(next_layer, "next_up"):
                        next_layer.next_up()
                
            
            
            
            
            
            
            for event_type, status in jc.events():   
                if "zr" in event_type and status == 1:
                    if hasattr(self.current_layer, "not_next_up"):
                        self.current_layer.not_next_up()
                        self.select_layer(self.current_dir)
                    #refresh the menu here
                if "b" in event_type and status == 1:
                    self.go_up_a_layer()
                if "x" in event_type and status == 1:
                    self.current_layer.activate()
                if "y" in event_type and status == 1:
                    self.current_layer.deactivate()
                if "r" in event_type and "z" not in event_type and status == 1:
                    self.cancel(context)
                    return {'CANCELLED'}

            if self.current_dir != self.prev_dir:
                # Tag regions for redraw (popup UI lives in a region)
                for area in context.screen.areas:
                    area.tag_redraw()
                    #area.tag_redraw()
                    pass

            self.prev_dir = copy.copy(self.current_dir)
        return {'PASS_THROUGH'}

    def execute(self, context):
        wm = context.window_manager
        self._timer = wm.event_timer_add(0.1, window=context.window)
        wm.modal_handler_add(self)
        self.skeleton.skeleton.update_material()
        return {'RUNNING_MODAL'}

    def cancel(self, context):
        get_rig_ui().hide_set(True)

        try:
            pyautogui.press('0')
        except:
            pass

        wm = context.window_manager
        wm.event_timer_remove(self._timer)

        joycon_handler.start()

class ADVANCEDMOCAP_OT_open_stick_ui(bpy.types.Operator):
    bl_idname = "advancedmocap.open_stick_ui"
    bl_label = "Open Stick UI"


    def execute(self, context):
        try:
            bpy.ops.view3d.camera_to_view()
        except:
            return {'CANCELLED'}
        bpy.ops.wm.stick_modal_timer_operator()
        get_rig_ui().hide_set(False)
        return {'FINISHED'}
