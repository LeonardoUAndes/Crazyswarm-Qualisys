import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import (
    PythonLaunchDescriptionSource
)
from launch_ros.actions import Node

package_name = 'crazyflie_test'

def generate_launch_description():

    # Workspace Package configuration
    package_dir = get_package_share_directory(package_name)

    # Yaml Files
    crazyflies_yaml = os.path.join(
        package_dir,
        'config',
        'crazyflies.yaml')
    motion_capture_yaml = os.path.join(
        package_dir,
        'config',
        'motion_capture.yaml')

    # Existing Crazyswarm2 launch file
    crazyflie_launch = os.path.join(
        get_package_share_directory('crazyflie'),
        'launch',
        'launch.py')

    communication_monitor = Node(
        package='crazyflie_test',
        executable='communication_monitor',
        name='communication_monitor',
        output='screen',
        parameters=[
            {
                'timeout': 3.0,
                'refresh_rate': 1.0,
            }
        ]
    )

    return LaunchDescription([

        IncludeLaunchDescription(

            PythonLaunchDescriptionSource(crazyflie_launch),

            launch_arguments={
                'backend': 'cflib',         # Communication Protocols
                'crazyflies_yaml_file':
                    crazyflies_yaml,
                'motion_capture_yaml_file':
                    motion_capture_yaml,
                'mocap': 'True',            # False for checking connection only
                'teleop': 'False',
                'gui': 'False',
            }.items()
        ),
        # communication_monitor,
    ])

