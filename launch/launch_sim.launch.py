import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():

    package_name = 'asv' 

    # 1. Include robot_state_publisher (RSP)
    rsp = IncludeLaunchDescription(
                PythonLaunchDescriptionSource([os.path.join(
                    get_package_share_directory(package_name), 'launch', 'rsp.launch.py'
                )]), launch_arguments={'use_sim_time': 'true'}.items()
    )

    # 2. Include Gazebo Sim dengan world kosong (Auto-Run)
    gazebo = IncludeLaunchDescription(
                PythonLaunchDescriptionSource([os.path.join(
                    get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py'
                )]), launch_arguments={'gz_args': '-r empty.sdf'}.items()
             )

    # 3. Spawner Entity untuk memasukkan robot ke Gazebo Sim
    # PERBAIKAN: Menambahkan koordinat peletakan awal -z 0.5 agar posisi robot jatuh pas di atas lantai simulator
    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-topic', 'robot_description',
                   '-name', 'kapal_asv',
                   '-z', '0.5'],
        output='screen'
    )

    # 4. JEMBATAN KUNCI: Menghubungkan secara lurus topik global ROS 2 ke Gazebo Sim
    bridge = Node(
    package='ros_gz_bridge',
    executable='parameter_bridge',
    arguments=[
        '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
        '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
        '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
        '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
        '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',

        '/servo/front_left_steering/cmd@std_msgs/msg/Float64]gz.msgs.Double',
        '/servo/front_right_steering/cmd@std_msgs/msg/Float64]gz.msgs.Double',
        '/servo/rear_left_steering/cmd@std_msgs/msg/Float64]gz.msgs.Double',
        '/servo/rear_right_steering/cmd@std_msgs/msg/Float64]gz.msgs.Double',

        '/camera1/image_raw@sensor_msgs/msg/Image[gz.msgs.Image',
        '/camera1/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo',
        '/camera2/image_raw@sensor_msgs/msg/Image[gz.msgs.Image',
        '/camera2/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo',
    ],
    output='screen'
    )

    return LaunchDescription([
        rsp,
        gazebo,
        spawn_entity,
        bridge,
    ])