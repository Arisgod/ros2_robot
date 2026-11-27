import launch_ros
import launch
from ament_index_python.packages import get_package_share_directory
import os
import launch_ros.parameter_descriptions
def generate_launch_description():
    #获取默认的urdf路径
    urdf_package_path=get_package_share_directory('fishbot_description')
    default_urdf_path=os.path.join(urdf_package_path,'urdf','first_robot.urdf')
    default_rviz_config=os.path.join(urdf_package_path,'config','display_robot_model.rviz')
    #声明一个urdf目录的参数，方便修改
    action_declare_arg_mode_path=launch.actions.DeclareLaunchArgument(
        name='model',default_value=str(default_urdf_path),description="加载的模型文件路径"
    )
    #通过文件路径，获取内容，并转换成参数值对象，以供传入robot_satate_publisher
    substitutions_command_result=launch.substitutions.Command(['xacro ',launch.
    substitutions.LaunchConfiguration('model')])#读取model参数的值
    #将文本转化为字符串类型的参数
    robot_description_value=launch_ros.parameter_descriptions.ParameterValue(substitutions_command_result,value_type=str)

    action_robot_state_publisher=launch_ros.actions.Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description':robot_description_value}]#字典键值对
        #使用parameters传递参数相当于在命令行输入ros2 run rviz2 rviz2 --ros-args -p xx:=xxxvalue,相当于把robot_description_value赋值给'robot_description键的值
    )
    action_joint_state_publisher=launch_ros.actions.Node(
            package='joint_state_publisher',
            executable='joint_state_publisher'
    )
    action_rviz_node=launch_ros.actions.Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d',default_rviz_config]#使用arguments传递参数，相当于在命令行输入ros2 run rviz2 rviz2 -d default_rviz_config（文件路径）
    )
    return launch.LaunchDescription([
    action_declare_arg_mode_path,
    action_robot_state_publisher,
    action_joint_state_publisher,
    action_rviz_node
    ])