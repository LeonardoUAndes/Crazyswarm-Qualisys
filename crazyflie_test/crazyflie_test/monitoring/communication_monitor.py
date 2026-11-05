import os
import sys
import time
from datetime import datetime

import rclpy
from rclpy.node import Node
from crazyflie_interfaces.msg import Status
from ament_index_python.packages import get_package_share_directory

from crazyflie_test.config_loader import CrazyflieConfig


class CommunicationMonitor(Node):

    def __init__(self):

        super().__init__('communication_monitor')

        # Parameters
        self.declare_parameter('timeout', 3.0)
        self.declare_parameter('refresh_rate', 1.0)

        self.timeout = self.get_parameter('timeout').value
        self.refresh_rate = self.get_parameter('refresh_rate').value

        # Load configuration
        package_dir = get_package_share_directory('crazyflie_test')
        config_path = os.path.join(package_dir,'config','crazyflies.yaml')
        self.config = CrazyflieConfig(config_path)
        self.robots = self.config.get_enabled_robots()

        # Store drone information
        self.drone_status = {}

        # Subscribe to every configured Crazyflie
        for name, robot in self.robots.items():

            self.drone_status[name] = {
                'uri': robot['uri'],
                'connected': False,
                'last_update': None,
                'battery': None,
                'rssi': None,
                'pm_state': None,
                'supervisor': None,
                'latency': None,
                'rx_unicast': None,
                'tx_unicast': None,
            }

            topic = f'/{name}/status'

            self.create_subscription(
                Status,topic,lambda msg, drone=name:self.status_callback(msg, drone),10)

            self.get_logger().info(
                f'Monitoring {name} on {topic}')

        # Periodic terminal update
        self.timer = self.create_timer(
            self.refresh_rate,
            self.update_terminal)

        self.get_logger().info(
            'Communication monitor initialized')

    # --------------------------------------------------
    # STATUS CALLBACK
    # --------------------------------------------------
    def status_callback(self, msg, drone):
        status = self.drone_status[drone]
        status['last_update'] = time.monotonic()
        status['connected'] = True
        status['battery'] = msg.battery_voltage
        status['rssi'] = msg.rssi
        status['pm_state'] = msg.pm_state
        status['supervisor'] = msg.supervisor_info
        status['latency'] = msg.latency_unicast
        status['rx_unicast'] = msg.num_rx_unicast
        status['tx_unicast'] = msg.num_tx_unicast

    # --------------------------------------------------
    # CONNECTION CHECK
    # --------------------------------------------------
    def check_connections(self):
        now = time.monotonic()
        for status in self.drone_status.values():
            last_update = status['last_update']
            if last_update is None:
                status['connected'] = False
            else:
                elapsed = now - last_update
                status['connected'] = (
                    elapsed <= self.timeout)

    # --------------------------------------------------
    # TERMINAL DISPLAY
    # --------------------------------------------------
    def update_terminal(self):
        self.check_connections()
        connected = sum(
            1 for status in self.drone_status.values()
            if status['connected'])

        total = len(self.drone_status)
        disconnected = total - connected
        # Clear terminal
        sys.stdout.write('\033[2J\033[H')
        print("=" * 75)
        print("              CRAZYFLIE COMMUNICATION MONITOR")
        print("=" * 75)
        print(f"Timestamp: {datetime.now().strftime('%H:%M:%S')}")
        print()
        print(f"Configured drones : {total}")
        print(f"Connected drones  : {connected}")
        print(f"Disconnected      : {disconnected}")
        print()
        print("-" * 75)
        print(
            f"{'DRONE':<12}"
            f"{'STATUS':<16}"
            f"{'BATTERY':<14}"
            f"{'RSSI':<12}"
            f"{'LATENCY':<12}"
        )
        print("-" * 75)
        
        for name, status in self.drone_status.items():
            if status['connected']:
                connection = "CONNECTED"
                battery = (
                    f"{status['battery']:.2f} V"
                    if status['battery'] is not None
                    else "N/A"
                )

                # RSSI is represented as uint8 in this ROS message.
                # Convert its two's-complement representation to signed dBm.
                rssi = status['rssi']

                if rssi is not None and rssi > 127:
                    rssi -= 256

                rssi_text = (
                    f"{rssi} dBm"
                    if rssi is not None
                    else "N/A"
                )

                latency = (
                    f"{status['latency']} ms"
                    if status['latency'] is not None
                    else "N/A"
                )

            else:

                connection = "DISCONNECTED"

                battery = "N/A"

                rssi_text = "N/A"

                latency = "N/A"

            print(
                f"{name:<12}"
                f"{connection:<16}"
                f"{battery:<14}"
                f"{rssi_text:<12}"
                f"{latency:<12}"
            )

            print(f"  URI: {status['uri']}")

        print("-" * 75)

        print("\nTELEMETRY DETAILS")

        for name, status in self.drone_status.items():

            if not status['connected']:
                continue

            print(f"\nDrone: {name}")

            print(
                f"  Supervisor: {status['supervisor']}"
            )

            print(
                f"  Power state: {status['pm_state']}"
            )

            print(
                f"  RX unicast: {status['rx_unicast']}"
            )

            print(
                f"  TX unicast: {status['tx_unicast']}"
            )

        print("\n" + "=" * 75)

        sys.stdout.flush()


def main(args=None):
    rclpy.init(args=args)
    monitor = CommunicationMonitor()
    try:
        rclpy.spin(monitor)
    except KeyboardInterrupt:
        pass
    finally:
        monitor.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':

    main()