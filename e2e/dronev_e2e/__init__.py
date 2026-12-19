"""drone-v uçtan uca entegrasyon testleri (PX4 SITL + Gazebo + ROS 2 + Micro XRCE-DDS).

Bu paket `dronev` çekirdeğinden bilerek ayrıdır: çekirdek ROS 2'ye bağımlı değildir, bu paket ise
rclpy/px4_msgs'i yalnızca ROS 2 gerektiren modüllerde (`ros_probe`, `offboard`) içe aktarır.
Saf modüller (`frames`, `stats`, `msgcompat`, `report`) ROS 2 olmadan test edilir.
"""

__version__ = "0.1.0"
