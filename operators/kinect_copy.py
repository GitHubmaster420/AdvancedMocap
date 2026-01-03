import bpy
import zmq

empty_collection = None
poll = None
REQUEST_TIMEOUT = 1  # in milliseconds
socket = None

def connect_kinect():
    bpy.ops.object.kinect_copy()

class KinectCopyOperator(bpy.types.Operator):
    """Operator to copy Kinect data via ZeroMQ"""
    bl_idname = "object.kinect_copy"
    bl_label = "Kinect Copy Operator"

    def execute(self, context):
        print("trying to connect kinect")
        # Set up ZeroMQ context and socket
        global empty_collection, poll, socket
        context_zmq = zmq.Context()
        socket = context_zmq.socket(zmq.REQ)
        SERVER_ENDPOINT = "tcp://localhost:5555"
        socket.connect(SERVER_ENDPOINT)  # Adjust the address as needed
        # Send initial request to start the REQ/REP cycle (matches working example)
        socket.send_string("Hello")
        poll = zmq.Poller()
        poll.register(socket, zmq.POLLIN)
        empty_collection = bpy.data.collections['BodyParts']

        bpy.ops.wm.kinect_timer()

        return {'FINISHED'}
    
class KinectTimerOperator(bpy.types.Operator):
    """Operator to handle Kinect data timing via ZeroMQ"""
    bl_idname = "wm.kinect_timer"
    bl_label = "Kinect Timer Operator"

    def modal(self, context, event):
        socks = dict(poll.poll(REQUEST_TIMEOUT))

        if event.type == 'TIMER':
            print("kinect timer running")
            if socks.get(socket) == zmq.POLLIN: #if message during that time, true
                message = socket.recv() #if message during that time, true
                message_str = message.decode('utf-8')
                message_sorted_to_bones = message_str.split(';')
                message_sorted_to_bones.pop()  # Remove the last empty element

                print("Received Kinect data:", message_str)

                for idx, v3 in enumerate(message_sorted_to_bones):
                    split_v3 = v3.split(',')
                    empty_collection.objects[idx - 1].location.x = float(split_v3[0])
                    empty_collection.objects[idx - 1].location.y = float(split_v3[2])
                    empty_collection.objects[idx - 1].location.z = float(split_v3[1])
                socket.send_string("Hello")
        
        if event.type in {'ESC'}:
            self.cancel(context)
            print("out")
            return {'CANCELLED'}
        return {'PASS_THROUGH'}

    def execute(self, context):
        wm = context.window_manager
        self._timer = wm.event_timer_add(0.1, window=context.window)
        wm.modal_handler_add(self)
        print("Kinect Timer started")
        return {'RUNNING_MODAL'}

    def cancel(self, context):
        wm = context.window_manager
        wm.event_timer_remove(self._timer)
        print("Kinect Timer stopped")
        return {'CANCELLED'}

    