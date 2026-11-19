#!/usr/bin/env python3

"""
Crazyflie Swarm Command Tester

ROS 2 Humble + Crazyswarm2
Compatible con Crazyflie 2.1+

Pruebas disponibles:
    hover
    move
    yaw
    sequence

Todos los drones configurados ejecutan las pruebas.

Ejemplo:
    ros2 run crazyflie_test command_test --test sequence --execute
"""

import argparse
import math
from itertools import combinations

from crazyflie_py import Crazyswarm


# CONFIGURACION
TAKEOFF_HEIGHT = 0.5
TAKEOFF_DURATION = 1.0

LAND_HEIGHT = 0.04
LAND_DURATION = 2.0

MOVE_DISTANCE = 0.2
MOVE_DURATION = 1.0

HOVER_DURATION = 0.5

YAW_ANGLE = math.radians(30)

SETTLE_TIME = 1.0

# Separacion horizontal minima entre posiciones iniciales.
# Es una comprobacion preliminar, no evita colisiones.
MIN_INITIAL_SEPARATION = 0.5


# ============================================================
# SWARM COMMAND TESTER
# ============================================================

class CommandTester:

    def __init__(self, swarm):
        self.swarm = swarm
        self.timeHelper = swarm.timeHelper

        # Acceso al servidor de control del enjambre
        self.allcfs = swarm.allcfs

        # Lista de todos los Crazyflie disponibles
        self.crazyflies = list(self.allcfs.crazyflies)
        self.num_drones = len(self.crazyflies)

        if self.num_drones == 0:
            raise RuntimeError(
                "No se encontraron Crazyflies configurados"
            )

        print("\n======================================")
        print("       CRAZYFLIE SWARM TESTER")
        print("======================================")
        print(f"Numero de drones: {self.num_drones}")
        for index, cf in enumerate(self.crazyflies):
            name = getattr(cf, "prefix", f"Drone {index}")
            print(f"  [{index}] {name}")
        print("======================================")

        self.check_initial_separation()

    def check_initial_separation(self):
        """
        Comprueba la separacion horizontal entre
        las posiciones iniciales configuradas.
        """
        positions = []
        # Agregar Pos a lista
        for cf in self.crazyflies:
            initial = getattr(cf, "initialPosition", None)
            if initial is None or len(initial) < 2:
                raise RuntimeError(
                    "No se pudo obtener la posicion inicial "
                    "de todos los drones"
                )

            positions.append((float(initial[0]), float(initial[1])))
        # Comprobar distancias entre drones
        for i, j in combinations(range(self.num_drones), 2):
            dx = positions[i][0] - positions[j][0]
            dy = positions[i][1] - positions[j][1]
            distance = math.hypot(dx, dy)
            if distance < MIN_INITIAL_SEPARATION:
                raise RuntimeError(
                    f"Separacion inicial insuficiente "
                    f"entre drones {i} y {j}: "
                    f"{distance:.3f} m"
                )

        print("[CHECK] Separacion inicial configurada: OK")

    def takeoff(self):
        """
        Despegue de los drones activos
        """
        print("\n[TAKEOFF] Despegue de todo el enjambre")
        print(f"Altura objetivo: {TAKEOFF_HEIGHT} m")
        self.allcfs.takeoff(
            targetHeight=TAKEOFF_HEIGHT,
            duration=TAKEOFF_DURATION
        )
        self.timeHelper.sleep(TAKEOFF_DURATION + SETTLE_TIME)
        print("[TAKEOFF] Tiempo de maniobra completado")

    def land(self):
        """
        Aterrizaje de los drones activos
        """
        print("\n[LAND] Aterrizaje de todo el enjambre")
        self.allcfs.land(
            targetHeight=LAND_HEIGHT,
            duration=LAND_DURATION
        )
        self.timeHelper.sleep(LAND_DURATION + SETTLE_TIME)
        print("[LAND] Tiempo de maniobra completado")

    def hover(self, duration=HOVER_DURATION):
        """
        Hovering (preservar la posición)
        """
        print("\n[HOVER] Enjambre manteniendo posicion")
        print(f"Duracion: {duration} s")
        self.timeHelper.sleep(duration)
        print("[HOVER] Espera completada")

    def move(self):
        """
        Desplazar/mover en posición x y regresa al punto inicial
        """
        print("\n[MOVE] Desplazamiento del enjambre +X")

        self.allcfs.goTo(
            goal=[MOVE_DISTANCE, 0.0, 0.0],
            yaw=0.0,
            duration=MOVE_DURATION
        )
        self.timeHelper.sleep(MOVE_DURATION + SETTLE_TIME)

        print("[MOVE] Retorno del enjambre -X")

        self.allcfs.goTo(
            goal=[-MOVE_DISTANCE, 0.0, 0.0],
            yaw=0.0,
            duration=MOVE_DURATION
        )
        self.timeHelper.sleep(MOVE_DURATION + SETTLE_TIME)
        print("[MOVE] Tiempo de maniobras completado")

    def yaw_test(self):
        """
        Rotación (orientación) relativa
        """
        print("\n[YAW] Orientacion del enjambre a 30 grados")
        self.allcfs.goTo(
            goal=[0.0, 0.0, 0.0],
            yaw=YAW_ANGLE,
            duration=MOVE_DURATION
        )

        self.timeHelper.sleep(MOVE_DURATION + SETTLE_TIME)
        print("[YAW] Retorno a 0 grados")
        
        self.allcfs.goTo(
            goal=[0.0, 0.0, 0.0],
            yaw=0.0,
            duration=MOVE_DURATION
        )
        self.timeHelper.sleep(MOVE_DURATION + SETTLE_TIME)
        print("[YAW] Tiempo de maniobras completado")

    def run(self, test_name):
        """
        Corre las funciones anteriores
        """

        print("\n======================================")
        print(f"INICIANDO TEST: {test_name.upper()}")
        print(f"DRONES: {self.num_drones}")
        print("======================================")

        takeoff_attempted = False

        try:
            # Marcar antes del envio para intentar aterrizar
            # incluso si ocurre una excepcion durante takeoff.
            takeoff_attempted = True

            self.takeoff()

            if test_name == "hover":
                self.hover()

            elif test_name == "move":
                self.hover(1.0)
                self.move()
                self.hover(1.0)

            elif test_name == "yaw":
                self.hover(1.0)
                self.yaw_test()
                self.hover(1.0)

            elif test_name == "sequence":
                self.hover()
                self.move()
                self.hover(1.0)
                self.yaw_test()
                self.hover()

        finally:
            if takeoff_attempted:
                print("\n[SAFETY] Solicitando aterrizaje")
                self.land()

        print("\n======================================")
        print("       TEST FINALIZADO")
        print("======================================")

def main():
    """
    Agregar un argumento desde la consola
    """
    parser = argparse.ArgumentParser(
        description="Crazyflie Swarm Command Tester"
    )
    parser.add_argument(
        "--test",
        type=str,
        choices=[
            "hover",
            "move",
            "yaw",
            "sequence"
        ],
        required=True,
        help="Prueba que se desea ejecutar"
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Autoriza el vuelo de todos los drones"
    )

    # Permite conservar argumentos propios de ROS 2.
    args, _ = parser.parse_known_args()
    if not args.execute:
        print(
            "Ejecucion bloqueada. "
            "Agrega --execute para autorizar el vuelo."
        )
        return

    # Inicializacion de Crazyswarm2
    swarm = Crazyswarm()

    # Creacion del controlador del enjambre
    tester = CommandTester(swarm)

    # Ejecutar prueba seleccionada
    tester.run(args.test)

if __name__ == "__main__":
    main()