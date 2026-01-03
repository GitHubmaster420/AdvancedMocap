import bpy
import numpy

class TPoseOperator(bpy.types.Operator):
    bl_idname = "tpose.execute"
    bl_label = "T-Pose Operator"

    def execute(self, context):
        
        joints = []
        empties = get_empties()
        follow = get_follows()
        for x in range(25):
            bpy.context.view_layer.objects.active = follow[x]
            follow[x].select_set(True)
            bpy.ops.object.visual_transform_apply()
            bpy.ops.object.visual_transform_apply()
            #bpy.context.object.constraints["Copy Location"].mute = True
            follow[x].select_set(False)
            joints.append(Joint(empties[x - 1], follow[x]))

        empties[-1].location.x = 0
        spine = [0, 1, 20, 2, 3]

        spine_children = spine[1 : len(spine)]

        for x in range(len(spine_children)):
            print("spine children: ", spine_children[x])
            child = joints[spine_children[x]]
            parent = joints[spine[x]]
            deltaFromParent = parent.FollowLocation - child.FollowLocation
            dis = numpy.sqrt(numpy.square(deltaFromParent.x)+numpy.square(deltaFromParent.z))
            empties[spine_children[x] - 1].location.x = 0
            #Empties[0].location.x = 0
            empties[spine_children[x] - 1].location.z = empties[spine[x] - 1].location.z + dis
        
        leg = [16, 17, 18, 19]
        leg_other = [12, 13, 14, 15]

        for x in range(len(leg)):
            parent = joints[0 - 1]
            print(empties[0 - 1].location - follow[0].location)
            print(empties[leg[x] - 1].name)
            empties[leg[x] - 1].location.x += empties[0 - 1].location.x - follow[0].location.x
            empties[leg_other[x] - 1].location = empties[leg[x] - 1].location
            empties[leg_other[x] - 1].location.x = -empties[leg_other[x] - 1].location.x

        arm = [8, 9, 10, 11, 23, 24]
        arm_other = [4, 5, 6, 7, 21, 22]

        for x in range(len(arm)):
            parent = joints[20]
            empties[arm[x] - 1].location.x += empties[20 - 1].location.x - follow[20].location.x
            empties[arm_other[x] - 1].location = empties[arm[x] - 1].location
            empties[arm_other[x] - 1].location.x = -empties[arm_other[x] - 1].location.x
        
        for i in range(25):
            empties[i].keyframe_insert(data_path="location", frame=bpy.context.scene.frame_current)


        bpy.context.view_layer.objects.active = bpy.data.objects["Armature"]
        bpy.data.objects["Armature"].select_set(True)
        bpy.ops.object.mode_set(mode='POSE')
        bpy.ops.pose.armature_apply(selected=False)

        return {'FINISHED'}

class Joint:
    def __init__(self, empty_name : str, follow_name : str):
        self.empty_name = empty_name
        self.follow_name = follow_name

    @property
    def delta(self):
        empty = bpy.data.objects[self.empty_name]
        follow = bpy.data.objects[self.follow_name]
        if empty and follow:
            delta = empty.location - follow.location
            return delta
        return None

def get_empties():
    return bpy.data.collections['BodyParts'].objects

def get_follows():
    return bpy.data.collections['fBody'].objects



