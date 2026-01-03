import bpy
from bpy.types import Operator
from pyjoycon import get_R_id, ButtonEventJoyCon
import pyautogui

from.. import ui_pie

joycon = None

def start():
    bpy.ops.wm.advanced_mocap_modal_start()

class JoyConModalOperator(Operator):
    bl_idname = "wm.advanced_mocap_modal_start"
    bl_label = "Start JoyCon Modal"
    _timer = None

    pie_menu_open = False

    def modal(self, context, event):
        if event.type in {'RIGHTMOUSE'}:
            self.cancel(context)
            return {'CANCELLED'}

        if event.type == 'TIMER':
            # Place Joy-Con polling logic here
            state = joycon.get_status()
            left_stick = state.get('analog-sticks', {}).get('right', {})

            raw_h = left_stick.get('horizontal', 2048)
            raw_v = left_stick.get('vertical', 2048)

            # Normalize to -1..1
            h = max(-1.0, min(1.0, (raw_h - 2048) / 2048))
            v = max(-1.0, min(1.0, (raw_v - 2048) / 2048))
            for event_type, status in joycon.events():
                if "y" in event_type and status == 1:
                    self.pie_menu_open = True
                    region = context.region
                    if region:
                        x = region.width // 2
                        y = region.height // 2
                        context.window.cursor_warp(x, y)
                    bpy.ops.wm.call_menu_pie(name=ui_pie.ADVANCEDMOCAP_MT_pie.bl_idname)
                if "a" in event_type and status == 1:
                    pyautogui.click()
                    if (h**2 + v**2) > 0.2:
                        self.pie_menu_open = False
                    self.cancel(context)
                    return {'CANCELLED'}
                        
                if "b" in event_type and status == 1:
                    pyautogui.press('esc')
                    self.pie_menu_open = False
            
            
            if self.pie_menu_open and (h**2 + v**2) > 0.2:
                region = context.region
                if region:
                    x = region.width // 2 + int(h * 140)
                    y = region.height // 2 + int(v * 140)  # Y inverted
                    context.window.cursor_warp(x, y)

        return {'PASS_THROUGH'}


    def execute(self, context):
        global joycon
        joycon = ButtonEventJoyCon(* get_R_id())
        wm = context.window_manager
        self._timer = wm.event_timer_add(0.1, window=context.window)
        wm.modal_handler_add(self)
        print("JoyCon Modal started")
        return {'RUNNING_MODAL'}

    def cancel(self, context):
        wm = context.window_manager
        if self._timer:
            wm.event_timer_remove(self._timer)
            print("JoyCon Modal stopped")
