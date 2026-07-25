import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node

def generate_launch_description():

    package_name = 'asv' 

    # 1. Mengambil jalur direktori folder 'worlds/arenab.sdf' di dalam paket
    default_world_path = PathJoinSubstitution([
        get_package_share_directory(package_name),
        'worlds',
        'arenab.sdf'
    ])

    # Deklarasi Argumen World (Default langsung mengarah ke arenab.sdf)
    world_arg = DeclareLaunchArgument(
        'world',
        default_value=default_world_path,
        description='Jalur atau nama berkas world SDF yang ingin dimuat'
    )

    world_config = LaunchConfiguration('world')

    # 2. Include robot_state_publisher (RSP)
    rsp = IncludeLaunchDescription(
                PythonLaunchDescriptionSource([os.path.join(
                    get_package_share_directory(package_name), 'launch', 'rsp.launch.py'
                )]), launch_arguments={'use_sim_time': 'true'}.items()
    )
    
    # 3. Include Gazebo Sim (Memuat arenab.sdf secara otomatis)
    gazebo = IncludeLaunchDescription(
                PythonLaunchDescriptionSource([os.path.join(
                    get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py'
                )]), 
                launch_arguments={
                    'gz_args': PathJoinSubstitution(['-r ', world_config])
                }.items()
             )

    # 4. Spawner Entity untuk memasukkan robot ke Gazebo Sim
    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-topic', 'robot_description',
                   '-name', 'kapal_asv',
                   '-z', '0.5'],
        output='screen'
    )

    # 5. JEMBATAN KUNCI ROS 2 <=> Gazebo Sim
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

            # Menghubungkan topik internal Gazebo ke /scan di ROS 2
            '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',
    
        ],
        output='screen'
    )

    return LaunchDescription([
        world_arg,
        rsp,
        gazebo,
        spawn_entity,
        bridge,
    ])