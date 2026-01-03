import bpy


class FiltersOperator(bpy.types.Operator):
    bl_idname = "filters.execute"
    bl_label = "Filters Operator"

    def execute(self, context):
        print("Opening bone filters (placeholder)")
        bpy.ops.wm.stick_modal_timer_operator()
        return {'FINISHED'}


