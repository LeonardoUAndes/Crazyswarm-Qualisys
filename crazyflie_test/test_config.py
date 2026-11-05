from crazyflie_test.config_loader import SwarmConfig


config = SwarmConfig()

print('\n========== SWARM CONFIGURATION ==========\n')

print('All robots:')
print(config.get_all_robots())

print('\nEnabled robots:')
print(config.get_enabled_robots())

print('\nEnabled robot configurations:')

for name, robot in config.get_enabled_robot_configs().items():

    print(f'\nRobot: {name}')
    print(f"URI: {robot.get('uri')}")
    print(f"Type: {robot.get('type')}")
    print(f"Initial position: {robot.get('initial_position')}")

    print(
        f"Battery warning: "
        f"{robot.get('battery', {}).get('voltage_warning')} V"
    )

    print(
        f"Battery critical: "
        f"{robot.get('battery', {}).get('voltage_critical')} V"
    )

    print(
        f"Reference frame: "
        f"{robot.get('reference_frame')}"
    )

print('\n=========================================\n')
