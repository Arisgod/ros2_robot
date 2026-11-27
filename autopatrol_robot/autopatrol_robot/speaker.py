import rclpy
from rclpy.node import Node
from autopatrol_interface.srv import SpeakText
import espeakng


class Speaker(Node):
    def __init__(self):
        super().__init__("speaker")
        self.speak_service_=self.create_service(SpeakText,"speak_text",self.speak_text_callback)
        self.speaker_=espeakng.Speaker()
        self.speaker_.voice="zh"#将声音设置成中文
      

    def speak_text_callback(self,request,response):
        self.get_logger().info(f"正在准备朗读{request.text}")
        self.speaker_.say(request.text)
        self.speaker_.wait()
        response.result=True
        return response
def main():
    rclpy.init()
    node=Speaker()       
    rclpy.spin(node)
    rclpy.shutdown()


