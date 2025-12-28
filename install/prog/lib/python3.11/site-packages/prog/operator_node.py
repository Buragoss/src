import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
import random

class OperatorNode(Node):
    def __init__(self):
        super().__init__('line_operator')

        self.pub = self.create_publisher(Float32MultiArray, '/line_follower/raw_sensors', 10)
        self.timer = self.create_timer(0.1, self.publish_sensors)  # 10 Гц

        self.get_logger().info("Оператор запущен. Имитация датчиков работает. Управляйте роботом вручную:")

    def publish_sensors(self):
        """Имитация показаний 5 ИК-датчиков (линия немного гуляет)"""
        msg = Float32MultiArray()
        center = 2.0 + random.uniform(-0.8, 0.8)
        values = [max(0.0, min(1.0, 0.92 - abs(i - center) * 0.38)) for i in range(5)]
        msg.data = values
        self.pub.publish(msg)
        # Можно раскомментировать для отладки
        # self.get_logger().debug(f"Опубликованы датчики: {values}")


def main(args=None):
    rclpy.init(args=args)
    node = OperatorNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()