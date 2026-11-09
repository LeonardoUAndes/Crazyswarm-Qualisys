import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

package_name = 'crazyflie_test'

def generate_launch_description():
    """
    Simplest Launch Description:
    - Calls crazyswarm2 launch.py (crazyflie)
    - Uses current package ('crazyflie_test') Yaml files
    """ 

    package_dir = get_package_share_directory(package_name)

    crazyflies_yaml_path = os.path.join(
        package_dir,
        'config',
        'crazyflies.yaml')
    motion_capture_yaml_path = os.path.join(
        package_dir,
        'config',
        'motion_capture.yaml')

    # Existing Crazyswarm2 launch file
    crazyflie_launch = os.path.join(
        get_package_share_directory('crazyflie'),
        'launch',
        'launch.py')

    return LaunchDescription([
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(crazyflie_launch),
            launch_arguments={
                'backend': 'cflib',         # Communication Protocols
                'crazyflies_yaml_file': crazyflies_yaml_path,
                'motion_capture_yaml_file': motion_capture_yaml_path,
                'mocap': 'True',            # False for checking connection only
                'teleop': 'False',
                'gui': 'False',
            }.items(),
        ),
    ])