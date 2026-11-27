import rclpy
from rclpy.node import Node
from tf2_ros import TransformListener,Buffer#坐标监听器，他是一个类
from tf_transformations import euler_from_quaternion #四元数函数转欧拉角
import math#角度转弧度函数

class TFBroadcaster(Node):
    def __init__(self):
        super().__init__('tf_listener')
        self.buffer_=Buffer()
        self.listener_=TransformListener(self.buffer_,self)
        self.timer_=self.create_timer(1.0,self.get_transform)
    def get_transform(self):
        """
        实时查询坐标关系buffer_
        """
        try:
            result=self.buffer_.lookup_transform("map","base_footprint",
            rclpy.time.Time(seconds=0),rclpy.time.Duration(seconds=1))#从xxx到xxxx，第三个参数是查询哪个时刻下的关系，第四个参数为超时时间
        #rclpy.time.Time(seconds=0)表示最新时刻
            transform=result.transform
            self.get_logger().info(f"平移：{transform.translation}")
            self.get_logger().info(f"旋转：{transform.rotation}")
            ration_eular=euler_from_quaternion([
                transform.rotation.x,
                transform.rotation.y,
                transform.rotation.z,
                transform.rotation.w])
            self.get_logger().info(f"旋转RPY:{ration_eular}")
        except Exception as E:
            self.get_logger().info(f'获取坐标变换失败，原因{str(E)}')
def main():
    rclpy.init()
    node=TFBroadcaster()
    rclpy.spin(node)
    rclpy.shutdown()