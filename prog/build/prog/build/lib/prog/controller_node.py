import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray, Float32, String
from std_srvs.srv import Trigger
from .robot_adapter import RobotAdapter

class ControllerNode(Node):
    def __init__(self):
        super().__init__('line_controller')

        # Параметры
        self.declare_parameter('rate_hz', 25.0)
        self.declare_parameter('kp', 0.85)
        self.declare_parameter('ki', 0.02)
        self.declare_parameter('kd', 0.25)

        rate = self.get_parameter('rate_hz').value

        self.robot = RobotAdapter()

        # Публикации
        self.pub_status = self.create_publisher(String, '/line_follower/status', 10)
        self.pub_correction = self.create_publisher(Float32, '/line_follower/correction', 10)

        # Подписка на датчики
        self.create_subscription(
            Float32MultiArray,
            '/line_follower/raw_sensors',
            self.sensor_callback,
            10
        )

        # Сервисы
        self.create_service(Trigger, '/line_follower/calibrate', self.srv_calibrate)
        self.create_service(Trigger, '/line_follower/start', self.srv_start)
        self.create_service(Trigger, '/line_follower/stop', self.srv_stop)

        # Основной цикл
        self.timer = self.create_timer(1.0 / rate, self.timer_callback)

        self.get_logger().info(f'Контроллер запущен, частота: {rate:.1f} Гц')

    def timer_callback(self):
        msg = String()
        msg.data = f"Состояние: {self.robot.get_state()}"
        self.pub_status.publish(msg)

    def sensor_callback(self, msg: Float32MultiArray):
        if len(msg.data) != 5:
            self.get_logger().warn(f"Получено {len(msg.data)} значений вместо 5")
            return

        correction, status = self.robot.step(list(msg.data))

        corr_msg = Float32()
        corr_msg.data = correction
        self.pub_correction.publish(corr_msg)

        status_msg = String()
        status_msg.data = status
        self.pub_status.publish(status_msg)

    def srv_calibrate(self, request, response):
        ok, text = self.robot.calibrate()
        response.success = ok
        response.message = text
        return response

    def srv_start(self, request, response):
        ok, text = self.robot.start()
        response.success = ok
        response.message = text
        return response

    def srv_stop(self, request, response):
        ok, text = self.robot.stop()
        response.success = ok
        response.message = text
        return response


def main(args=None):
    rclpy.init(args=args)
    node = ControllerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()