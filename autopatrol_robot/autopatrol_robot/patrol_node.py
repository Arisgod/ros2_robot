from geometry_msgs.msg import PoseStamped,Pose
from nav2_simple_commander.robot_navigator import BasicNavigator,TaskResult 
import rclpy
from rclpy.node import Node
from tf2_ros import TransformListener,Buffer#坐标监听器，他是一个类
from tf_transformations import euler_from_quaternion,quaternion_from_euler#四元数与欧拉角相互转换
import math#角度转弧度函数 
from autopatrol_interface.srv import SpeakText
from sensor_msgs.msg import Image #相机话题的消息接口类型
from cv_bridge import CvBridge #图像格式转换
import cv2 #保存图像
class PatrolNode(BasicNavigator):
    def __init__(self, node_name='patrol_node'):
        super().__init__(node_name)
        #声明相关参数
        self.declare_parameter('initial_point',[0.0,0.0,0.0])#(参数名，参数值xyyaw)
        self.declare_parameter('target_point',[0.0,0.0,0.0,1.0,1.0,1.57])#每三个数为一个巡航点,参数不支持二维列表，所以下边要进行转换
        self.declare_parameter('img_save_path','')#参数默认值为空，表示把图像保存到当前目录下
        self.initial_point_=self.get_parameter('initial_point').value
        self.target_point_=self.get_parameter('target_point').value
        self.img_save_path_=self.get_parameter('img_save_path').value
        self.buffer_=Buffer()
        self.listener_=TransformListener(self.buffer_,self)
        self.speak_client=self.create_client(SpeakText,"speak_text")
        self.cv_bridge_=CvBridge()
        self.latest_img=None
        self.img_sub=self.create_subscription(Image,'/camera_sensor/image_raw',self.img_callback,1)#队列大小
    def img_callback(self,msg):
        self.latest_img=msg
    def record_img(self):
        if self.latest_img is not None:
            pose=self.get_current_pose()
            cv_image=self.cv_bridge_.imgmsg_to_cv2(self.latest_img)#将ros2的图像格式转换成opencv格式
            cv2.imwrite(
                f'{self.img_save_path_}img_{pose.translation.x:3.2f}_{pose.translation.y:3.2f}.png',#拼接文件路径
                cv_image)
    def get_pose_by_xyyaw(self,x,y,yaw):
        '''
        将x,y,yaw转换成PoseStamped对象并返回
        '''
        pose=PoseStamped()
        pose.header.frame_id='map'
        pose.pose.position.x=x
        pose.pose.position.y=y
        #quaternion_from_euler函数返回顺序xyzw
        quat=quaternion_from_euler(0.0,0.0,yaw)#欧拉角转四元数
        pose.pose.orientation.x=quat[0]
        pose.pose.orientation.y=quat[1]
        pose.pose.orientation.z=quat[2]
        pose.pose.orientation.w=quat[3]
        return pose
    def init_robot_pose(self):
        '''
        初始化机器人位姿
        '''
        self.initial_point_=self.get_parameter('initial_point').value#获取最新的参数值
        init_pose=self.get_pose_by_xyyaw(self.initial_point_[0],
        self.initial_point_[1],self.initial_point_[2])
        self.setInitialPose(init_pose)#初始化位姿
        self.waitUntilNav2Active()#等待导航激活
    def get_target_points(self):
        '''
        通过参数值获取目标点的集合
        '''
        points=[]#空列表
        self.target_point_=self.get_parameter('target_point').value
        #range()生成整数序列，range（5）=0，1，2，3，4
        for index in range(int(len(self.target_point_)/3)):
            x=self.target_point_[index*3]#每组第一个数
            y=self.target_point_[index*3+1]
            yaw=self.target_point_[index*3+2]
            points.append([x,y,yaw])
            self.get_logger().info(f"获取到目标点{index}->{x},{y},{yaw}")
        return points


    def nav_to_point(self,target_point):
        '''
        导航到目标点
        '''
        self.goToPose(target_point) #发送去目标点的动作
        while not self.isTaskComplete():
            feedback=self.getFeedback()
            self.get_logger().info(f"剩余距离：{feedback.distance_remaining}")
            #nav.cancelTask()超时取消
        result=self.getResult()
        self.get_logger().info(f"导航结果：{result}")
    def get_current_pose(self):
        '''
        获取机器人当前的位置
        '''
        while rclpy.ok():#不拿到return就一直循环
            try:
                result=self.buffer_.lookup_transform("map","base_footprint",
                rclpy.time.Time(seconds=0),rclpy.time.Duration(seconds=1))#从xxx到xxxx，第三个参数是查询哪个时刻下的关系，第四个参数为超时时间
                #rclpy.time.Time(seconds=0)表示最新时刻
                transform=result.transform
                self.get_logger().info(f"平移：{transform.translation}")
                return transform
            except Exception as E:
                self.get_logger().info(f'获取坐标变换失败，原因{str(E)}')
    def speak_text(self,text):
        '''
        调用语音合成服务
        '''
        while not self.speak_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info(f"语音合成服务端未上线，等待中.....")

        request=SpeakText.Request()
        request.text=text
        future=self.speak_client.call_async(request)
        rclpy.spin_until_future_complete(self,future)
        if future.result() is not None:
            response=future.result().result
            if response == True:
                self.get_logger().info(f"语音合成成功{text}")
            else:
                self.get_logger().warn(f"语音合成失败{text}")
        else:
            self.get_logger().warn(f"语音合成服务响应失败")



def main():
    rclpy.init()
    patrol=PatrolNode()
    #rclpy.spin(patrol)这个只是为了生成yaml格式文件用的，实际代码不需要
    patrol.speak_text("正在初始化位置")
    patrol.init_robot_pose()
    patrol.speak_text("位置初始化完成")


    while rclpy.ok():#死循环实现目标点之间的不断巡逻
        points=patrol.get_target_points()
        for point in points:
            x,y,yaw=point[0],point[1],point[2]
            target_pose=patrol.get_pose_by_xyyaw(x,y,yaw)
            patrol.speak_text(f"正在准备前往{x},{y}目标点")
            patrol.nav_to_point(target_pose)
            patrol.speak_text(f"已经到达目标点{x},{y},正在准备记录图像")
            patrol.record_img()
            patrol.speak_text(f"图像记录完成")

    #rclpy.spin在BasicNavigator有好多实现
    rclpy.shutdown()