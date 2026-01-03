import bpy
import zmq

class ModalTimerOperator(bpy.types.Operator):
    """Operator which runs its self from a timer"""
    bl_idname = "wm.modal_timer_operator"
    bl_label = "Modal Timer Operator"
    
    
    bitchBool = True
    def printFuck(self):
        print("fuck")
    
    _timer = None
    """
    
    
    #Connect to server
    def connectToServer(self):
        
        """

    def modal(self, context, event):
        socks = dict(poll.poll(REQUEST_TIMEOUT)) #Block modal for (REQUEST_TIMEOUT)*ms
        if socks.get(socket) == zmq.POLLIN: #if message during that time, true
            message = socket.recv()
            messageString = message.decode('utf-8')
            messageSortedToBones = messageString.split(';')
            messageSortedToBones = messageSortedToBones[0:len(messageSortedToBones)-1]
            for idx,v3 in enumerate(messageSortedToBones):
                splitv3 = v3.split(',')
                """print(splitv3[0])
                print(splitv3[1])
                print(splitv3[2])"""
                emptyCollection.objects[idx-1].location.x = float(splitv3[0])
                emptyCollection.objects[idx-1].location.y = float(splitv3[2])
                emptyCollection.objects[idx-1].location.z = float(splitv3[1])
            socket.send_string("Hello")
                
        if event.type in {'ESC'}:
            self.cancel(context)
            print("out")
            return {'CANCELLED'}

        if event.type in {'RIGHTMOUSE'}:
            # change theme color, silly!
            color = context.preferences.themes[0].view_3d.space.gradients.high_gradient
            color.s = 0
            color.h += 0
            
        if event.type in {'I'}:
            for obj in emptyCollection.objects:
                obj.keyframe_insert( data_path = 'location' )
            

        return {'PASS_THROUGH'}

    def execute(self, context):
        wm = context.window_manager
        self._timer = wm.event_timer_add(0.1, window=context.window)
        wm.modal_handler_add(self)
        return {'RUNNING_MODAL'}

    def cancel(self, context):
        wm = context.window_manager
        wm.event_timer_remove(self._timer)


def register():
    bpy.utils.register_class(ModalTimerOperator)


def unregister():
    bpy.utils.unregister_class(ModalTimerOperator)


if __name__ == "__main__":
    register()
    testBool = True
    #Server variables
    REQUEST_TIMEOUT = 1 #Time to block server during message attempt
    zmqcontext = zmq.Context()
    socket = zmqcontext.socket(zmq.REQ) #Socket to receive msgs from server
    SERVER_ENDPOINT = "tcp://localhost:5555"
    print("Connecting to hello world server...")
    socket.connect(SERVER_ENDPOINT) #Connect to server
    socket.send_string("Hello")
    poll = zmq.Poller()
    poll.register(socket, zmq.POLLIN) #Set zmq.POLLIN to work with socket maybe? 
                                      #zmq.POLLIN used in later to check if connected
    
    emptyCollection = bpy.data.collections['BodyParts']
    # test call
    bpy.ops.wm.modal_timer_operator()
