import launch_ros
import launch
from ament_index_python.packages import get_package_share_directory
import os
import launch_ros.parameter_descriptions
import launch.launch_description_sources
def generate_launch_description():
    #获取功能包的share路径
    urdf_package_path=get_package_share_directory('fishbot_description')
    default_xacro_path=os.path.join(urdf_package_path,'urdf','fishbot/fishbot.urdf.xacro')
    #default_rviz_config=os.path.join(urdf_package_path,'config','display_robot_model.rviz')
    default_gazebo_world_path=os.path.join(urdf_package_path,'world','custom_room.world')
    #声明一个urdf目录的参数，方便修改
    action_declare_arg_mode_path=launch.actions.DeclareLaunchArgument(
        name='model',default_value=str(default_xacro_path),description="加载的模型文件路径"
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
    
    # action_rviz_node=launch_ros.actions.Node(
    #     package='rviz2',
    #     executable='rviz2',
    #     arguments=['-d',default_rviz_config]#使用arguments传递参数，相当于在命令行输入ros2 run rviz2 rviz2 -d default_rviz_config（文件路径）
    # )
    #启动其他launch文件
    action_launch_gazebo=launch.actions.IncludeLaunchDescription(
        launch.launch_description_sources.PythonLaunchDescriptionSource(
            [get_package_share_directory('gazebo_ros'),'/launch','/gazebo.launch.py']
        ),
        launch_arguments=[('world',default_gazebo_world_path),('verbose','true')]#传递launch，相当于在命令行后边加参数值，第二个参数是日志相关的
    )
    #将urdf转换成sdf，再通过相关服务将sdf加载到gazebo中去
    action_spawn_entity=launch_ros.actions.Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic','/robot_description','-entity','fishbot']
    ) 
    #让控制器自动激活，无需手动激活，并且这一步要在gazebo启动之后才能执行
    action_load_joint_state_controller=launch.actions.ExecuteProcess(
        cmd= 'ros2 control load_controller fishbot_joint_state_broadcaster --set-state active'.split(' '),
        output='screen'
    )
    action_load_effort_controller=launch.actions.ExecuteProcess(
            cmd= 'ros2 control load_controller fishbot_effort_controller --set-state active'.split(' '),
            output='screen'
        )
    #力控和两轮差速控制器不要同时加载
    action_load_diff_drive_controller=launch.actions.ExecuteProcess(
            cmd= 'ros2 control load_controller fishbot_diff_drive_controller --set-state active'.split(' '),
            output='screen'
        )
    
    
    return launch.LaunchDescription([
        action_declare_arg_mode_path,
        action_robot_state_publisher,
        action_launch_gazebo,
        action_spawn_entity,
        #action_rviz_node
        #等gazebo加载出来后再激活控制器
        launch.actions.RegisterEventHandler(
                    event_handler=launch.event_handlers.OnProcessExit(
                        target_action=action_spawn_entity,
                        on_exit=[action_load_joint_state_controller],)
                    ),
        #等上一个控制器激活完，再激活力控制器
        launch.actions.RegisterEventHandler(
                            event_handler=launch.event_handlers.OnProcessExit(
                                target_action=action_load_joint_state_controller,
                                on_exit=[action_load_diff_drive_controller],)
                            ),            
    ])